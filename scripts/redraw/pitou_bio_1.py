"""埤頭 生物：線條類全部重畫；寫實解剖圖、動物圖以原圖轉正、裁除殘字、清底色（pic）。"""
import base64, io
from PIL import Image, ImageFilter
from pitou_earth_2 import *
DONE = []
FIGS = Path(__file__).resolve().parents[2] / "out/figs"
def S(file, w, h, *b): raw(file, w, h, PAT + "".join(b)); DONE.append(file)
def Gr(file, *a, **k): graph(file, *a, **k); DONE.append(file)
def pic(src, rot="", box=(0, 0, 1, 1), W=420, x=0, y=0, lo=40, hi=205, blank=()):
    """原圖 → 轉正、裁切（比例）、色階拉開、平滑放大；回傳 (svg, 高)"""
    f = FIGS / src; b = FIGS.parent / "figs_orig" / src; g = Image.open(b if b.exists() else f).convert("L")
    if rot: g = g.rotate({"l": 90, "r": -90, "u": 180}[rot], expand=True)
    w, h = g.size
    for a in blank: g.paste(255, tuple(int(v * m) for v, m in zip(a, (w, h, w, h))))
    g = g.crop(tuple(int(v * m) for v, m in zip(box, (w, h, w, h)))); k = max(1, W * 3 / g.width); g = g.resize((round(g.width * k), round(g.height * k)), Image.LANCZOS)
    if k > 1.8: g = g.filter(ImageFilter.GaussianBlur(k * .35))
    g = g.point(lambda v: max(0, min(255, round((v - lo) / (hi - lo) * 255)))); o = io.BytesIO(); g.save(o, "PNG"); H = W * g.height / g.width
    return f'<image x="{x}" y="{y}" width="{W}" height="{H:.1f}" href="data:image/png;base64,{base64.b64encode(o.getvalue()).decode()}"/>', H
def Crop(name, *a, **k): s, H = pic(D + name, *a, **k); S(D + name, k.get("W", 420), round(H), s)
def web(nodes, edges, size=17, box=False, curved={}):
    o = []; hw = {n: (len(t) * size / 2 + 6, size / 2 + 6) for n, (t, x, y) in nodes.items()}
    def edge(a, b):
        (_, x1, y1), (_, x2, y2) = nodes[a], nodes[b]; dx, dy = x2 - x1, y2 - y1
        t = lambda n: min(hw[n][0] / abs(dx) if dx else 9, hw[n][1] / abs(dy) if dy else 9); u, v = t(a), 1 - t(b); return arr(x1 + dx * u, y1 + dy * u, x1 + dx * v, y1 + dy * v)
    o += [edge(*e) for e in edges]
    for n, (t, x, y) in nodes.items(): o.append((rect(x - hw[n][0], y - hw[n][1], 2 * hw[n][0], 2 * hw[n][1], "#eee", 5) if box else "") + tx(x, y, t, "t", size))
    return "".join(o)
