"""理化附圖共用元件（SVG 字串，y 向下，單位 px）。線條風格同 figdraw。"""
import math
from figdraw import raw, tx, plot, chart, pie, save_svg, render, OUT, CSS
G1, G2, G3 = "#f1f1f1", "#dcdcdc", "#b5b5b5"
R = lambda v: v if isinstance(v, str) else f"{v:.1f}"


def path(d, fill="none", cls="", arrow=False, w=None): return f'<path class="l {cls}" style="fill:{fill}{f";stroke-width:{w}" if w else ""}" d="{d}"{" marker-end=" + chr(34) + "url(#a)" + chr(34) if arrow else ""}/>'
def line(*p, cls="", arrow=False, w=None): return path("M" + "L".join(f"{R(x)},{R(y)}" for x, y in p), cls=cls, arrow=arrow, w=w)
def area(*p, fill=G2, stroke=True): return path("M" + "L".join(f"{R(x)},{R(y)}" for x, y in p) + "Z", fill) if stroke else f'<path fill="{fill}" d="M{"L".join(f"{R(x)},{R(y)}" for x, y in p)}Z"/>'
def rect(x, y, w, h, fill="none", rx=0, cls=""): return f'<rect class="l {cls}" style="fill:{fill}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/>'
def circ(x, y, r, fill="none", cls=""): return f'<circle class="l {cls}" style="fill:{fill}" cx="{R(x)}" cy="{R(y)}" r="{r}"/>'
def ell(x, y, a, b, fill="none", cls=""): return f'<ellipse class="l {cls}" style="fill:{fill}" cx="{x}" cy="{y}" rx="{a}" ry="{b}"/>'
def dot(x, y, r=3): return f'<circle cx="{R(x)}" cy="{R(y)}" r="{r}" fill="#111"/>'
def arr(x1, y1, x2, y2, cls="", w=None): return line((x1, y1), (x2, y2), cls=cls, arrow=True, w=w)
def lead(x1, y1, x2, y2, t, dx=None, size=16):  # 引線＋文字
    a = "start" if x2 >= x1 else "end"; return line((x1, y1), (x2, y2), cls="th") + tx(x2 + (4 if a == "start" else -4), y2, t, "t", size, a)
def vt(x, y, s, size=16, lh=18): return "".join(tx(x, y + i * lh, c, "t", size) for i, c in enumerate(s))   # 直排字
def move(s, dx, dy, k=1, rot=0, c=(0, 0)): return f'<g transform="translate({dx},{dy}) scale({k}) rotate({rot},{c[0]},{c[1]})">{s}</g>'
def spring(x, y1, y2, n=7, w=7): L = (y2 - y1 - 10) / n; return line((x, y1), (x, y1 + 5), *[(x + (w if i % 2 else -w), y1 + 5 + L * (i + .5)) for i in range(n)], (x, y2 - 5), (x, y2))
def ground(x1, x2, y, up=False): return line((x1, y), (x2, y)) + "".join(line((x, y), (x - 6, y + (-7 if up else 7)), cls="th") for x in range(int(x1) + 6, int(x2) + 1, 9))


def beaker(x, y, w, h, lv=.55, fill=G2):
    """左上角 (x,y)，lv 液面比例"""
    b = y + h; s = ""
    if lv: s += f'<path fill="{fill}" d="M{x},{b - h * lv}V{b - 6}q0,6 6,6H{x + w - 6}q6,0 6,-6V{b - h * lv}Z"/>' + line((x, b - h * lv), (x + w, b - h * lv), cls="th")
    return s + path(f"M{x - 5},{y - 4}q5,0 5,6V{b - 6}q0,6 6,6H{x + w - 6}q6,0 6,-6V{y + 2}q0,-6 4,-6")
def tube(x, y, w, h, lv=.4, fill=G2):
    b = y + h; r = w / 2; s = ""
    if lv: s += f'<path fill="{fill}" d="M{x},{b - h * lv}V{b - r}a{r},{r} 0 0 0 {w},0V{b - h * lv}Z"/>' + line((x, b - h * lv), (x + w, b - h * lv), cls="th")
    return s + path(f"M{x - 3},{y}H{x}V{b - r}a{r},{r} 0 0 0 {w},0V{y}h3")
