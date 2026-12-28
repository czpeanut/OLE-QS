"""整行題目文字截入圖中：依 docs/agent/FIGURE_LINE_TRIM.json（{檔名:[上,右,下,左]}）裁切。底圖＝第一輪殘字裁切後的成品，無則原圖。"""
import json, sys; from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]; C = json.loads((ROOT / "docs/agent/FIGURE_LINE_TRIM.json").read_text()); T = json.loads((ROOT / "docs/agent/FIGURE_EDGE_TRIM.json").read_text()); DONE = sorted(C)
def cut(g, c): w, h = g.size; t, r, b, l = c; return g.crop((l, t, w - r, h - b))
def build(f): g = Image.open(ROOT / "out/figs" / f).convert("RGB"); return cut(cut(g, T[f]) if f in T else g, C[f])
def render(F):
    for f in F: o = ROOT / "out/redraw/png" / f; o.parent.mkdir(parents=True, exist_ok=True); build(f).save(o)
