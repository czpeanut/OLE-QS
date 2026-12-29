#!/usr/bin/env python3
"""由 txt_*.jsonl 找殘留題文 → out/figure_quality/remnant.json [{f,why,hits:[[x0,y0,x1,y1,文字,種類]]}]
種類：paper＝與同卷題文連續 4 字以上相同且不屬本圖該有的字；opt＝圖內選項標號；num＝題號；frag＝貼左右邊、只有半截的字"""
import collections, glob, gzip, json, re
from pathlib import Path
R = Path(__file__).resolve().parent.parent; Q = R / "out/figure_quality"
try:
    from opencc import OpenCC; TC = OpenCC("s2t").convert
except ImportError: TC = lambda t: t
N = lambda t: re.sub(r"[^\w\u4e00-\u9fff]", "", re.sub(r"\\[a-z]+", "", TC(t or ""))).lower()
refs = json.loads((Q / "refs.json").read_text()); O = {}
for p in glob.glob(str(Q / "txt_*.jsonl")):
    for l in open(p, encoding="utf-8"):
        try: r = json.loads(l); O[r["f"]] = r
        except ValueError: pass
docs = {f.split("/")[0] for f in O}; T = collections.defaultdict(list)
for l in gzip.open(R / "data/export/questions.jsonl.gz", "rt", encoding="utf-8"):
    q = re.search(r'"id": ?"([^"]+)"', l)[1]; d = re.sub(r"_s\d+_\w+$", "", q)
    if d in docs: r = json.loads(l); T[d].append(N(r["stem"]) + "|" + N(r["group_stem"]) + "|" + "|".join(o["label"].lower() + N(o["text"]) for o in r["options"]))
def lcs(t, s, k=4):
    b = 0
    for i in range(len(t) - k + 1):
        while i + b + 1 <= len(t) and t[i:i + b + 1] in s: b += 1
    return b
out = []; cj = lambda t: sum("\u4e00" <= c <= "\u9fff" for c in t)
for f, r in O.items():
    S = "¦".join(T.get(f.split("/")[0], [])); H = []; opt = refs[f]["role"] == "opt"
    for x0, y0, x1, y1, t, c in r["t"]:
        n = N(t); edge = x0 < .02 or x1 > .98; tb = y0 < .03 or y1 > .97
        if c < .4 and not edge: continue
        if re.match(r"^[\(（]\s*[A-Ea-e]\s*[\)）]", t) and x0 < .35 and y0 < .5: H.append([x0, y0, x1, y1, t, "opt"]); continue
        if re.match(r"^\d{1,2}\s*[\.、．]\s*[\(（]?\s*[\)）]?", t) and cj(t) >= 2 and y0 < .2: H.append([x0, y0, x1, y1, t, "num"]); continue
        k = lcs(n, S)
        if (edge or tb) and cj(n) >= 4 and k >= max(4, .6 * len(n)): H.append([x0, y0, x1, y1, t, "paper"])
        elif edge and cj(n) >= 2 and k >= 2 and re.search(r"[？?。，,；;：:]|何|的|是|為|下列|者", t): H.append([x0, y0, x1, y1, t, "frag"])
    if H: out.append({"f": f, "role": refs[f]["role"], "hits": H})
(Q / "remnant.json").write_text(json.dumps(out, ensure_ascii=False)); print("掃描", len(O), "命中", len(out), collections.Counter(h[5] for x in out for h in x["hits"]))
