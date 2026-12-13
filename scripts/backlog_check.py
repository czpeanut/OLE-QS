#!/usr/bin/env python3
"""檢查 AGENT 交回的作業包。 python scripts/backlog_check.py A5 <out資料夾>  /  A4 <out資料夾>"""
import collections, glob, gzip, json, sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
kind, out = sys.argv[1], Path(sys.argv[2])
rd = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
bad = []
if kind == "A5":
    d = R / "handoff/A5_guowen_unit"
    U = {(u["publisher"], u["grade"], u["semester"], u["code"]) for u in rd(d / "units.jsonl")}
    inp = {q["id"]: q for f in sorted(glob.glob(str(d / "input/*.jsonl"))) for q in rd(f)}
    got = {}
    for f in sorted(glob.glob(str(out / "*.jsonl"))):
        for r in rd(f):
            if r["id"] in got: bad.append((r["id"], "重複"))
            got[r["id"]] = r
    for i, r in got.items():
        q = inp.get(i)
        if not q: bad.append((i, "不在輸入")); continue
        if r.get("unit_code") is None: continue
        if (r["publisher"], q["grade"], q["semester"], r["unit_code"]) not in U: bad.append((i, "單元不存在或年級學期不符"))
        if r.get("confidence") not in ("high", "mid", "low"): bad.append((i, "confidence 無效"))
    # 同題組一致
    g = {}
    for i, r in got.items():
        gid = inp[i]["group_id"] if i in inp else None
        if gid and r.get("unit_code"): g.setdefault(gid, set()).add((r["publisher"], r["unit_code"]))
    for gid, s in g.items():
        if len(s) > 1: bad.append((gid, f"同題組單元不一致 {sorted(s)}"))
    print(f"輸入 {len(inp):,}；交回 {len(got):,}；缺 {len(set(inp) - set(got)):,}；有單元 {sum(1 for r in got.values() if r.get('unit_code')):,}；問題 {len(bad)}")
elif kind == "P2" or kind.startswith("P4_"):
    d = R / "handoff" / ("P2_pilot" if kind == "P2" else kind)
    idx = rd(d / "units_index.jsonl")
    tot = 0
    for u in idx:
        uid = u["unit_id"]
        inp = {q["id"] for q in rd(d / "units" / uid / "input.jsonl")}
        cf, lf = out / uid / "catalog.json", out / uid / "labels.jsonl"
        if not cf.is_file() or not lf.is_file(): bad.append((uid, "缺 catalog.json 或 labels.jsonl")); continue
        cat = json.loads(cf.read_text(encoding="utf-8"))
        if "types" not in cat and len(cat) == 1:  # 也接受 {單元鍵: {title, types}} 的數學目錄格式
            cat = next(iter(cat.values()))
        if isinstance(cat.get("dimensions"), dict):  # 也接受 {代號: 名稱}
            cat["dimensions"] = [{"code": k, "name": v} for k, v in cat["dimensions"].items()]
        codes = [t["code"] for t in cat.get("types", [])]
        if len(codes) != len(set(codes)) or not 3 <= len(codes) <= 20: bad.append((uid, f"題型數 {len(codes)} 不合理或代號重複"))
        dims = {x["code"] for x in cat.get("dimensions", [])}
        labs = {}
        for r in rd(lf):
            if r["id"] in labs: bad.append((r["id"], "重複"))
            labs[r["id"]] = r
        miss = inp - set(labs)
        if miss: bad.append((uid, f"缺 {len(miss)} 題"))
        extra = set(labs) - inp
        if extra: bad.append((uid, f"{len(extra)} 題不在輸入"))
        cnt, dif = collections.Counter(), collections.Counter()
        for r in labs.values():
            if r.get("pattern") not in codes and r.get("pattern") is not None: bad.append((r["id"], "題型代號不在目錄"))
            if not isinstance(r.get("difficulty"), int) or not 1 <= r["difficulty"] <= 5: bad.append((r["id"], "難度非 1–5 整數"))
            if u["科目"] in ("國文", "英語") and r.get("dimension") not in dims: bad.append((r["id"], "向度無效"))
            cnt[r.get("pattern")] += 1; dif[r.get("difficulty")] += 1
        unused = [c for c in codes if cnt[c] == 0]
        if unused: bad.append((uid, f"題型無題：{unused}"))
        if cnt[None] > 0.2 * max(len(inp), 1): bad.append((uid, f"null 題型過多 {cnt[None]}／{len(inp)}"))
        if len([k for k in dif if k]) < 3: bad.append((uid, f"難度分布過窄 {dict(dif)}"))
        tot += len(labs)
        print(f"{uid}: {len(labs)}/{len(inp)} 題，{len(codes)} 題型，null {cnt[None]}，難度 {dict(sorted(dif.items()))}")
    print(f"共 {tot} 題；問題 {len(bad)}")
elif kind == "P3":
    d = R / "handoff/P3_prereq"
    U = {u["unit_id"]: u for u in rd(d / "units.jsonl")}
    E = rd(out / "edges.jsonl")
    g = collections.defaultdict(set)
    for e in E:
        a, b = e["unit_id"], e["prereq"]
        if a not in U or b not in U: bad.append((a, f"id 不存在 {b}")); continue
        if a == b: bad.append((a, "自指")); continue
        if e.get("strength") not in ("strong", "weak"): bad.append((a, "strength 無效"))
        ya, yb = (U[a]["年級"] or 0, U[a]["學期"] or 0), (U[b]["年級"] or 0, U[b]["學期"] or 0)
        if e.get("strength") == "strong" and yb > ya: bad.append((a, f"strong 前置在更後面的學期 {b}"))
        g[a].add(b)
    seen, stack = {}, []
    def dfs(n):
        seen[n] = 1
        for m in g[n]:
            if seen.get(m) == 1: bad.append((n, f"有環 → {m}"))
            elif m not in seen: dfs(m)
        seen[n] = 2
    sys.setrecursionlimit(10000)
    for n in list(g): 
        if n not in seen: dfs(n)
    print(f"單元 {len(U)}；邊 {len(E)}；有前置的單元 {len(g)}；問題 {len(bad)}")
else:
    d = R / "handoff/A4_english_publisher"
    inp = {p["paper_id"] for p in rd(d / "papers.jsonl")}
    got = rd(out / "papers.jsonl")
    for r in got:
        if r["paper_id"] not in inp: bad.append((r["paper_id"], "不在輸入"))
        if r.get("publisher") not in ("康軒", "翰林", "南一", None): bad.append((r["paper_id"], "出版社無效"))
        if r.get("publisher") and not r.get("evidence"): bad.append((r["paper_id"], "缺證據"))
    print(f"輸入 {len(inp)}；交回 {len(got)}；缺 {len(inp - {r['paper_id'] for r in got})}；有版本 {sum(1 for r in got if r.get('publisher'))}；問題 {len(bad)}")
for b in bad[:30]: print(" ", b)
sys.exit(1 if bad else 0)