# ---- 111 g7s1e2 ----
D = Y1 + "g7s1e2/"
LEAF = "M70,10C20,60 5,110 20,150Q35,185 70,190Q105,185 120,150C135,110 120,60 70,10Z"; IN = "M70,62C48,95 38,125 46,152Q54,182 70,188Q86,182 94,152C102,125 92,95 70,62Z"
stem = path("M66,190L68,240H73L74,190", "#fff")
def leaf(k, base, over, t1, y1, x1, t2, y2, x2): S(D + f"1_18_opt{k}.png", 230, 250, path(LEAF, "#fff"), path(LEAF, base), over, path(LEAF), stem, line((x1, y1), (150, y1), cls="th"), tx(155, y1, t1, "t", 17, "start"), line((x2, y2), (150, y2), cls="th"), tx(155, y2, t2, "t", 17, "start"))
BL, YE = "url(#h)", "#ddd"; mid = lambda f: clip(path("M-10,95H160V140H-10Z", f), LEAF)
leaf("A", BL, path(IN, "#fff") + path(IN, YE), "藍黑色", 55, 82, "黃褐色", 130, 75)
leaf("B", BL, clip(rect(-10, 95, 170, 45, YE), LEAF) + f'<path d="{IN}" fill="{YE}"/>' + clip(path(IN), "M-10,0H160V95H-10ZM-10,140H160V260H-10Z"), "藍黑色", 55, 82, "黃褐色", 118, 105)
leaf("C", YE, clip(rect(-10, 95, 170, 45, "#fff") + rect(-10, 95, 170, 45, BL), LEAF) + f'<path d="{IN}" fill="#fff"/><path d="{IN}" fill="{BL}"/>' + clip(path(IN), "M-10,0H160V95H-10ZM-10,140H160V260H-10Z"), "黃褐色", 55, 82, "藍黑色", 118, 105)
leaf("D", BL, clip(rect(-10, 95, 170, 45, "#fff") + rect(-10, 95, 170, 45, YE), LEAF), "藍黑色", 55, 82, "黃褐色", 118, 85)
S(D + "s1_18_f1.png", 330, 230, f'<g transform="translate(20,170) rotate(-90)">' + path(LEAF, "#e3e3e3") + path(IN, "#fff") + stem + rect(-8, 95, 156, 45, "#fff") + rect(-8, 95, 156, 45, BL) + "</g>", line((137, 24), (137, 0), cls="th"), tx(137, -12, "黑色貼紙"), line((75, 112), (55, 200), cls="th"), tx(55, 214, "綠色"), line((183, 105), (205, 200), cls="th"), tx(205, 214, "白色"))
def vb(cx, cy, a, k=1, inner=True):  # 維管束：韌皮部白（外）、木質部灰（內）；a 為朝外角度
    return f'<g transform="translate({R(cx)},{R(cy)}) rotate({90 - a}) scale({k})">' + ell(0, 0, 9, 16, "#fff") + '<path d="M-9,0A9,16 0 0 0 9,0Z" fill="#777"/>' + ell(0, 0, 9, 16) + "</g>"
def stemx(k, mono, cap):
    b = [vb(*pol(115, 145, 82 if mono else 76, a), a, .9) for a in range(0, 360, 45 if not mono else 30)]
    if mono: b += [vb(*pol(115, 145, r, a), a, .85) for r, a in ((42, 90), (42, 162), (42, 234), (42, 306), (42, 18))]
    S(D + f"1_20_opt{k}.png", 230, 260, circ(115, 145, 105, "#eee"), *b)
