#!/usr/bin/env python3
"""去掉「如附圖(五)」「【圖一】」這類原卷圖號：整題（題組則整組）只提到一個圖號、且只有一張附圖時，改成「如圖／附圖」。
  python scripts/normalize_figure_label.py plan          # → docs/agent/FIGURE_LABEL_TEXT.json（id、欄位、舊、新）
  python scripts/normalize_figure_label.py apply <i> <n> # 寫回資料庫（分片）；原文與現況不符者略過並列出
"""
import collections, gzip, json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; OUT = R / ("docs/agent/FIGURE_LABEL_TEXT_2.json" if "--second" in sys.argv else "docs/agent/FIGURE_LABEL_TEXT.json"); sys.path[:0] = [str(R), str(R / "scripts")]
ZH = "[一二三四五六七八九十]{1,3}"; NUM = rf"(?:[0-9０-９]{{1,2}}(?:[-－][0-9]{{1,2}})?|{ZH})"; OB, CB = r"[（(【\[〔]", r"[）)】\]〕]"; PRE = "[附右左上下]"
POS = r"(?:[右左上下][列方側面邊]?|附|如[右下上附左])"; VERB = set("於是到指請將據考與問關成響製察看了入有斷認對則在從由依照為及和按且用示的以見閱覽讀觀參若當後中該應請此若個得出來自比附右左上下合過即屬近述通善下列說呈回述論知")
LAB = re.compile(rf"(?P<a>{POS}?圖\s*)?(?P<o>{OB})\s*{PRE}?圖\s*(?P<ib>{OB})?\s*(?P<n1>{NUM})\s*(?(ib){CB}\s*){CB}"   # 【圖一】、右圖（圖一）
                 rf"|(?P<c>[\u4e00-\u9fff]?)圖\s*{OB}\s*(?P<n2>{NUM})\s*{CB}"                        # 右圖(五)、地圖(五)
                 rf"|(?P<q>{PRE}?)(?<=[\s，。、：；？！「」（）(),.:;?如附右左上下由從據依於在看照考與和見將以按且則是▲*])圖\s*(?P<n3>{NUM})(?![0-9０-９一二三四五六七八九十])(?!\s*[年月日張個種幅倍次組等類格題級條維步角邊致樣般起些直%．.])"  # 圖五
                 rf"|(?m:^)圖\s*(?P<n4>{NUM})(?=[是為中的、，])")
ANY = re.compile(rf"圖\s*{OB}?\s*(?:{NUM}|[A-Za-zＡ-Ｚ])")
num = lambda m: next(v for v in (m["n1"], m["n2"], m["n3"], m["n4"]) if v)


def fix(t):
    t = re.sub(rf"[（(]\s*(【\s*圖\s*{NUM}\s*】)\s*[）)]", r"\1", t)
    t = re.sub(rf"圖\s*圖(?=\s*{OB})", "圖", t); t = re.sub(rf"(?<![以之])[下上右左]\s*(?=【\s*圖)", "", t)
    def sub(m):
        b = t[:m.start()]; z = t[m.end():].lstrip()[:1]; e = b.rstrip()[-1:]
        if m["n1"]:
            if m["a"]: return "圖" if m["a"].strip() == "圖" and "\u4e00" <= e <= "\u9fff" and e not in VERB and e != "如" else "\1"
            if e == "附" and m["o"] in "（(": return "\1"
            if m["o"] in "（(": return "\1" if e in ("如", "依", "據", "由", "於", "在") else "" if e == "圖" else "（附圖）"
            if e == "如": return "\1"
            return "（附圖）" if "\u4e00" <= e <= "\u9fff" and e not in VERB and z in "。，？、）；" else "\1"
        c = m["c"] or ""   # 圖前一字：複合名詞（地圖、示意圖）只去號碼
        if c and c not in VERB and c != "如":
            w = b[-1:] + c
            if re.fullmatch('[右左上下][列方側面邊]', w): return c + "\1"
            if w == "地理" or c in "歷公地" and not (c == "地" and z != "" and True): return "\1" if c != "地" else "地圖"
            return c + "圖"
        return ("" if c in "附右左上下" else c) + "\1"
    s = LAB.sub(sub, t); s = re.sub(rf"(如?)\s*(?:(?:[右左上下][列方側面邊]|[右左上下附])\s*)?\1".replace("\\1", "\1"), lambda m: "如圖" if m[1] else "附圖", s)
    s = re.sub("(?<![以之])[右左上下]附圖|《附圖》|地附圖|歷附圖|歷史附圖|地理附圖", "附圖", s); return re.sub(r"(附圖|如圖)[ \t]+(?=[\u4e00-\u9fff，。])", r"\1", s)


def rows_():
    for l in gzip.open(R / "data/export/questions.jsonl.gz", "rt", encoding="utf-8"): yield json.loads(l)


