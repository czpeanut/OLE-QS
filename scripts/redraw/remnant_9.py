"""原卷頁尾被切斷的兩張圖補畫、兩張選項／題幹圖下緣殘字裁掉"""
import io, sys; from pathlib import Path
import remnant_lib as L, remnant_4 as R; from PIL import ImageDraw; from tag_png_dpi import tag
A, B = "doc_113_新北_中平_數學_g8s1e3/s1_18_f1.png", "doc_113_新北_中平_數學_g8s2e3/s1_26_f1.png"
def flu():
    im, d = R.cv(430, 300); X = lambda v: 60 + v * 3.6; Y = lambda v: 250 - v * 2.2; V = [(0, 0), (10, 4), (20, 12), (30, 27), (40, 50), (50, 64), (60, 71), (70, 85), (80, 93), (90, 100)]
    for v in range(0, 101, 20): R.ln(d, (60, Y(v)), (392, Y(v)), w=.8, c="#999"); R.tx(d, 42, Y(v), str(v), 14)
    for v in range(0, 91, 10): R.ln(d, (X(v), Y(0)), (X(v), Y(100)), w=.8, c="#999"); R.tx(d, X(v), 265, str(v), 14)
    R.ln(d, *[(X(a), Y(b)) for a, b in V], w=2.4)
    for a, b in V: x, y = X(a) * 3, Y(b) * 3; d.ellipse([x - 11, y - 11, x + 11, y + 11], fill="#111")
    for a, b in V[2:7] + V[-1:]: R.tx(d, X(a) - 10, Y(b) - 13, str(b), 14)
    for dx, dy, r in ((0, 0, 27), (-20, 8, 13), (20, 10, 14), (6, 24, 12), (-12, -20, 11), (24, -14, 8), (-30, 26, 4), (34, 24, 4)): x, y = X(75) + dx, Y(89) + dy; d.ellipse([(x - r) * 3, (y - r) * 3, (x + r) * 3, (y + r) * 3], fill="#111")
    R.tx(d, 75, 14, "累積相對次數（％）", 15, R.TF); R.tx(d, 390, 287, "年齡（歲）", 15, R.TF); return im
def tri():
    im, d = R.cv(320, 260); b, a, c = (30, 40), (280, 108), (178, 232); p = (30 + 250 * .33, 40 + 68 * .33); R.ln(d, b, a, c, b, a, w=2.4); d.ellipse([(v - 4) * 3 for v in p] + [(v + 4) * 3 for v in p], fill="#111")
    for q, t in ((( 14, 30), "B"), ((298, 106), "A"), ((180, 250), "C"), ((p[0] + 4, p[1] - 16), "P")): R.tx(d, *q, t, 20, R.FT.replace("DejaVuSans", "DejaVuSerif"))
    return im
E = __import__("json").loads(Path(__file__).with_suffix(".json").read_text()); DONE = [A, B, *E]
def render(files):
    for f, g in ((A, flu), (B, tri)): b = io.BytesIO(); L.C.trim(g()).save(b, "PNG", optimize=True); p = L.OUT / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(tag(b.getvalue(), 290))
    L.render(E)