for k, m, c in (("A", 0, "葉脈為網狀脈"), ("B", 0, "葉脈為平行脈"), ("C", 1, "葉脈為網狀脈"), ("D", 1, "葉脈為平行脈")): stemx(k, m, c)
E_ = "M42,0H0V70H42V52H28V38H42V28A9,9 0 0 1 42,10Z"; P1 = "M42,0H62V34H42V28A9,9 0 0 0 42,10Z"; P2 = "M42,34H62V70H42V52H28V38H42Z"; PJ = "M42,0H62V70H42V52H28V38H42V28A9,9 0 0 0 42,10Z"
ez = lambda x, y, *p: "".join(move(path(d, f), x + dx, y + dy) for d, f, dx, dy in p); W0 = "#fff"
def rx(y, t, a, b_, c): return tx(12, y + 35, t, "t", 18) + a(40, y) + arr(150, y + 35, 178, y + 35, w=2.2) + b_(190, y) + arr(268, y + 35, 296, y + 35, w=2.2) + c(308, y)
fr = lambda x, y: ez(x, y, (E_, G2, 0, 0), (P1, W0, 16, -8), (P2, W0, 22, 8)); one = lambda x, y: ez(x, y, (E_, G2, 0, 0), (PJ, W0, 24, 0)); cx1 = lambda x, y: ez(x, y, (E_, G2, 0, 0), (P1, W0, 0, 0), (P2, W0, 0, 0)); cx2 = lambda x, y: ez(x, y, (E_, G2, 0, 0), (PJ, W0, 0, 0))
halfs = lambda x, y: clip(cx2(x, y), x - 3, y - 3, 70, 36) + line((x, y + 33), (x + 62, y + 33)) + move(clip(cx2(x, y), x - 3, y + 33, 70, 42) + line((x, y + 33), (x + 62, y + 33)), 14, 14)
S(D + "g1_10_12_f1.png", 440, 410, rx(5, "甲", fr, cx1, one), rx(110, "乙", fr, cx1, cx2), rx(215, "丙", one, cx2, halfs), rx(325, "丁", one, cx2, fr))
Crop("g1_46_48_f1.png", "", (0, .115, 1, 1), W=520)
gx, gy = lambda v: 60 + v * 62, lambda v: 190 - v * 1.5
dg = lambda p, cls="", w=1.6: path(smooth([(gx(a), gy(b)) for a, b in p]), cls=cls, w=w)
S(D + "s1_31_f1.png", 400, 235, line((60, 25), (60, 190), (385, 190)), *[line((gx(i), 190), (gx(i), 184)) for i in range(1, 5)], *[tx(gx(i + .5), 208, n, "t", 16) for i, n in enumerate(("口腔", "食道", "胃", "小腸", "大腸"))], tx(52, 40, 100, "n", 16, "end"), tx(52, 190, 0, "n", 16, "end"), tx(60, 8, "未消化分子(%)", "t", 16), dg([(0, 100), (.7, 86), (2, 84), (2.6, 72), (3.2, 45), (3.8, 0)], "", 2.6), dg([(0, 100), (2, 99), (3, 97), (3.45, 75), (3.75, 35), (3.95, 0)], "d"), dg([(0, 100), (1.9, 97), (2.5, 84), (3.1, 58), (3.85, 0)], "d", 2.6), dg([(0, 100), (.3, 77), (.8, 68), (2, 66), (2.9, 65), (3.25, 50), (3.6, 0)]), halo(gx(2.95), gy(36), "A", "v", 19), halo(gx(3.72), gy(82), "B", "v", 19), halo(gx(2.38), gy(100), "C", "v", 19) if 0 else halo(gx(2.62), gy(92) - 2, "C", "v", 19), halo(gx(1.5), gy(55), "D", "v", 19))
S(D + "s1_30_f1.png", 300, 250, *[line((50, 210 - v * 145), (280, 210 - v * 145), cls="g") + tx(42, 210 - v * 145, f"{v:g}", "n", 16, "end") for v in (0, .2, .4, .6, .8, 1, 1.2)], *[rect(R(75 + i * 53), R(210 - v * 145), 26, R(v * 145), G3) + tx(88 + i * 53, 228, k, "n", 18) for i, (k, v) in enumerate((("A", 1.2), ("B", .58), ("C", .37), ("D", .58)))], line((50, 20), (50, 210), (285, 210)), tx(50, 4, "吸光值", "t", 16))
# ---- 111 g7s2e2 ----
D = Y1 + "g7s2e2/"
fos = {"始祖鳥": "#e9e9e9", "劍龍": "#e9e9e9", "暴龍": "#c4c4c4", "三角龍": "#c4c4c4"}
for k, a, b in (("A", "始祖鳥", "暴龍"), ("B", "劍龍", "三角龍"), ("C", "劍龍", "暴龍"), ("D", "暴龍", "始祖鳥")): S(D + f"1_38_opt{k}.png", 270, 140, rect(5, 5, 255, 42, "url(#sand)"), rect(5, 47, 255, 42, fos[a]), rect(5, 89, 255, 42, fos[b]), halo(132, 26, "甲類生物化石", "t", 18), tx(132, 68, a + "化石", "t", 18), tx(132, 110, b + "化石", "t", 18))
bread = "M12,20C5,0 40,-4 52,4C70,-4 92,4 86,24C82,34 84,44 84,60V104Q84,114 74,114H22Q12,114 12,104V60C12,44 18,34 12,20Z"
def br(x, n, t, l):
    import random; g = random.Random(3); return move(path(bread, "#fafafa") + clip("".join(f'<circle cx="{g.uniform(12, 86):.1f}" cy="{g.uniform(2, 112):.1f}" r="1.7" fill="#333"/>' for _ in range(n)), bread), x, 34) + tx(x + 48, 14, t, "t", 17) + halo(x + 48, 100, l, "t", 18)
