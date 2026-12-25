#!/usr/bin/env python3
"""附圖編號已擦除 → 題目文字裡對應的「圖(三)／圖五／(圖 5)」改成「附圖」。
範圍取自 U 的 docs/agent/FIGURE_LABEL_TEXT_CLEANUP.json（題號、欄位、圖上找到的編號），
但新文字由本腳本從資料庫現值重新產生（U 的 new 有 1,197 筆括號被吃掉、「《歷圖一》→《歷附圖》」等誤改）。

規則：
- 只換 nums_found 內的編號；同一欄位出現兩個以上不同圖號（多圖）就整欄不動。
- 「圖」前一字須是句首／標點／空白／$ 或「如見依據由從照參附右左上下的之在中以為是與和及」之一，
  否則（地圖、拼圖、歷圖、示意圖…）不動；圖號後接「-」「之」（圖5-1）不動。
- (圖 5)／（圖五） → (附圖)；右圖8／上圖(二) → 右圖／上圖；附圖十一 → 附圖；其餘 圖五 → 附圖。
  python scripts/apply_label_text_cleanup.py plan|apply
回復檔 out/label_text_rollback_*.json。
"""
import concurrent.futures as cf, json, re, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from junior_apply_review import req  # noqa: E402
from junior_review_tool import rows  # noqa: E402

R = Path(__file__).resolve().parent.parent
CN = "一二三四五六七八九十"
NUM = rf"(?:\d+|[{CN}]+)"
PRE_OK = set("如見依據由從照參附右左上下的之在中以為是與和及") | set("，。、；：「」『』（）()《》〈〉 \n\t$-—")
DIR = set("右左上下")
LAB = re.compile(rf"([（(]\s*)?圖\s*([（(]\s*)?({NUM})(\s*[)）])?(\s*[)）])?")


def cn2int(s):
    if s.isdigit():
        return int(s)
    v = {c: i + 1 for i, c in enumerate(CN)}
    if s == "十":
        return 10
    if s.startswith("十"):
        return 10 + v[s[1]]
    if "十" in s:
        a, _, b = s.partition("十")
        return v[a] * 10 + (v[b] if b else 0)
    return v.get(s, -1) if len(s) == 1 else -1


def fix(text, nums):
    if not text:
        return text, 0
    found = {cn2int(m.group(3)) for m in LAB.finditer(text)}
    if len(found) > 1:
        return text, 0
    out, last, n = [], 0, 0
    for m in LAB.finditer(text):
        s, e = m.start(), m.end()
        outer, inner, num, c1, c2 = m.groups()
        if cn2int(num) not in nums:
            continue
        pre = text[s - 1] if s > 0 else ""
        if not outer and pre and pre not in PRE_OK:
            continue
        nxt = text[e:e + 1]
        if nxt in ("-", "－", "之", "~", "～") or (nxt.isdigit()):
            continue
        # 括號必須成對：內括號 ( 對 c1；外括號 ( 對剩下的那個
        if inner and not c1:
            continue
        close_for_outer = (c2 if inner else c1)
        if outer and not close_for_outer:
            continue
        if outer:
            rep = outer.strip() + "附圖" + close_for_outer.strip()
            tail = "" if inner else (c2 or "")
        else:
            rep = "圖" if pre in DIR or pre == "附" else "附圖"
            tail = (c2 or "") if inner else (c1 or "")
        out.append(text[last:s] + rep + tail)
        last, n = e, n + 1
    if not n:
        return text, 0
    out.append(text[last:])
    return "".join(out), n


def main(mode):
    items = json.loads((R / "docs/agent/FIGURE_LABEL_TEXT_CLEANUP.json").read_text(encoding="utf-8"))["items"]
    nums = {}
    for x in items:
        nums.setdefault(x["id"], set()).update(cn2int(str(v)) for v in x["nums_found"])
    ids = sorted(nums)
    qs, opts = {}, {}
    def fetch(c):
        q = rows("question", "id,stem_md,group_stem,explanation_md", {"id": "in.(" + ",".join(c) + ")"})
        o = rows("option", "id,question_id,content_md", {"question_id": "in.(" + ",".join(c) + ")"})
        return q, o
    with cf.ThreadPoolExecutor(6) as ex:
        for q, o in ex.map(fetch, [ids[k:k + 80] for k in range(0, len(ids), 80)]):
            qs.update({r["id"]: r for r in q})
            for r in o:
                opts[r["id"]] = r
    qpatch, opatch, rb = {}, {}, {"question": {}, "option": {}}
    for i, r in qs.items():
        p = {}
        for f in ("stem_md", "group_stem", "explanation_md"):
            new, n = fix(r[f], nums[i])
            if n:
                p[f] = new
                rb["question"].setdefault(i, {})[f] = r[f]
        if p:
            qpatch[i] = p
    for oid, r in opts.items():
        new, n = fix(r["content_md"], nums[r["question_id"]])
        if n:
            opatch[oid] = new
            rb["option"][oid] = r["content_md"]
    print(f"題 {len(ids)}；資料庫找到 {len(qs)}；改題目 {len(qpatch)}（欄位 {sum(len(p) for p in qpatch.values())}）；改選項 {len(opatch)}")
    ex_ = list(qpatch.items())[:: max(1, len(qpatch) // 12)][:12]
    for i, p in ex_:
        for f, v in p.items():
            o = qs[i][f]
            k = next((j for j in range(min(len(o), len(v))) if o[j] != v[j]), 0)
            print(f"  {f}: {o[max(0, k - 8):k + 16]!r} → {v[max(0, k - 8):k + 12]!r}")
    if mode != "apply":
        return
    (R / "out").mkdir(exist_ok=True)
    (R / "out" / f"label_text_rollback_{time.strftime('%Y%m%d_%H%M%S')}.json").write_text(json.dumps(rb, ensure_ascii=False), encoding="utf-8")
    jobs = [("question", i, p) for i, p in qpatch.items()] + [("option", o, {"content_md": v}) for o, v in opatch.items()]
    with cf.ThreadPoolExecutor(8) as ex:
        list(ex.map(lambda j: req("PATCH", f"/rest/v1/{j[0]}", j[2], {"id": f"eq.{j[1]}"}), jobs))
    print("已寫回", len(jobs))


if __name__ == "__main__":
    main(sys.argv[1])
