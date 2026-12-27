#!/usr/bin/env python3
"""高中原創（AI 自命題）題上站：清理後的 ORIG_CLEAN.jsonl → Supabase，來源標「原創」。

  python scripts/original_upload.py build  <clean 資料夾> [--suffix r5 --status needs_review --flag 待審題]   # 組成虛擬卷、轉成資料列（暫存 SQLite：out/original_upload.db）
  python scripts/original_upload.py upload                  # 寫入 Supabase（只動原創卷：doc_orig_*）
  python scripts/original_upload.py pull <題目id清單.csv|txt> [--reason 說明]   # 審完有問題的題「抽出來」：標成剔除（網站不再選到），可還原
  python scripts/original_upload.py restore <題目id清單.csv|txt>               # 把抽出來的題放回去

辨識原創題的三個記號（之後要整批篩出來都用得到）：
  1. 題目 id 以 orig_ 開頭、卷 id 以 doc_orig_ 開頭
  2. question_source.relation ＝ generated（網站顯示 [原創]）
  3. tag：axis ＝ origin、value ＝ AI原創；難度沒校準的題另有 axis ＝ flag、value ＝ 難度未校準
"""
from __future__ import annotations

import argparse, collections, csv, hashlib, json, os, re, sqlite3, sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DB = Path(os.environ.get("OLEQS_ORIG_DB") or REPO / "out/original_upload.db")   # 分批建置時可指定不同暫存檔
PER_DOC = 100
SUBJ = {"數學": "數學", "國文": "國文", "物理": "自然", "化學": "自然", "生物": "自然", "地科": "自然",
        "歷史": "社會", "地理": "社會", "公民與社會": "社會", "英語": "英語"}
CODE = {"數學": "ma", "國文": "zh", "物理": "ph", "化學": "ch", "生物": "bi", "地科": "es", "歷史": "hi", "地理": "ge", "公民與社會": "ci", "英語": "en"}
SEC = {"single": "單選題", "multiple": "多選題", "fill": "填充題", "calc": "計算題", "essay": "簡答題", "tf": "是非題", "matching": "配合題"}
sys.path.insert(0, str(REPO / "scripts"))


