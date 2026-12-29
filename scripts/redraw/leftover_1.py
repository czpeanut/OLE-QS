"""最後一輪目視找到、仍夾帶題文或截壞的附圖 12 張（第 0 張與題目無關，另行解除連結）。"""
import sys, json; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent.parent)]
from pitou_geo_3 import *
import rotate_1 as r1
from tag_png_dpi import tag as dpi_tag
from PIL import Image
import io
ROOT = r1.ROOT; F = json.loads((Path(__file__).parent / "leftover_1_files.json").read_text()); SRC = ROOT / "out/leftover_src"
ALL = (0, 0, 460, 300)   # 裁切框：每張縮進 456×285、左上角 (0,12)
C = {2: (ALL, [(0, 0, 92, 46), (0, 236, 104, 300)]), 3: ((88, 0, 252, 300), []), 4: (ALL, [(0, 0, 54, 225)]), 5: ((0, 56, 300, 300), []), 6: ((0, 50, 460, 300), [(0, 0, 94, 102), (0, 190, 62, 250)]), 9: ((55, 42, 325, 277), [(0, 0, 150, 68)]), 10: ((139, 14, 396, 292), []), 11: ((12, 22, 240, 262), []), 12: ((0, 0, 300, 234), [])}
def src(f):
    p = SRC / f
    if not p.is_file(): q = next(q for q in (ROOT / "out/clean/png" / f, ROOT / "out/redraw/png" / f, ROOT / "out/figs" / f) if q.is_file()); p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(q.read_bytes())
    return p
def crop(i):
    im = Image.open(src(F[i])); d = im.info.get("dpi", (220,))[0]; g = im.convert("RGB"); w, h = g.size; s = min(456 / w, 285 / h); q = lambda b: tuple(round(min(m, max(0, v))) for v, m in zip((b[0] / s, (b[1] - 12) / s, b[2] / s, (b[3] - 12) / s), (w, h, w, h)))
    for b in C[i][1]: g.paste((255, 255, 255), q(b))
    g = g.crop(q(C[i][0]))
    if i == 5: import numpy as np; a = np.asarray(g).copy(); a[(a.min(2) > 225) & (a.max(2).astype(int) - a.min(2) < 10)] = 255; g = Image.fromarray(a)
    b = io.BytesIO(); r1.trim(g).save(b, "PNG"); o = ROOT / "out/redraw/png" / F[i]; o.parent.mkdir(parents=True, exist_ok=True); o.write_bytes(dpi_tag(b.getvalue(), round(d) if d > 100 else 220))
SV = []
def S(i, w, h, *b): raw(F[i], w, h, PAT + "".join(b)); SV.append(F[i])
Xp = lambda lo, la: ((lo - 108) * 3.6, (34 - la) * 3.6); e = lambda a, b, rx, ry, t: f'<ellipse class="l d" style="fill:#fff" cx="{R(Xp(a, b)[0])}" cy="{R(Xp(a, b)[1])}" rx="{rx}" ry="{ry}"/>' + tag(*Xp(a, b), t, 21)
rings = [[((a + 360) if a < -20 else a, b) for a, b in q] for q in geo("world")]; rings = [q for q in rings if any(105 < a < 250 and -52 < b < 36 for a, b in q) and max(a for a, _ in q) - min(a for a, _ in q) < 170]
S(1, 460, 305, clip("".join(ringp([Xp(*c) for c in q], "#dcdcdc") for q in rings), 0, 0, 460, 300), rect(0, 0, 460, 300), line(Xp(108, 0), Xp(235, 0), cls="d th"), halo(436, Xp(0, 0)[1] - 9, "赤道", "t", 13), line(Xp(180, 34), Xp(180, -49), cls="d"), halo(Xp(180, 0)[0], 14, "180°", "n", 14), e(149, 9, 62, 24, "甲"), e(160, -11, 44, 25, "乙"), e(206, -10, 62, 62, "丙"), halo(*Xp(134, -25), "澳洲", "t", 15), halo(Xp(172, -42)[0] + 38, Xp(172, -42)[1], "紐西蘭", "t", 14), halo(Xp(215, 25)[0], Xp(0, 25)[1], "太平洋", "t", 16))
gx, gy = lambda v: 165 + v * 34, lambda v: 150 - v * 34
S(7, 440, 235, *[dot(gx(a), gy(b), 4) + halo(gx(a) + dx, gy(b) + dy, t, "t", 16) for a, b, t, dx, dy in ((0, 0, "遊樂園", 0, -16), (6, 0, "飲料商店", 0, -16), (7, -1, "旅館", 0, 18), (-2, 3, "東京體育館", 0, -16), (-4, 0, "公園", 0, -16))], arr(400, 60, 400, 22), tx(400, 10, "北", "t", 15), rect(-5, -10, 445, 240))
V = [(70, 3), (75, 6), (80, 4), (85, 4), (90, 6), (95, 3)]; px, py_ = lambda v: 70 + (v - 65) * 8, lambda v: 215 - v * 27
S(8, 390, 255, *[line((62, py_(v)), (355, py_(v)), cls="g") + tx(48, R(py_(v)), v, "n", 15, "end") for v in range(0, 8)], line((62, 10), (62, 215), (365, 215)), *[tx(px(v), 232, v, "n", 15) for v in range(70, 101, 5)], line(*[(px(a), py_(b)) for a, b in V], w=2.2), *[dot(px(a), py_(b), 3.4) for a, b in V], tx(62, -4, "次數（人）", "t", 15), tx(350, 252, "成績（分）", "t", 15))
DONE = [F[i] for i in range(1, 13)]
def render(files, _r=render):
    _r(SV); [crop(i) for i in C]
if __name__ == "__main__":
    render(DONE); r1.F = F; r1.sheet(list(range(1, 13)), "/tmp/l.png", 4, 460, 300)
