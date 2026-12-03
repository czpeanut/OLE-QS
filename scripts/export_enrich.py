#!/usr/bin/env python3
"""為匯出的 questions.jsonl.gz 加上衍生欄位（只用既有欄位直接對應，不做內容猜測）。
python scripts/export_enrich.py [匯出資料夾，預設 data/export]；可重複執行。

新增欄位：
  answer_grade  答案可靠度：A 原卷答案（verified）／B 兩模型一致／C 多數決或單模型／D 缺答案或有爭議
  group_size    同一 group_id 的題數（非題組為 0）
  standalone    可獨立出題：非題組小題，且沒有共用題幹／共用文字／共用圖
"""
import collections, gzip, json, sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent


def grade(q):
    st, src = q.get("answer_status"), q.get("answer_source")
    if st == "verified":
        return "A"
    if st == "ai_generated" and src == "ai:gemini+qwen":
        return "B"
    if st == "ai_generated":
        return "C"
    return "D"


def enrich(rows):
    size = collections.Counter(q["group_id"] for q in rows if q.get("group_id"))
    for q in rows:
        q["answer_grade"] = grade(q)
        q["group_size"] = size[q["group_id"]] if q.get("group_id") else 0
        q["standalone"] = not (q.get("group_id") or q.get("group_stem") or q.get("shared_text") or q.get("shared_images"))
    return rows


def main(out: Path) -> None:
    f = out / "questions.jsonl.gz"
    rows = enrich([json.loads(l) for l in gzip.open(f, "rt", encoding="utf-8")])
    with gzip.open(f, "wt", encoding="utf-8", compresslevel=9) as g:
        for q in rows:
            g.write(json.dumps(q, ensure_ascii=False, separators=(",", ":")) + "\n")
    c = collections.Counter(q["answer_grade"] for q in rows)
    print(f"{len(rows):,} 題；answer_grade {dict(sorted(c.items()))}；standalone {sum(q['standalone'] for q in rows):,}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else R / "data/export")