def build(src: Path, suffix: str = "", status: str = "", flag: str = "") -> int:
    import yaml
    rows = [json.loads(l) for f in ("ORIG_CLEAN.jsonl", "ORIG_EXTRA.jsonl") if (src / f).is_file()
            for l in (src / f).read_text(encoding="utf-8").splitlines() if l.strip()]
    units = yaml.safe_load((REPO / "data/curriculum/senior.yaml").read_text(encoding="utf-8"))["subjects"]
    chap = {str(u["code"]): (b["book"], u.get("chapter_title") or "") for bs in units.values() for b in bs for u in b["units"]}
    DB.parent.mkdir(exist_ok=True)
    DB.unlink(missing_ok=True)
    os.environ["OLEQS_DB"] = str(DB)
    os.environ.pop("OLEQS_DATABASE_URL", None)
    sys.path.insert(0, str(REPO))
    from apps.api.db import init_db, get_session
    from apps.api.importer import import_document
    init_db()
    by = collections.defaultdict(list)
    for r in rows:
        by[(r["subject"], r["book"], r["grade"], r["semester"])].append(r)
    patterns, flags = [], []
    kept = total = ndoc = 0
    reasons: collections.Counter = collections.Counter()
    with get_session() as s:
        for (subj, book, grade, sem), qs in sorted(by.items()):
            qs.sort(key=lambda r: r["id"])
            slug = re.sub(r"[^0-9A-Za-z]", "", book) or str(int(hashlib.sha1(book.encode("utf-8")).hexdigest(), 16) % 10**6)  # 穩定雜湊：重跑卷號不變
            if subj == "英語":                        # 編號沒有補零：依數字排，題組（連號）才會相鄰
                qs.sort(key=lambda r: (r["unit"], int(r["id"].rsplit("_", 1)[1])))
            chunks, last = [[]], None
            for r in qs:                              # 滿 100 題換一份；題組不拆到兩份
                g = r.get("group_stem") or None
                if len(chunks[-1]) >= PER_DOC and not (g and g == last):
                    chunks.append([])
                chunks[-1].append(r)
                last = g
            for n, chunk in enumerate(chunks, 1):
                order = [t for t in SEC if any(r["type"] == t for r in chunk)]
                sections = [{"ord": k + 1, "name": SEC[t], "count": sum(1 for r in chunk if r["type"] == t)} for k, t in enumerate(order)]
                doc_id = f"doc_orig_{CODE[subj]}_{slug}_{suffix + '_' if suffix else ''}{n:03d}"
                questions, num = [], collections.Counter()
                for r in chunk:
                    num[r["type"]] += 1
                    ans = r["answer"]
                    q = {"id": r["id"], "section": order.index(r["type"]) + 1, "number": num[r["type"]], "type": r["type"], "page": 1,
                         "stem": r["stem"], "group_stem": r.get("group_stem") or None,
                         "options": [{"label": o["label"], "content": o["content"]} for o in r["options"]],
                         "answer": ans, "answer_status": "ai_generated", "answer_source": "agent_original",
                         "explanation": r["explanation"], "difficulty": r["difficulty"],
                         "tags": {"chapter": {"publisher": "標準", "subject": subj, "code": r["unit"], "title": r["unit_title"],
                                              "chapter": f"{book}｜{chap.get(r['unit'], ('', ''))[1]}".rstrip("｜")},
                                  "labeled_by": "agent"}}
                    if r.get("scoring_rule"):
                        q["review_note"] = "給分規則：" + r["scoring_rule"]
                    pat = r.get("pattern")
                    if pat:
                        patterns.append((r["id"], pat if ":" in pat else f"{r['unit']}:{pat}"))
                    if not r.get("difficulty_calibrated", True):
                        flags.append(r["id"])
                    questions.append(q)
                    total += 1
                d = {"document": {
                        "id": doc_id, "title": f"AI原創題庫 {subj}｜{book} {suffix + ' ' if suffix else ''}第{n}份", "school": "原創題庫", "exam_name": "AI原創題庫",
                        "academic_year_roc": 115, "semester": sem, "exam_seq": None, "grade": grade, "subject": SUBJ[subj],
                        "sub_subject": subj if SUBJ[subj] != subj else None, "scope_note": book, "city": "原創", "school_short": "原創",
                        "level": "senior", "sections": sections},
                     "questions": questions}
                st = import_document(s, d, None)
                kept += st["kept"]
                reasons.update(st.get("reasons") or {})
                ndoc += 1
                s.commit()
    con = sqlite3.connect(DB)
    con.execute("update question_source set relation = 'generated'")
    con.executemany("insert into tag (question_id, axis, value, is_primary, labeled_by) "
                    "select ?, 'pattern', ?, 1, 'agent' where exists (select 1 from question where id = ? and status != 'rejected')",
                    [(q, p, q) for q, p in patterns])
    con.execute("insert into tag (question_id, axis, value, is_primary, labeled_by) "
                "select id, 'origin', 'AI原創', 0, 'agent' from question where status != 'rejected'")
    con.executemany("insert into tag (question_id, axis, value, is_primary, labeled_by) values (?, 'flag', '難度未校準', 0, 'agent')",
                    [(i,) for i in flags])
    if status:
        con.execute("update question set status = ? where status != 'rejected'", (status,))
    if flag:
        con.execute("insert into tag (question_id, axis, value, is_primary, labeled_by) "
                    "select id, 'flag', ?, 0, 'agent' from question where status != 'rejected'", (flag,))
    con.commit()
    n = {t: con.execute(f"select count(*) from {t}").fetchone()[0] for t in
         ("document", "question", "option", "tag", "question_source", "question_fts")}
    rej = con.execute("select count(*) from question where status = 'rejected'").fetchone()[0]
    print(f"原創 {total:,} 題 → {ndoc:,} 份虛擬卷、收錄 {kept:,}、品管剔除 {rej:,}")
    for k, v in reasons.most_common(8):
        print(f"  剔除原因：{k}：{v}")
    print("資料列：" + "、".join(f"{k} {v:,}" for k, v in n.items()))
    return 0