def bottle(x, y, w, h, lv=.4, fill=G2, lid=False):
    b = y + h; n = w * .16; s = ""
    if lv: s += f'<path fill="{fill}" d="M{x},{b - h * lv}V{b - 5}q0,5 5,5H{x + w - 5}q5,0 5,-5V{b - h * lv}Z"/>' + line((x, b - h * lv), (x + w, b - h * lv), cls="th")
    return s + path(f"M{x + n - 4},{y}H{x + w - n + 4}M{x + n},{y}V{y + 9}Q{x},{y + 13} {x},{y + 24}V{b - 5}q0,5 5,5H{x + w - 5}q5,0 5,-5V{y + 24}Q{x + w},{y + 13} {x + w - n},{y + 9}V{y}") + (rect(x - 2, y - 5, w + 4, 5, "#fff") if lid else "")
def erlen(x, y, w, h, lv=.25, fill=G2, stop=False):
    """錐形瓶：x 為中心"""
    b = y + h; n = w * .16; ny = y + h * .3; s = ""; W = lambda yy: n + (w / 2 - n) * max(0, (yy - ny) / (b - ny))
    if lv: yy = b - h * lv; s += f'<path fill="{fill}" d="M{x - W(yy):.1f},{yy}L{x - w / 2 + 2},{b - 5}q-1,5 5,5H{x + w / 2 - 7}q6,0 5,-5L{x + W(yy):.1f},{yy}Z"/>' + line((x - W(yy), yy), (x + W(yy), yy), cls="th")
    s += path(f"M{x - n - 3},{y}H{x - n}V{ny}L{x - w / 2 + 2},{b - 5}q-1,5 5,5H{x + w / 2 - 7}q6,0 5,-5L{x + n},{ny}V{y}h3")
    return s + (area((x - n - 2, y - 6), (x + n + 2, y - 6), (x + n - 1, y + 8), (x - n + 1, y + 8), fill=G3) if stop else "")
def pipe(*p, w=5):  # 玻璃導管（雙線）
    d = "M" + "L".join(f"{R(x)},{R(y)}" for x, y in p); return f'<path d="{d}" fill="none" stroke="#111" stroke-width="{w + 2.4}" stroke-linejoin="round"/><path d="{d}" fill="none" stroke="#fff" stroke-width="{w}" stroke-linejoin="round"/>'
def thistle(x, y, y2): return pipe((x, y + 26), (x, y2), w=4) + path(f"M{x - 11},{y}Q{x - 13},{y + 20} {x - 3},{y + 27}H{x + 3}Q{x + 13},{y + 20} {x + 11},{y}Z", "#fff")
def burner(x, y, flame=True, k=1):  # 酒精燈，(x,y) 為底部中心
    s = path("M-22,0q-5,-26 14,-30h16q19,4 14,30Z", "#fff") + '<path fill="#dcdcdc" d="M-23,-12H23q1,6 -1,12H-22q-2,-6 -1,-12Z"/>' + path("M-22,0q-5,-26 14,-30h16q19,4 14,30Z") + rect(-6, -38, 12, 8, G3) + (path("M0,-70q-15,18 -7,30q7,4 14,0q8,-12 -7,-30Z", "#fff") if flame else ""); return move(s, x, y, k)
def rocks(x1, x2, y, n=8, r=5): return "".join(ell(R(x1 + (x2 - x1) * (i + .5) / n), y - (i % 2) * 5, r, r * .75, "#fff") for i in range(n))


# ---- 電路 ----
def wire(*p): return line(*p)
def cell(x, y, n=1, vert=False, flip=False, gap=8):  # 電池，中心 (x,y)；預設水平導線，長線（正極）在左；flip 反向
    s, t = "", 0; k = 2 * n; L = gap * (k - 1); s = f'<rect x="{-L / 2}" y="-3" width="{L}" height="6" fill="#fff"/>'
    for i in range(k): s += line((-L / 2 + i * gap, -12 if i % 2 == 0 else -6), (-L / 2 + i * gap, 12 if i % 2 == 0 else 6), w=1.6 if i % 2 == 0 else 3)
    return move(s, x, y, 1, (90 if vert else 0) + (180 if flip else 0))
