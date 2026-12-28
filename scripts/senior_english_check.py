#!/usr/bin/env python3
"""高中英文原創題驗收：重複、選項、題組編號、解析與答案一致、語言混雜。
  python scripts/senior_english_check.py <ALL.jsonl>"""
import collections, json, re, sys
R = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
C, EX = collections.Counter(), collections.defaultdict(list)
def bad(k, r): C[k] += 1; EX[k].append(r["id"])
n = lambda s: re.sub(r"[\W_]+", "", (s or "").lower())
seen, stems = {}, collections.defaultdict(list)
P = collections.defaultdict(list)
for r in R:
    o = [x["content"].strip() for x in r["options"]]; a = r["answer"][0]; at = o[ord(a) - 65]; cat = r["unit"][-3:]; e = r["explanation"]; s = r["stem"]
    if len(set(map(str.lower, o))) < 4: bad("選項重複", r)
    k = (n(r["group_stem"]), n(s), tuple(sorted(map(n, o))))
    if k in seen: bad("整題重複", r)
    seen[k] = r["id"]; stems[(n(r["group_stem"]), n(s))].append(r["id"])
    if not e.rstrip().endswith(f"故選 ({a})。"): bad("解析結尾與答案不符", r)
    if cat == "VOC" and at.lower() not in e.lower(): bad("詞彙解析未提到答案", r)
    if r["group_stem"]: P[r["group_stem"]].append(r)
    if cat in ("CLZ", "RDG") and not r["group_stem"] and len(s) < 200: bad("題組題沒有短文", r)
    if re.search(r"[\u4e00-\u9fff]", " ".join(o)) and cat != "TRN": bad("英文題選項含中文", r)
    if re.search(r"自撰|改寫自|出處|課本|龍騰|三民|翰林|東大|南一", s + (r["group_stem"] or "")): bad("提到出處或版本", r)
    if re.search(r"\?\?|�|TODO|\bN/A\b|<[a-z/]", s + " ".join(o) + e): bad("亂碼或標記", r)
print(len(R), dict(C)); [print(k, v[:4]) for k, v in EX.items()]
print("題組", len(P), collections.Counter(len(v) for v in P.values()).most_common(12)); print("題組/單元", collections.Counter((v[0]["unit"][-3:]) for v in P.values()), "無題組", collections.Counter(r["unit"][-3:] for r in R if not r["group_stem"]))
print("同題幹多題", sum(1 for v in stems.values() if len(v) > 1), "多出", sum(len(v) - 1 for v in stems.values()))
# 空格編號：題幹提到的格號是否在短文
m = b2 = 0
for g, v in P.items():
    nums = set(re.findall(r"__\((\w+)\)__", g))
    for r in v:
        if r["unit"][-3:] == "CLZ":
            q = set(re.findall(r"__\((\w+)\)__", r["stem"]))
            if q and not q <= nums: m += 1; EX["格號不在短文"].append(r["id"])
            if not nums: b2 += 1
print("格號不在短文", m, EX["格號不在短文"][:4], "短文無空格", b2)
