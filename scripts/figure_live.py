"""附圖目前線上版在本機的哪個檔：live(檔名) → Path"""
import json
from functools import lru_cache
from pathlib import Path
R = Path(__file__).resolve().parent.parent
@lru_cache(None)
def _sets():
    g = json.loads((R / "docs/agent/FIGURE_REDRAW.json").read_text()); late = ("rotate_", "leftover_", "descreen_", "remnant_", "coarse_", "redo_")   # 在清理（FIGURE_CLEANED）之後上傳的模組
    return {f for m, L in g.items() if m.startswith(late) for f in L}, set(json.loads((R / "docs/agent/FIGURE_CLEANED.json").read_text()))
def live(f):
    late, cl = _sets(); p = [R / "out/redraw/png" / f, R / "out/figs" / f]
    if f in cl and f not in late: p.insert(0, R / "out/clean/png" / f)
    return next((q for q in p if q.is_file()), None)
