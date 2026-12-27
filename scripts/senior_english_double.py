"""高中英文文法題：找出兩個選項都合文法的典型雙解。回傳 {id: 理由}。"""
import re
def base(o): return re.sub(r"^to ", "", o)
def ing(o): return o.endswith("ing") or bool(re.match(r"\w+ing\b", o))
def doubles(rows):
    out = {}
    for r in rows:
        cat = r["unit"][-3:]
        if cat not in ("GRM", "CLZ", "VOC"): continue
        s = r["stem"]
        if cat == "CLZ":
            continue
        o = [x["content"].strip().lower() for x in r["options"]]; a = o[ord(r["answer"][0]) - 65]; W = set(o)
        i = s.find("__"); pre = s[:i].strip().lower(); post = s[i:].lstrip("_ ").lower()
        if i < 0: continue
        to = {x[3:] for x in o if x.startswith("to ")}; bare = {x for x in o if not x.startswith("to ") and not ing(x)}
        def fam(x, y): return x[:3] == y[:3]
        has_ing = any(ing(x) for x in o); alt = lambda kind: any(k != a for k in kind)
        why = None
        if re.search(r"\brather than$", pre) and ing(a) and any(fam(b, a) and b + "ing" != a and not b.endswith("ed") for b in bare): why = "rather than 後原形與 V-ing 皆可"
        if re.search(r"\brather than$", pre) and a in bare and has_ing and any(ing(x) and fam(x, a) for x in o): why = "rather than 後原形與 V-ing 皆可"
        if re.search(r"\b(help|helps|helped|helping)( \w+){1,5}$", pre) and ((a in bare and a in to) or (a.startswith("to ") and a[3:] in bare)): why = "help＋受詞後原形與 to V 皆可"
        if re.search(r"\b(start|starts|started|begin|begins|began|begun|continue|continues|continued|like|likes|liked|love|loves|loved|hate|hates|hated|prefer|prefers|preferred)$", pre) and ((ing(a) and any(fam(t, a) for t in to)) or (a.startswith("to ") and any(ing(x) and fam(x, a[3:]) for x in o))): why = "該動詞後 to V 與 V-ing 皆可"
        if re.search(r"\b(see|saw|seen|watch|watched|hear|heard|notice|noticed|feel|felt|observe|observed)( [\w'-]+){1,6}$", pre) and ((ing(a) and any(fam(b, a) and not re.search(r"(ed|en|s)$", b) and " " not in b for b in bare)) or (a in bare and not a.endswith("ed") and any(ing(x) and fam(x, a) and " " not in x for x in o))): why = "感官動詞後原形與 V-ing 皆可"
        if {"that", "which"} <= W and a in ("that", "which") and not re.search(r"(,|\bin|\bon|\bat|\bfor|\bto|\bwith|\bfrom|\bby|\bof|\bwhich)$", pre) and not re.search(r"\b(all|everything|anything|nothing|only|first|last|best|most|\w+est|very|it \w+)\b", pre): why = "限定關係子句 that／which 皆可（須人工看）"
        if {"who", "that"} <= W and a in ("who", "that") and not pre.endswith(","): why = "限定關係子句 who／that 皆可（須人工看）"
        if {"who", "whom"} <= W and a == "whom" and not re.search(r"\b(to|with|for|from|of|by|at|on|in|about)$", pre): why = "受格關代 who／whom 皆可（須人工看）"
        if {"whether", "if"} <= W and a in ("whether", "if"): why = "名詞子句 whether／if（須人工看）"
        if a in bare and "should " + a in W or a.startswith("should ") and a[7:] in W: why = "建議動詞後 should 可省略"
        if {"although", "though"} <= W or {"as if", "as though"} <= W or {"because", "since"} <= W and a in ("because", "since") or {"however", "nevertheless"} <= W and a in ("however", "nevertheless") or {"besides", "in addition"} <= W: why = "同義連接詞同時出現"
        if why: out[r["id"]] = why
    return out
if __name__ == "__main__":
    import json, sys, collections
    R = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]; d = doubles(R); B = {r["id"]: r for r in R}
    g = collections.defaultdict(list); [g[w].append(i) for i, w in d.items()]
    for w, ids in g.items():
        print("##", w, len(ids))
        for i in ids[:int(sys.argv[2]) if len(sys.argv) > 2 else 6]: r = B[i]; print("  ", i[11:], r["stem"][:190], "|", " / ".join(("*" if x["label"] == r["answer"][0] else "") + x["content"] for x in r["options"]))
