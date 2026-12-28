"""整行題目文字截入圖中（手動裁框）：docs/agent/FIGURE_LINE_MANUAL.json {檔名:{"k":保留框,"e":塗白框}}。"""
import json; from line_trim import ROOT, T, cut
from PIL import Image, ImageDraw
M = json.loads((ROOT / "docs/agent/FIGURE_LINE_MANUAL.json").read_text()); DONE = sorted(M)
def build(f):
    g = Image.open(ROOT / "out/figs" / f).convert("RGB"); g = cut(g, T[f]) if f in T else g; m = M[f]
    if m["e"]: ImageDraw.Draw(g).rectangle(m["e"], fill=max(g.getcolors(1 << 24))[1])
    return g.crop(m["k"])
def render(F):
    for f in F: o = ROOT / "out/redraw/png" / f; o.parent.mkdir(parents=True, exist_ok=True); build(f).save(o)
