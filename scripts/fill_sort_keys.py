#!/usr/bin/env python3
"""替 Supabase 上的高中題與原創題（以及其他 sort_key 為空的題）重新算 sort_key。

適用：高中歷屆卷、全部原創題（國中、高中）。國中歷屆卷已由 scripts/build_sort_keys.py 算好，不動。

    python scripts/fill_sort_keys.py [--dry-run]

排列規則同 build_sort_keys.py：
1. 作答形式：選擇 → 填充 → 應用（計算、問答）→ 其他（是非、配合、題組）
2. 科目、年級、學期，課綱單元代號順序（自然排序，例 ES-1-2-10 在 ES-1-2-9 之後）
3. 同單元內單選、多選分開（單選在前），各自難度由易到難
4. 同難度再依題型目錄順序（pattern 的 T 編號）
5. 新的學年度在前，同卷依原題號
同一題組（共用文章或圖）排在一起，位置以題組第一題為準；parent_id 指向題組第一題。

名次接在現有 sort_key 之後（同一作答形式內），不改動已排好的題目。
寫回方式：整列 upsert（PostgREST 無法只更新單欄的批次），每批 500 列。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).parent))
from senior_upload import env  # noqa: E402
from build_sort_keys import STEP, fmt_of, is_drill, natural  # noqa: E402

TYPE_ORD = {"single": 0, "multiple": 1, "fill": 2, "calc": 3, "essay": 4, "tf": 5, "matching": 6}
url, H = env()
url = url.rstrip("/") + "/rest/v1"
s = requests.Session()


def get(table: str, params: dict, rng: str):
    for a in range(6):
        try:
            r = s.get(f"{url}/{table}", params=params, headers={**H, "Range": rng}, timeout=120)
            if r.status_code in (200, 206):
                return r.json()
            err = f"{r.status_code} {r.text[:200]}"
        except requests.RequestException as e:
            err = str(e)[:200]
        time.sleep(2 ** a)
    raise RuntimeError(f"GET {table} 失敗：{err} {params}")


def fetch_null() -> list[dict]:
    rows, last = [], ""
    while True:                                    # 依 id 分頁（keyset），避免大 offset 逾時
        page = get("question", {"select": "*", "id": f"gt.{last}", "order": "id",
                                "or": "(sort_key.is.null,id.like.orig_*,document_id.like.*_g10s*,document_id.like.*_g11s*,document_id.like.*_g12s*)"}, "0-999")
        if not page:
            return rows
        rows += page
        last = page[-1]["id"]
        if len(rows) % 20000 < 1000:
            print(f"  讀取 {len(rows):,}", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--cache", type=Path, help="讀過的題目存在這裡，重跑直接用；寫回進度記在 <cache>.done，中斷可續")
    ap.add_argument("--exclude", default="", help="略過卷號符合此正規表示式的題目（例：正在上傳中的卷）")
    a = ap.parse_args()
    if a.cache and a.cache.is_file():
        rows = json.loads(a.cache.read_text(encoding="utf-8"))
    else:
        rows = fetch_null()
        if a.cache:
            a.cache.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    if a.exclude:
        rows = [r for r in rows if not re.search(a.exclude, r["document_id"])]
    print(f"待排 {len(rows):,} 題", flush=True)
    if not rows:
        return 0
    docs = {}
    ids = sorted({r["document_id"] for r in rows})
    for i in range(0, len(ids), 40):
        ch = "in.(" + ",".join(f'"{x}"' for x in ids[i:i + 40]) + ")"
        for d in get("document", {"select": "id,subject,grade,semester,academic_year_roc", "id": ch}, "0-999"):
            docs[d["id"]] = d
    pcache = Path(str(a.cache) + ".pats") if a.cache else None
    if pcache and pcache.is_file():
        pats = json.loads(pcache.read_text(encoding="utf-8"))
    else:
        pats, need, last = {}, {r["id"] for r in rows}, 0
        while True:                                    # 題型標籤整批依 id 分頁讀，比逐題查快
            page = get("tag", {"select": "id,question_id,value", "axis": "eq.pattern", "id": f"gt.{last}", "order": "id"}, "0-999")
            if not page:
                break
            for x in page:
                if x["question_id"] in need:
                    pats[x["question_id"]] = x["value"]
            last = page[-1]["id"]
        if pcache:
            pcache.write_text(json.dumps(pats, ensure_ascii=False), encoding="utf-8")
    print(f"題型標籤 {len(pats):,}", flush=True)
    # 每個作答形式現有的最大名次：新排的接在後面
    # 起點固定在國中歷屆題（build_sort_keys.py 排的）最大名次之後；重跑時整批重新排，不會斷成兩段
    start = {0: 197809, 1: 203597, 2: 203612, 3: 220504, 9: 47501}
    keys, blocks = {}, defaultdict(list)
    for r in rows:
        d = docs.get(r["document_id"], {})
        subject = d.get("subject") or r.get("unit_subject") or ""
        gstem = (r.get("group_stem") or "").strip()
        grouped = bool(gstem or r.get("shared_asset_key"))
        fmt = 9 if subject == "國文" and not grouped and is_drill(r["type"], r["stem_md"] or "", "") else fmt_of(subject, r["type"], grouped)
        m = re.search(r":T(\d+)", pats.get(r["id"], ""))
        keys[r["id"]] = (fmt, subject, d.get("grade") or 0, d.get("semester") or 0, r.get("unit_subject") or "",
                         natural(r.get("unit_code") or "~"), TYPE_ORD.get(r["type"], 9), r.get("difficulty") or 9,
                         int(m.group(1)) if m else 99,
                         -(d.get("academic_year_roc") or 0), r["document_id"], r["section_ord"] or 0, r["number"] or 0)
        if grouped:
            blocks[(r["document_id"], r.get("shared_asset_key") or gstem[:200])].append(r["id"])
    parent = {}
    for members in blocks.values():
        first = min(members, key=lambda i: (keys[i][-2], keys[i][-1]))
        for i in members:
            keys[i] = keys[first][:-2] + keys[i][-2:]
            parent[i] = first
    order = sorted(keys, key=lambda i: keys[i])
    n = defaultdict(int)
    sk = {}
    for qid in order:
        f = keys[qid][0]
        n[f] += 1
        sk[qid] = f * STEP + start[f] + n[f]
    print("各作答形式新增：", dict(n), "起點：", start, flush=True)
    if a.dry_run:
        return 0
    prog = Path(str(a.cache) + ".done") if a.cache else None
    skip = int(prog.read_text()) if prog and prog.is_file() else 0
    batch, done, t0 = [], 0, time.time()
    hdr = {**H, "Content-Type": "application/json", "Prefer": "resolution=merge-duplicates,return=minimal"}

    def send(b):
        for k in range(6):
            try:
                x = s.post(f"{url}/question", data=json.dumps(b, ensure_ascii=False).encode(), headers=hdr, timeout=300)
                if x.status_code in (200, 201, 204):
                    return
                if x.status_code < 500 and x.status_code != 429:
                    raise RuntimeError(f"{x.status_code} {x.text[:300]}")
            except requests.RequestException:
                pass
            time.sleep(2 ** k)
        raise RuntimeError("寫回失敗")
    for k, r in enumerate(rows):
        if k < skip:
            continue
        r["sort_key"] = sk[r["id"]]
        if r["id"] in parent:
            r["parent_id"] = parent[r["id"]]          # 與 build_sort_keys.py 相同：題組每題（含第一題）都指向第一題
        batch.append(r)
        if len(batch) >= 500:
            send(batch); done += len(batch); batch = []
            if prog:
                prog.write_text(str(skip + done))
            if done % 20000 == 0:
                print(f"  寫回 {done:,}（{time.time() - t0:.0f} 秒）", flush=True)
    if batch:
        send(batch); done += len(batch)
    print(f"完成：{done:,} 題，{time.time() - t0:.0f} 秒", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
