"""選項圖缺一格或裁壞：依題意補畫、拼接"""
import io, sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
import numpy as np, remnant_lib as L; from PIL import Image, ImageDraw, ImageFont; from tag_png_dpi import tag
S = 3; FT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"; TF = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
def cv(w, h): im = Image.new("RGB", (w * S, h * S), "white"); return im, ImageDraw.Draw(im)
def ln(d, *p, w=2.2, c="#111"): d.line([(x * S, y * S) for x, y in p], fill=c, width=round(w * S), joint="curve")
def ar(d, a, b, w=2.2, c="#111", k=9):
    ln(d, a, b, w=w, c=c); v = np.array(b, float) - a; v /= np.hypot(*v); n = np.array([-v[1], v[0]]); e = np.array(b, float); d.polygon([tuple(q * S) for q in (e + v * k * .4, e - v * k * .8 + n * k * .42, e - v * k * .8 - n * k * .42)], fill=c)
def tx(d, x, y, t, s=17, f=FT): d.text((x * S, y * S), t, fill="#111", font=ImageFont.truetype(f, s * S), anchor="mm")
def ellipse(up_p, up_q):
    """P 在左（近日點側）、Q 在右；up_* 為箭號長（正＝向上）"""
    im, d = cv(250, 170); d.ellipse([35 * S, 35 * S, 215 * S, 135 * S], outline="#111", width=2 * S)
    for a in range(35, 215, 9): ln(d, (a, 85), (a + 5, 85), w=1.2)
    for a in range(35, 135, 9): ln(d, (125, a), (125, a + 5), w=1.2)
    d.ellipse([84 * S, 77 * S, 100 * S, 93 * S], fill="#999"); d.ellipse([122 * S, 82 * S, 128 * S, 88 * S], fill="#111"); tx(d, 92, 64, "F"); tx(d, 139, 72, "O"); tx(d, 92, 107, "太陽", 16, TF); tx(d, 20, 78, "P"); tx(d, 231, 94, "Q")
    ar(d, (35, 85), (35, 85 - up_p)); ar(d, (215, 85), (215, 85 - up_q)); return im
def axes(xl, yl, neg=False):
    im, d = cv(230, 170); y0 = 90 if neg else 145; ar(d, (35, 160 if neg else 145), (35, 18)); ar(d, (35, y0), (212, y0)); tx(d, 222, y0 + 1, xl); tx(d, 20, 22, yl); tx(d, 23, y0 + 2, "0", 14); return im, d
def supply():
    im, d = cv(190, 170); ar(d, (30, 148), (30, 15), w=1.8); ar(d, (30, 148), (178, 148), w=1.8); tx(d, 18, 18, "P", 14); tx(d, 178, 161, "Q", 14); tx(d, 20, 158, "0", 12); ln(d, (100, 28), (100, 148)); tx(d, 112, 28, "S", 14); ln(d, (45, 45), (160, 130)); tx(d, 170, 130, "D", 14); return im
def pick(f, b): im = Image.open(L.src(f)).convert("RGB"); return L.C.trim(im.crop([round(v * s) for v, s in zip(b, (im.width, im.height) * 2)]))
def join(a, t, b):
    h = max(a.height, b.height); f = ImageFont.truetype(TF, 34); w = 70 if t else 0; im = Image.new("RGB", (a.width + b.width + w, h), "white"); im.paste(a, (0, (h - a.height) // 2)); im.paste(b, (a.width + w, (h - b.height) // 2)); ImageDraw.Draw(im).text((a.width + w / 2, h / 2), t, fill="#111", font=f, anchor="mm"); return im
X, N, B9, J, M, W = "doc_113_台中_曉明_自然_理化_g9s1e1/2_16_opt", "doc_111_新北_新店_自然_物理_選修物理I_g11s1e3/s1_6_opt", "doc_112_台北_北一女中_自然_化學_選修化學II_g11s2e2/s2_24_optD.png", "doc_112_台北_景美女中_自然_化學_選修化學V_g12s2e1/s1_16_optD.png", "doc_111_新北_新北高中_社會_公民與社會_g11s1e2/s1_12_optD.png", "doc_113_高雄_五甲_自然_g7s1e3/1_14_optB.png"
def xt(k):
    im, d = axes("t", "x" if k in "AC" else "v", k in "AD")
    if k == "A": ln(d, (35, 145), (105, 90), (175, 145), w=2.6)
    elif k == "D": ln(d, (35, 45), (185, 135), w=2.6)
    else: ln(d, (35, 145), (105, 70), (175, 145), w=2.6)
    return im
def down(): im, d = cv(70, 110); ar(d, (35, 10), (35, 92), w=3, k=14); return im
G = {**{f"{X}{k}.png": (lambda k=k: xt(k)) for k in "ABCD"}, M: supply, W: down, B9: lambda: join(pick(B9, (.81, 0, 1, .42)), "＞", pick(B9, (0, .55, .19, 1))), J: lambda: join(pick(J, (.68, 0, 1, .36)), "與", pick(J, (0, .42, .205, 1))), N + "A.png": lambda: ellipse(42, 42), N + "B.png": lambda: ellipse(-58, 28), N + "C.png": lambda: ellipse(-28, 58)}
DONE = list(G)
def render(files):
    for f, g in G.items(): b = io.BytesIO(); im = g(); L.C.trim(im).save(b, "PNG", optimize=True); p = L.OUT / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(tag(b.getvalue(), 220 if f in (B9, J) else 290))