def web_counts(name: str = "r1") -> int:
    """把原創題的單元題數加進網站靜態資料 web/lib/data/counts.json（可重跑：先扣掉上次加的）。"""
    f = REPO / "web/lib/data/counts.json"
    c = json.loads(f.read_text(encoding="utf-8"))
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    new = [list(r) for r in con.execute("""
        select d.subject, d.grade, d.semester, q.unit_subject, q.unit_code, coalesce(q.unit_publisher, ''), count(*)
        from question q join document d on d.id = q.document_id
        where q.status != 'rejected' and q.unit_code is not null group by 1, 2, 3, 4, 5, 6""")]
    subj = dict(con.execute("""select d.subject, count(*) from question q join document d on d.id = q.document_id
                               where q.status != 'rejected' group by 1""").fetchall())
    acc: dict = {}
    for r in c["units"]:
        acc[tuple(r[:6])] = acc.get(tuple(r[:6]), 0) + r[6]
    ob = c.setdefault("origin_batches", {})
    if "origin_units" in c and "r1" not in ob:   # 舊格式：第一批
        ob["r1"] = {"units": c.pop("origin_units"), "subjects": c.pop("origin_subjects", {})}
    for r in ob.get(name, {}).get("units", []):  # 扣掉同一批上次加的
        acc[tuple(r[:6])] = acc.get(tuple(r[:6]), 0) - r[6]
    for r in new:
        acc[tuple(r[:6])] = acc.get(tuple(r[:6]), 0) + r[6]
    c["units"] = [list(k) + [v] for k, v in acc.items() if v > 0]
    prev = ob.get(name, {}).get("subjects", {})
    for k in set(prev) | set(subj):
        c["subjects"][k] = c["subjects"].get(k, 0) - prev.get(k, 0) + subj.get(k, 0)
    ob[name] = {"units": new, "subjects": subj}
    f.write_text(json.dumps(c, ensure_ascii=False), encoding="utf-8")
    print(f"原創單元題數 {len(new):,} 筆、原創題 {sum(subj.values()):,} 題已併入 counts.json")
    return 0


def upload() -> int:
    import senior_upload as su
    su.DB = DB
    return su.upload(None)


def ids_from(p: Path) -> list[str]:
    t = p.read_text(encoding="utf-8-sig").splitlines()
    out = []
    for l in t:
        x = l.split(",")[0].strip().strip('"')
        if x.startswith("orig_"):
            out.append(x)
    return out


def set_status(ids: list[str], status: str, note: str | None) -> int:
    import senior_upload as su
    import requests
    url, H = su.env()
    url += "/rest/v1"
    n = 0
    for i in range(0, len(ids), 50):
        c = ids[i:i + 50]
        body = {"status": status}
        if note is not None:
            body["review_note"] = note
        r = requests.patch(f"{url}/question", params={"id": "in.(" + ",".join(f'"{x}"' for x in c) + ")"},
                           headers={**H, "Content-Type": "application/json", "Prefer": "return=minimal"}, data=json.dumps(body, ensure_ascii=False).encode(), timeout=120)
        r.raise_for_status()
        n += len(c)
    return n


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    b = sp.add_parser("build"); b.add_argument("src", type=Path)
    b.add_argument("--suffix", default="", help="卷 id 批次後綴（避免與已上線的卷撞號），如 r5")
    b.add_argument("--status", default="", help="題目狀態，如 needs_review（待審題）")
    b.add_argument("--flag", default="", help="另加 flag 標籤，如 待審題")
    sp.add_parser("upload")
    w = sp.add_parser("web-counts"); w.add_argument("--name", default="r1", help="批次名（與 build --suffix 同）")
    p = sp.add_parser("pull"); p.add_argument("ids", type=Path); p.add_argument("--reason", default="審題後抽出（原創題）")
    r = sp.add_parser("restore"); r.add_argument("ids", type=Path)
    a = ap.parse_args()
    if a.cmd == "build":
        return build(a.src, a.suffix, a.status, a.flag)
    if a.cmd == "upload":
        return upload()
    if a.cmd == "web-counts":
        return web_counts(a.name)
    ids = ids_from(a.ids)
    print(f"{'抽出' if a.cmd == 'pull' else '放回'} {set_status(ids, 'rejected' if a.cmd == 'pull' else 'reviewed', a.reason if a.cmd == 'pull' else None):,} 題")
    return 0


if __name__ == "__main__":
    sys.exit(main())
