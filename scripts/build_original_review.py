#!/usr/bin/env python3
"""自命題（清理後）→ 審題台頁面資料 web/public/original/（每科一個 gz，不進題庫）。

  python scripts/build_original_review.py <clean 資料夾> [--new <新一輪 clean 資料夾>]     # 資料夾內要有 ORIG_CLEAN.jsonl、ORIG_PENDING.jsonl（scripts/clean_original.py 產出）
"""
import collections, gzip, json, sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "web/public/original"
BATCH = {"full": "全科原創題庫（12/1）", "book1": "第一冊類題（第1-27波）", "book2": "第二冊類題（第1-40波）"}
NEW = {"full": "全科原創題庫（12/9 待收）", "book1": "第一冊類題（12/9 待收）", "book2": "第二冊類題（12/9 待收）",
       "pool": "新題池（12/9 待收）"}


def main():
    srcs = [(Path(sys.argv[1]), BATCH)]
    if "--new" in sys.argv:
        srcs.append((Path(sys.argv[sys.argv.index("--new") + 1]), NEW))
    by = collections.defaultdict(list)
    for (src, LAB), (name, st) in ((x, y) for x in srcs for y in (("ORIG_CLEAN.jsonl", "ok"), ("ORIG_PENDING.jsonl", "pending"))):
        for l in (src / name).read_text(encoding="utf-8").splitlines():
            if not l.strip():
                continue
            r = json.loads(l)
            by[r["subject"]].append({
                "id": r["id"], "bk": r["book"], "u": r["unit"], "ut": r["unit_title"], "t": r["type"], "d": r["difficulty"],
                "dc": r.get("difficulty_calibrated", True), "g": r.get("group_stem") or None, "s": r["stem"],
                "o": [[x["label"], x["content"]] for x in r["options"]], "a": r["answer"], "e": r["explanation"],
                "p": r.get("pattern_name"), "sr": r.get("scoring_rule"), "b": LAB[r["batch"]], "st": st,
                "pr": r.get("pending_reason")})
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("*"):
        f.unlink()
    idx = {}
    for s, items in by.items():
        items.sort(key=lambda x: x["id"])
        raw = json.dumps(items, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        (OUT / f"{s}.json.gz").write_bytes(gzip.compress(raw, 9))
        idx[s] = {"n": len(items), "pending": sum(x["st"] == "pending" for x in items),
                  "books": dict(collections.Counter(x["bk"] for x in items)),
                  "types": dict(collections.Counter(x["t"] for x in items)),
                  "batches": dict(collections.Counter(x["b"] for x in items))}
    (OUT / "index.json").write_text(json.dumps(idx, ensure_ascii=False), encoding="utf-8")
    print({s: v["n"] for s, v in idx.items()}, sum(v["n"] for v in idx.values()))


if __name__ == "__main__":
    main()