def plan2():
    """第二輪：題組或帶選項圖者逐題看。圖號只在本題出現、本題只有一張題幹圖、題組共用文字與共用圖都沒有圖號"""
    G = collections.defaultdict(list)
    for q in rows_(): G[q["group_id"] or q["id"]].append(q)
    P, C = [], collections.Counter()
    for L in G.values():
        N = {}
        for q in L:
            T = [("stem", q["stem"] or "")] + [(o["label"], o["text"] or "") for o in q["options"]]; N[q["id"]] = (T, {num(m) for _, t in T for m in LAB.finditer(t)})
        shared = any(q["shared_images"] for q in L) or any(LAB.search(q["group_stem"] or "") for q in L)
        for q in L:
            T, ids = N[q["id"]]
            if not ids: continue
            main = [x for x in q["images"] if x.get("label") is None]
            if len(ids) > 1 or len(main) != 1: C["多圖號或圖數不符"] += 1; continue
            if shared: C["共用圖"] += 1; continue
            if any(ids & v[1] for k, v in N.items() if k != q["id"]): C["他題引用"] += 1; continue
            new = [(f, t, fix(t)) for f, t in T if LAB.search(t)]
            if any(ANY.search(n) for *_, n in new): C["仍有圖號"] += 1; continue
            C["可改"] += 1; P += [dict(id=q["id"], f=f, old=t, new=n) for f, t, n in new if n != t]
    OUT.write_text(json.dumps(P, ensure_ascii=False, indent=0) + "\n", encoding="utf-8"); print(C, len(P), "欄位")


def plan():
    G = collections.defaultdict(list)
    for q in rows_(): G[q["group_id"] or q["id"]].append(q)
    P, C = [], collections.Counter()
    for g, L in G.items():
        T = [(q["id"], "stem", q["stem"] or "") for q in L] + [(q["id"], "group", q["group_stem"] or "") for q in L] + [(q["id"], o["label"], o["text"] or "") for q in L for o in q["options"]]
        ids = {num(m) for *_, t in T for m in LAB.finditer(t)}
        if not ids: continue
        img = {x["file"] for q in L for x in q["images"] + q["shared_images"]} | {o["image"] if isinstance(o["image"], str) else str(o["image"]) for q in L for o in q["options"] if o.get("image")}
        if len(ids) > 1 or len(img) != 1: C["多圖號或多圖" if img else "無圖"] += 1; continue
        if len({x["paper_id"] for x in L}) > 1: C["跨卷"] += 1; continue
        new = [(i, f, t, fix(t)) for i, f, t in T if LAB.search(t)]
        if any(ANY.search(n) or re.search(rf"圖\s*[～~、及和與至到-]\s*{OB}?\s*{NUM}\s*{CB}", n) for *_, n in new): C["仍有圖號"] += 1; continue
        C["可改"] += 1; P += [dict(id=i, f=f, old=t, new=n) for i, f, t, n in new if n != t]
    OUT.write_text(json.dumps(P, ensure_ascii=False, indent=0) + "\n", encoding="utf-8"); print(C, len(P), "欄位")


if __name__ == "__main__":
    if sys.argv[1] == "plan": plan2() if "--second" in sys.argv else plan()
    if sys.argv[1] == "apply":
        import concurrent.futures as cf, threading
        from junior_apply_review import req
        from junior_review_tool import rows
        P = collections.defaultdict(dict)
        for p in json.loads(OUT.read_text()): P[p["id"]][p["f"]] = (p["old"], p["new"])
        ids = sorted(P)[int(sys.argv[2])::int(sys.argv[3])]; miss = []; done = [0]
        def one(ch):
            db = {r["id"]: r for r in rows("question", "id,stem_md,group_stem", {"id": f"in.({','.join(ch)})"})}
            op = {(r["question_id"], r["label"]): r["content_md"] for r in rows("option", "question_id,label,content_md", {"question_id": f"in.({','.join(ch)})"})}
            for i in ch:
                b = {}
                for f, (a, n) in P[i].items():
                    cur = db[i][{"stem": "stem_md", "group": "group_stem"}[f]] if f in ("stem", "group") else op[i, f]
                    if cur == n: continue
                    if cur != a and fix(cur or "") != n: miss.append((i, f)); continue
                    if f in ("stem", "group"): b[{"stem": "stem_md", "group": "group_stem"}[f]] = n
                    else: req("PATCH", "/rest/v1/option", {"content_md": n}, {"question_id": f"eq.{i}", "label": f"eq.{f}"})
                if b: req("PATCH", "/rest/v1/question", b, {"id": f"eq.{i}"})
                done[0] += 1
        with cf.ThreadPoolExecutor(16) as ex: list(ex.map(one, [ids[k:k + 20] for k in range(0, len(ids), 20)]))
        print("完成", done[0], "不符", miss)
    if sys.argv[1] == "snapshot":
        P = collections.defaultdict(dict); n = 0; out = []; f = R / "data/export/questions.jsonl.gz"
        for p in json.loads(OUT.read_text()): P[p["id"]][p["f"]] = (p["old"], p["new"])
        for l in gzip.open(f, "rt", encoding="utf-8"):
            i = re.search(r'"id": ?"([^"]+)"', l)[1]
            if i in P:
                d = json.loads(l); n += 1
                for k, (a, b) in P[i].items():
                    if k in ("stem", "group"): d[{"stem": "stem", "group": "group_stem"}[k]] = b
                    else: next(o for o in d["options"] if o["label"] == k)["text"] = b
                l = json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n"
            out.append(l)
        with open(f, "wb") as h, gzip.GzipFile(fileobj=h, mode="wb", mtime=0, filename="") as g: g.write("".join(out).encode())
        print("快照更新", n, len(out))