def bulb(x, y, t="", r=12): return circ(x, y, r, "#fff") + path(f"M{x - r},{y}h{r * .45}q{r * .1},{-r * .9} {r * .37},0q{r * .18},{-r * .9} {r * .37},0q{r * .18},{-r * .9} {r * .37},0H{x + r}", cls="th") + (tx(x, y - r - 11, t) if t else "")
def meter(x, y, t, r=13): return circ(x, y, r, "#fff") + tx(x, y, t, "n", 17)
def resist(x, y, t="", vert=False, w=40): n = 6; s = f'<rect x="{-w / 2}" y="-4" width="{w}" height="8" fill="#fff"/>' + line((-w / 2, 0), *[(-w / 2 + w * (i + .5) / n, -6 if i % 2 == 0 else 6) for i in range(n)], (w / 2, 0)); return move(s, x, y, 1, 90 if vert else 0) + (tx(*((x + 20, y) if vert else (x, y - 17)), t, "n", 17) if t else "")
def switch(x, y, t="", w=30): return f'<rect x="{x - w / 2}" y="{y - 4}" width="{w}" height="8" fill="#fff"/>' + dot(x - w / 2, y) + dot(x + w / 2, y) + line((x - w / 2, y), (x + w / 2 - 3, y - 13)) + (tx(x, y - 23, t, "v") if t else "")
def sub(a, b, size=17): return f'<tspan class="n">{a}</tspan><tspan font-size="12" dy="4">{b}</tspan>'


def graph(file, xl, yl, curves, W=200, H=150, xt=(), yt=(), marks=(), grid=(), neg=0, L=46, X=None, Y=None, origin="0", extra=""):
    """函數圖。X=(x0,x1)、Y=(y0,y1) 數值範圍；curves [(點列, 樣式)]；xt/yt 刻度 [(值, 文字)]；marks [(x,y,文字,dx,dy)]；grid (dx,dy)"""
    X, Y = X or (0, 1), Y or (0, 1); T = 30; px = lambda v: L + (v - X[0]) / (X[1] - X[0]) * W; py = lambda v: T + H - (v - Y[0]) / (Y[1] - Y[0]) * H; o = []
    if grid:
        n = 0
        while X[0] + n * grid[0] <= X[1] + 1e-9: o.append(line((px(X[0] + n * grid[0]), py(Y[0])), (px(X[0] + n * grid[0]), py(Y[1])), cls="g")); n += 1
        n = 0
        while Y[0] + n * grid[1] <= Y[1] + 1e-9: o.append(line((px(X[0]), py(Y[0] + n * grid[1])), (px(X[1]), py(Y[0] + n * grid[1])), cls="g")); n += 1
    ax, ay = max(0, X[0]) if X[0] <= 0 <= X[1] else X[0], 0 if Y[0] <= 0 <= Y[1] else Y[0]
    o += [arr(px(X[0]), py(ay), L + W + 18, py(ay)), arr(px(ax), py(Y[0]), px(ax), T - 18)]
    for v, t in xt: o.append(line((px(v), py(ay) - 3), (px(v), py(ay) + 3)) + tx(R(px(v)), R(py(ay) + 15), t, "n", 15))
    for v, t in yt: o.append(line((px(ax) - 3, py(v)), (px(ax) + 3, py(v))) + tx(R(px(ax) - 7), R(py(v)), t, "n", 15, "end"))
    for p, c in curves: o.append('<path class="l %s" d="M%s"/>' % (c, "L".join(f"{R(px(a))},{R(py(b))}" for a, b in p)))
    for a, b, t, dx, dy in marks: o.append(tx(R(px(a) + dx), R(py(b) + dy), t, "t" if any(ord(c) > 0x2E80 for c in t) else "n", 16))
    if origin: o.append(tx(px(ax) - 9, py(ay) + (12 if ay == Y[0] else 13), origin, "n", 15))
    o += [tx(L + W + 24, py(ay) + (0 if len(xl) < 8 and "(" not in xl else 0), xl, "t", 15, "start"), tx(max(6, px(ax) - 40), T - 28, yl, "t", 15, "start")]
    raw(file, L + W + 150, T + H + 40, move("".join(o) + (extra(px, py) if callable(extra) else extra), 0, 20))