S(D + "g1_14_17_f1.png", 460, 160, br(0, 260, "A. 溼、暖", "大量"), br(115, 90, "B. 溼、冷", "中量"), br(230, 0, "C. 乾、冷", "沒有"), br(345, 22, "D. 乾、暖", "微量"))
Crop("g1_18_20_f1.png", "r", (0, .33, 1, 1), W=520)
S(D + "g1_21_31_f1.png", 380, 230, line((10, 60), (50, 60)), line((110, 20), (50, 20), (50, 100), (110, 100)), line((170, 60), (110, 60), (110, 140), (170, 140)), line((230, 100), (170, 100), (170, 180), (230, 180)), line((290, 145), (230, 145), (230, 215), (290, 215)), *[tx(x + 5, y, t, "t", 17, "start") for x, y, t in ((110, 20, "魚類"), (170, 60, "兩生類"), (230, 100, "爬蟲類"), (290, 145, "鳥類"), (290, 215, "哺乳類"))], *[tx(x, y, t, "v") for x, y, t in ((28, 46, "A"), (78, 114, "B"), (138, 154, "C"), (198, 194, "D"))])
def dino(): return rect(45, 10, 90, 235, "#f6f6f6", cls="g") + rect(135, 10, 130, 235, "#e6e6e6", cls="g") + rect(265, 10, 170, 235, "#d6d6d6", cls="g") + vt(18, 68, "恐龍的共同祖先", 16, 20) + line((36, 128), (66, 128)) + line((150, 74), (66, 74), (66, 190), (92, 190)) + line((195, 48), (150, 48), (150, 108), (405, 108)) + line((195, 90), (195, 26)) + arr(195, 26, 470, 26) + line((195, 90), (210, 90)) + line((92, 220), (92, 162), (405, 162)) + line((92, 220), (210, 220)) + "".join(line((a, y), (b, y)) + circ(a, y, 6, "#fff") + circ(b, y, 6, "#111") + halo(b + 12, y, t, "t", 17, "start") for a, b, y, t in ((212, 240, 90, "始祖鳥"), (400, 424, 108, "暴龍"), (400, 424, 162, "三角龍"), (208, 240, 220, "劍龍"))) + tx(500, 17, "甲類") + tx(500, 37, "生物") + arr(522, 26, 552, 26) + tx(576, 17, "現存") + tx(576, 37, "鳥類") + tx(90, 262, "三疊紀", "t", 16) + tx(200, 262, "侏羅紀", "t", 16) + tx(350, 262, "白堊紀", "t", 16) + line((45, 274), (45, 282), (435, 282), (435, 274)) + tx(240, 298, "中生代", "t", 16)
S(D + "g1_37_39_f1.png", 600, 310, dino()); S(D + "s1_38_f1.png", 600, 310, dino())
L_ = lambda x, y, t: tx(x, y, t, "t", 17, "start"); fk = lambda x0, y0, x1, ys: line((x0, y0), (x1, y0)) + line((x1, ys[0]), (x1, ys[1])) + "".join(line((x1, y), (x1 + 14, y)) for y in ys)
S(D + "g1_40_50_f1.png", 560, 260, L_(0, 40, "沒有維管束"), fk(92, 40, 106, (18, 62)), L_(124, 18, "沒有葉綠素"), L_(124, 62, "含有葉綠素"), L_(0, 148, "有維管束"), fk(75, 148, 106, (106, 190)), L_(124, 106, "用孢子繁殖"), L_(124, 190, "用種子繁殖"), fk(216, 190, 230, (150, 220)), L_(248, 150, "具毬果"), L_(248, 220, "會開花"), fk(304, 220, 318, (194, 246)), L_(336, 194, "平行葉脈"), L_(336, 246, "網狀葉脈"), *[line((x, y), (500, y), cls="th") + tx(516, y, t, "t", 18) for x, y, t in ((216, 18, "甲"), (216, 62, "乙"), (216, 106, "丙"), (304, 150, "丁"), (410, 194, "戊"), (410, 246, "己"))])
S(D + "s1_12_f1.png", 330, 170, line((10, 60), (60, 60)), line((230, 25), (60, 25), (60, 95), (150, 95)) if 0 else line((230, 20), (60, 20), (60, 105), (140, 105)), line((230, 70), (140, 70), (140, 140), (230, 140)), L_(238, 20, "草履蟲"), L_(238, 70, "海帶"), L_(238, 140, "新月藻"), tx(35, 44, "a", "v", 21), tx(100, 90, "b", "v", 21))
Crop("s1_3_f1.png", "l", (0, .06, .845, .98), W=440); Crop("s1_5_f1.png", "l", (.07, .19, .57, 1), W=260); Crop("s1_6_f1.png", "l", (.04, .1, 1, .97), W=380); Crop("s1_7_f1.png", "l", (0, .3, 1, .88), W=380)
# ---- 111 g7s2e3 ----
D = Y1 + "g7s2e3/"
def pyr(ts, fs=18, w=130, h=210): return area((w, 5), (2 * w - 5, h), (5, h), fill="#fff") + "".join(line((w - (w - 5) * f, 5 + (h - 5) * f), (w + (w - 5) * f, 5 + (h - 5) * f)) for f in (.36, .68)) + "".join(tx(w, 5 + (h - 5) * f, t, "t", fs) for f, t in zip((.23, .53, .85), ts))
S(D + "s1_13_f1.png", 260, 215, pyr("甲乙丙", 21))
N = {"c": ("玉米", 160, 230), "l": ("蝗蟲", 160, 155), "s": ("麻雀", 160, 85), "e": ("老鷹", 160, 15), "m": ("鼠", 45, 120), "q": ("松鼠", 285, 120)}
S(D + "s1_15_f1.png", 330, 250, web(N, [("c", "l"), ("l", "s"), ("s", "e")]), cur((135, 226), (70, 190), (46, 136), arrow=True), cur((46, 104), (72, 48), (135, 18), arrow=True), cur((185, 226), (250, 190), (282, 136), arrow=True), cur((282, 104), (250, 48), (185, 18), arrow=True), cur((178, 216), (212, 155), (182, 98), arrow=True))
# ---- 112 g7s1e1 ----
D = Y2 + "g7s1e1/"
heart = lambda x, y: move(path("M0,7C-12,-2 -7,-10 0,-4C7,-10 12,-2 0,7Z", "#111"), x, y, .95)
def lip(x1, x2): return "".join(circ(x, 112, 4, "#555") + circ(x, 172, 4, "#555") + line((x - 2, 116), (x - 3, 139), cls="th") + line((x + 2, 116), (x + 3, 139), cls="th") + line((x - 2, 168), (x - 3, 145), cls="th") + line((x + 2, 168), (x + 3, 145), cls="th") for x in range(x1, x2, 11))
carr = lambda x: rect(x - 24, 104, 48, 76, "#e9e9e9", 12); zig = lambda x, y: path(f"M{x},{y}l-10,-4l3,-7l-10,-4l3,-7l-9,-5", arrow=True)
S(D + "g2_11_13_f1.png", 560, 300, tx(255, 10, "細胞外", "t", 18), tx(255, 255, "細胞內", "t", 18), lip(8, 42), carr(68), lip(100, 210), rect(212, 104, 15, 76, "#e9e9e9", 7), rect(247, 104, 15, 76, "#e9e9e9", 7), lip(270, 318), carr(345), lip(376, 428), carr(455), lip(486, 520), line((527, 108), (534, 108), (534, 176), (527, 176)), tx(560, 142, "細胞膜", "t", 16),
  arr(68, 62, 68, 214), star(68, 52), *[star(x, y) for x, y in ((50, 230), (86, 232), (68, 244))], tx(38, 200, "甲"), zig(118, 214), tx(134, 222, "能量", "t", 15), arr(160, 205, 160, 78), arr(237, 205, 237, 78), *[dot(x, y, 5) for x, y in ((130, 62), (150, 50), (172, 64), (190, 48), (215, 56), (240, 48), (262, 62), (158, 222), (182, 230), (237, 222))], tx(180, 200, "乙"), tx(262, 200, "丙"), arr(345, 78, 345, 214), *[heart(x, y) for x, y in ((325, 52), (345, 64), (366, 50), (336, 232), (358, 234))], tx(372, 200, "丁"), arr(455, 210, 455, 72), circ(455, 220, 6, "#fff"), *[circ(x, y, 6, "#fff") for x, y in ((420, 60), (440, 46), (462, 56), (482, 46), (500, 62), (520, 50))], tx(425, 200, "戊"), zig(505, 214), tx(520, 222, "能量", "t", 15), rect(150, 275, 225, 28, "#fff", 4), star(168, 289, 7), dot(190, 289, 5), heart(212, 289), circ(234, 289, 5.5, "#fff"), tx(306, 289, "代表各種物質", "t", 15))