def pourtube(x, y, w=22, h=85, fill=G2, ang=-108):  # 傾倒中的試管，(x,y) 為管口中心
    return move(tube(-w / 2, 0, w, h, .88, fill), x, y, 1, ang)


MAN = "M-7,-46C-9,-40 -12,-34 -16,-26C-24,-18 -36,-14 -44,-6C-50,-6 -56,2 -52,8C-46,10 -42,2 -38,2C-30,0 -24,-2 -18,-6C-16,6 -20,24 -22,42C-28,48 -26,54 -18,54H-8C-4,40 -2,28 0,22C2,28 6,42 10,54H20C28,54 28,48 22,42C20,24 18,8 16,-10C26,-14 36,-22 44,-30C50,-28 56,-34 52,-42C46,-46 40,-40 38,-36C30,-30 20,-28 12,-32C8,-36 7,-40 7,-46Z"
def man(x, y, k=1, sx=1, sy=1): return f'<g transform="translate({x},{y}) scale({k * sx},{k * sy})">' + path(MAN, G2) + circ(0, -62, 18, G2) + "</g>"
def flame(x, y, k=1): return move(path("M0,-24q-13,14 -6,22q6,4 12,0q7,-9 -6,-22Z", "#fff"), x, y, k)
def pulley(x, y, r, inner=None): return circ(x, y, r, G1) + (circ(x, y, inner, G2) if inner else "") + dot(x, y, 2.5)
def weight(x, y, w, h, t="", f=G2): return rect(x - w / 2, y, w, h, f) + (tx(x, y + h / 2, t, "t", 15) if t else "")
def scale(x, y, tilt=0, l="", r="", k=1):  # 上皿天平；tilt>0 指針偏左（左盤低），(x,y) 底座中心
    s = area((-105, 0), (105, 0), (92, -26), (-92, -26), fill=G2) + rect(-6, -80, 12, 54, "#fff") + move(line((-80, 0), (80, 0), w=5) + line((-80, 0), (-80, -14), w=3) + line((80, 0), (80, -14), w=3) + path("M-118,-24q38,20 76,0Z", G1) + path("M42,-24q38,20 76,0Z", G1) + line((0, 0), (0, 40), w=2), 0, -74, 1, -tilt) + path("M-20,-32a26,26 0 0 1 40,0", cls="th") + "".join(line((i * 6, -40 + abs(i) * 1.4), (i * 6, -35 + abs(i) * 1.6), cls="th") for i in range(-3, 4))
    return move(s, x, y, k) + (tx(x - 80 * k, y + 14, l) if l else "") + (tx(x + 80 * k, y + 14, r) if r else "")
def buret(x, y, t="", f=G2, h=140): return rect(x - 6, y, 12, h, "#fff") + f'<rect x="{x - 5}" y="{y + 25}" width="10" height="{h - 26}" fill="{f}"/>' + rect(x - 6, y, 12, h) + "".join(line((x - 6, y + 14 + i * 12), (x - 1, y + 14 + i * 12), cls="th") for i in range(int((h - 20) / 12))) + line((x, y + h), (x, y + h + 26), w=3) + rect(x - 9, y + h + 5, 18, 5, "#555") + (tx(x, y - 11, t) if t else "")
def table(x, y, cols, rows, rh=26, size=15, head=True):  # cols 欄寬；rows 字串列
    s, W = "", sum(cols)
    for i, r in enumerate(rows):
        a = x
        for w, c in zip(cols, r): s += rect(a, y + i * rh, w, rh, G1 if head and i == 0 else "#fff") + tx(a + w / 2, y + i * rh + rh / 2, c, "t" if any(ord(z) > 0x2E80 for z in str(c)) else "n", size); a += w
    return s
def elem(x, y, n, s, w=40, f="#fff", num=True): return rect(x, y, w, w, f) + (tx(x + w * .2, y + w * .24, n, "n", w * .28) if num else "") + tx(x + w / 2, y + w * (.6 if num else .52), s, "n", w * .46)
def coil(x1, x2, y, n, r=8): return path(f"M{x1},{y}" + "".join(f"c{(x2 - x1) / n * .9:.1f},{-r * 2} {-(x2 - x1) / n * .1:.1f},{r * 2 + r} {(x2 - x1) / n:.1f},0" for _ in range(n)))