def guard(cx, cy): return path(f"M{cx - 30},{cy}C{cx - 28},{cy - 34} {cx + 28},{cy - 34} {cx + 30},{cy}C{cx + 28},{cy + 34} {cx - 28},{cy + 34} {cx - 30},{cy}Z", "#ddd") + path(f"M{cx - 18},{cy}Q{cx},{cy - 11} {cx + 18},{cy}Q{cx},{cy + 11} {cx - 18},{cy}Z", "#fff") + line((cx - 30, cy), (cx - 18, cy)) + line((cx + 18, cy), (cx + 30, cy)) + "".join(dot(cx + a, cy + b, 2) for a, b in ((-14, -15), (0, -19), (14, -15), (-14, 15), (0, 19), (14, 15)))
CC = "M5,90a80,80 0 1 0 160,0a80,80 0 1 0 -160,0Z"
g5 = clip(rect(0, 0, 175, 175, "#fafafa") + guard(80, 90) + "".join(cur(*p) for p in ([(50, 90), (28, 78), (0, 84)], [(110, 90), (134, 100), (170, 92)], [(62, 64), (54, 40), (66, 5)], [(100, 63), (112, 38), (104, 5)], [(60, 115), (50, 140), (58, 175)], [(102, 116), (114, 142), (106, 175)], [(28, 78), (22, 48), (30, 20)], [(134, 100), (142, 130), (134, 165)], [(134, 100), (146, 66), (138, 30)], [(28, 78), (24, 120), (34, 160)])) + "".join(dot(x, y, 3.5) for x, y in ((38, 50), (84, 32), (126, 62), (40, 118), (82, 142), (124, 130))), CC) + path(CC)
hx = lambda x, y, r=30: area(*[(x + r * math.cos(rd(60 * i)), y + r * math.sin(rd(60 * i))) for i in range(6)], fill="#fafafa")
g6 = clip("".join(hx(x, y) + circ(x, y, 6, "#777") for i in range(-1, 5) for j in range(-1, 5) for x, y in [(8 + i * 45, 14 + j * 52 + (26 if i % 2 else 0))]), CC) + path(CC)
g7 = clip(rect(0, 0, 175, 175, "#fff") + "".join(f'<g transform="translate({x},{y}) rotate({a})">' + path("M-28,4C-30,-14 -8,-22 6,-18C26,-20 32,0 24,14C10,26 -20,22 -28,4Z", "#e2e2e2") + circ(0, 0, 5, "#777") + "</g>" for x, y, a in ((52, 52, 10), (118, 46, 80), (128, 108, -30), (62, 122, 150), (98, 84, 40), (22, 88, 0), (104, 150, 20))), CC) + path(CC)
ld = lambda x1, y1, x2, y2, t: line((x1, y1), (x2, y2), cls="th") + tx(x2 + 14, y2, t, "t", 17)
S(D + "g2_14_18_f1.png", 620, 210, g5, ld(125, 70, 180, 40, "甲"), ld(94, 74, 180, 90, "乙") if 0 else "", ld(104, 76, 180, 80, "乙"), ld(140, 130, 180, 125, "丙") if 0 else "", tx(85, 192, "圖(五)", "t", 16), move(g6 + ld(98, 66 - 0, 180, 40, "丁") + ld(121, 14 + 78, 180, 80, "戊") + ld(133, 108, 180, 125, "己"), 215, 0), tx(300, 192, "圖(六)", "t", 16), move(g7 + ld(98, 84, 180, 60, "庚") + ld(140, 114, 180, 110, "辛"), 430, 0), tx(515, 192, "圖(七)", "t", 16))
chl = lambda x, y, a: f'<g transform="rotate({a} {x} {y})">' + ell(x, y, 14, 8, "#bbb") + line((x - 8, y), (x + 8, y), cls="th") + "</g>"
S(D + "g2_19_21_f1.png", 330, 280, rect(10, 10, 190, 250, "#fff", 22), rect(18, 18, 174, 234, "#f3f3f3", 17), path("M70,50C110,34 168,40 168,80V190C168,225 120,234 90,222C70,214 76,180 70,164C104,150 104,104 74,96C58,84 58,58 70,50Z", "#fff"), circ(60, 130, 32, "#ddd"), circ(60, 130, 9, "#999"), *[chl(*p) for p in ((50, 40, -30), (110, 30, 0), (160, 32, 20), (180, 90, 90), (180, 150, 90), (176, 215, 60), (110, 241, 0), (50, 236, 20), (32, 190, 80), (32, 78, 90))], *[ld(*a) for a in ((174, 34, 230, 30, "甲"), (150, 80, 230, 75, "乙"), (75, 130, 230, 120, "戊"))], line((200, 175), (230, 165), cls="th"), tx(237, 165, "丙（外層）", "t", 17, "start"), line((192, 215), (230, 210), cls="th"), tx(237, 210, "丁（內層）", "t", 17, "start"))
Crop("g2_33_35_f1.png", "r", (.055, .24, 1, 1), W=540, lo=95, hi=238)
ob = lambda x, h, t, l: area((x - 24, 160), (x - 24, 135), (x - 18, 135), (x - 18, 160 - h * .55), (x - 13, 160 - h * .55), (x - 13, 160 - h), (x + 13, 160 - h), (x + 13, 160 - h * .55), (x + 18, 160 - h * .55), (x + 18, 135), (x + 24, 135), (x + 24, 160), fill="#eee") + tx(x, 182, t, "t" if ord(t[0]) > 9999 else "n", 18)
S(D + "s2_16_f1.png", 280, 200, ob(50, 120, "甲", 0), ob(140, 92, "10×", 0), ob(230, 62, "乙", 0))
if __name__ == "__main__": render(DONE); print(len(DONE), len(set(DONE)))
