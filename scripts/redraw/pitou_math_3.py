"""埤頭 數學 第三批重畫（112 學年 七上～八下段三選項）。"""
import pitou_math_2 as M2; from pitou_math_2 import *
DONE = []
def S(f, file): f.save(file); DONE.append(file)
def R(fn, file, *a, **k): fn(file, *a, **k); DONE.append(file)
D = "doc_112_彰化_埤頭_數學_g7s1e3/"
R(balance, D + "s1_3_f1.png", ["□○", "○"], ["□□□", "△△"])
R(balance, D + "1_3_optA.png", ["○○", "△△"], ["○△", "□"], -1); R(balance, D + "1_3_optB.png", ["□□△"], ["○△"]); R(balance, D + "1_3_optC.png", ["△△", "○"], ["□□○", "□□"]); R(balance, D + "1_3_optD.png", ["○□"], ["△△"], 1)
for k, H in dict(A=[[3, 1, 1], [2, 1], [1, 1]], B=[[2, 1, 1], [3, 1, 1], [0, 0, 1]], C=[[1], [3, 2, 1], [2, 1]], D=[[1], [3], [2, 1, 1]]).items(): R(iso, D + f"1_5_opt{k}.png", H, s=.9)
def grid(x, y, G, s=30): return "".join(f'<rect class="l" style="fill:{"#bdbdbd" if v == "X" else "#fff"}" x="{x + j * s}" y="{y + i * s}" width="{s}" height="{s}"/>' for i, r in enumerate(G) for j, v in enumerate(r))
R(raw, D + "s1_5_f1.png", 440, 160, "".join(tx(65 + i * 140, 15, n) + grid(20 + i * 140, 35, G) for i, (n, G) in enumerate([("前視圖", ["X..", "X..", "XXX"]), ("右視圖", [".X.", "XX.", "XXX"]), ("上視圖", ["..X", "XXX", "XXX"])])))
def ell(cx, cy, c, u=11):  # 角落方向 tl/tr/bl/br 的 L 形
    a, b = (-1 if c[1] == "l" else 1), (-1 if c[0] == "t" else 1); q = [(-2, -2), (2, -2), (2, -.4), (-.4, -.4), (-.4, 2), (-2, 2)]
    return '<path class="l" style="fill:#d4d4d4" d="M' + "L".join(f"{cx - a * x * u:.1f},{cy - b * y * u:.1f}" for x, y in q) + 'Z"/>'
for k, c in dict(A="tl tl tl tl", B="tl tl bl bl", C="tl tr bl br", D="tl bl tr tl").items():
    R(raw, D + f"1_6_opt{k}.png", 200, 200, '<rect class="l" x="10" y="10" width="180" height="180"/><path class="l d" d="M100,10V190M10,100H190"/>' + "".join(ell(55 + 90 * (i % 2), 55 + 90 * (i // 2), z) for i, z in enumerate(c.split())))
ar = lambda x: f'<path class="l" marker-end="url(#a)" d="M{x},100H{x + 38}"/>'
R(raw, D + "s1_6_f1.png", 520, 200, '<rect class="l" x="10" y="10" width="180" height="180"/><path class="l d" d="M100,10V190"/>' + ar(205) + '<path class="l" d="M350,10H260V190H350"/><path class="l d" d="M350,10V190M260,100H350"/>' + ar(365) + '<path class="l" d="M510,55H420V145"/><path class="l d" d="M510,55V145H420"/>' + ell(465, 100, "tl"))
f = Fig(size=230).numline(-4, .8, {-3: "", -2: "", -1: "", 0: 0}); [f.text((x, 0), t, 0, -14, "v") for x, t in ((-3, "A"), (-2, "B"), (-1, "C"), (0, "O"))]; S(f, D + "s1_2_f1.png")
b = ""
for i, C in enumerate([[(2, 2), (2, 3), (3, 1), (3, 2), (3, 3), (4, 4)], [(1, 2), (1, 4), (2, 2), (2, 3), (2, 4), (3, 2)]]):
    x = 10 + i * 210; b += "".join(f'<path class="l g" d="M{x + j * 27},10v162M{x},{10 + j * 27}h162"/>' for j in range(7)) + "".join(f'<rect class="l b" x="{x + c * 27}" y="{10 + r * 27}" width="27" height="27"/>' for r, c in C) + tx(x + 81, 192, f"({i + 1})", "n")
R(raw, D + "s3_1_f1.png", 400, 210, b)
pos = dict(丙=(40, 40), 乙=(140, 40), 甲=(240, 40), 戊=(90, 125), 丁=(190, 125), 己=(140, 210)); b = "".join(f'<path class="l" d="M{pos[p][0]},{pos[p][1]}L{pos[q][0]},{pos[q][1]}"/>' for p, q in ("丙戊", "乙戊", "乙丁", "甲丁", "戊己", "丁己", "丙乙", "乙甲", "戊丁"))
R(raw, D + "s3_4_f1.png", 280, 250, b + "".join(f'<circle class="l" style="fill:#fff" cx="{x}" cy="{y}" r="22"/>' + tx(x, y, n) for n, (x, y) in pos.items()))

D = "doc_112_彰化_埤頭_數學_g7s2e1/"
S(Fig(size=220, A=(4, 2), B=(-1, 2), C=(-1, -2), D=(4, -2)).fill("ABCD", "#f1f1f1").seg("ABCDA").axes(-2.6, 5.6, -3.4, 3.4).names("ABCD"), D + "s1_9_f1.png")
f = Fig(size=260, A=(3, 4), C=(-3, 4), B=(3, -2), D=(-3, -8)).fill("ACDB").seg("ACDBA").axes(-5, 5.4, -9, 6).right("C", "A", "B").right("A", "C", "D").text("A", "A(3, 4)", 24, -10).text("C", "C(−3, 4)", -26, -10).text("B", "B(3, −2)", 36, 3).names("D"); S(f, D + "s2_8_f1.png")
f = Fig(size=300, B=(-8, 8), C=(12, 0), D=(-2, 20)).axes(-13, 14.5, -3, 22, O=False)
for q in ([(0, 0), (12, 0)], [(-2, 4), (10, 4)], [(-8, 8), (8, 8)], [(-10, 12), (-2, 12)], [(-12, 16), (0, 16)], [(-6, 20), (-2, 20)], [(0, 0), (4, 8)], [(4, 0), (8, 8)], [(8, 0), (10, 4)], [(-2, 4), (0, 8)], [(0, 0), (-4, 8)], [(4, 0), (0, 8)], [(8, 0), (4, 8)], [(12, 0), (8, 8)], [(-8, 8), (-12, 16)], [(-4, 8), (-8, 16)], [(0, 8), (-4, 16)], [(-8, 8), (-2, 20)], [(-10, 12), (-6, 20)], [(-4, 8), (0, 16)], [(-4, 16), (-6, 20)], [(0, 16), (-2, 20)]): f.line(*q)
f.items += [("tk", (1, 0), 0)]; S(f.dot("B", "C", "D").dot((0, 0)).line((-.4, 1), (.4, 1)).text((1, 0), "1", 0, 14).text((0, 1), "1", -13, 0).text((0, 0), "A", -9, 13, "v").text("B", "B", -10, 11, "v").text("C", "C", 2, 15, "v").text("D", "D", -2, -14, "v"), D + "s3_3_f1.png")
for k, (m, c) in dict(A=(1, -1), B=(1, 1), C=(-1, 1), D=(-1, -1)).items(): lin(f"doc_112_彰化_埤頭_數學_g7s2e2/1_13_opt{k}.png", m, c, done=DONE)
for k, (m, c) in dict(A=(-.5, .7), B=(2, 1), C=(-.5, -.7), D=(2, -1)).items(): lin(f"doc_112_彰化_埤頭_數學_g8s2e1/1_13_opt{k}.png", m, c, done=DONE)

D = "doc_112_彰化_埤頭_數學_g7s2e3/"
R(pie, D + "g1_15_16_f1.png", [("紀念品", 5, "5%"), ("住宿費", 35, "35%"), ("車資", 25, "25%"), ("其它", 15, "15%"), ("餐費", 20, "20%")])
R(plot, D + "s1_11_f1.png", list("日一二三四五六"), [25, 18, 12, 20, 18, 28, 15], 0, 30, 5, "星期", "溫度(°C)", labels={0: (25, 0, -13), 1: (18, 14, -8), 2: (12, 0, 14), 3: (20, 0, -13), 4: (18, 0, 14), 5: (28, 0, -12), 6: (15, 4, 14)}, x0=20, unit=38)
R(plot, D + "s1_12_f1.png", range(0, 25, 2), [18, 17.5, 16, 16.5, 18, 19.5, 23, 22, 21, 21, 19, 18, 18], 14, 24, 1, "時間(時)", "溫度(°C)", unit=24)
R(chart, D + "s1_13_f1.png", range(50, 101, 10), [3, 7, 4, 9, 9], 10, 1, "成績(分)", "次數(人)", unit=36)
R(chart, D + "s1_14_f1.png", range(10, 101, 10), [3, 3, 6, 3, 9, 12, 6, 6], 12, 3, "成績(分)", "次數(人)", "line")
R(chart, D + "s1_8_f1.png", range(30, 101, 10), [1, 3, 8, 12, 9, 7, 2], 14, 2, "成績(分)", "次數(人)", "line")
R(plot, D + "s2_6_f1.png", range(7, 13), [135, 143, 149, 145, 148, 156], 120, 160, 5, "月份(月)", "人數(十萬人)", unit=42, x0=22, labels={0: (135, 4, 14), 1: (143, 14, 11), 2: (149, 0, -13), 3: (145, 0, 14), 4: (148, 0, -13), 5: (156, 0, -12)})
R(chart, D + "s2_7_f1.png", range(40, 91, 10), [3, 7, 9, 5, 1], 10, 1, "體重(公斤)", "次數(人)", unit=36)
menu = [("蔬菜烏龍麵", 60), ("香菇肉燥飯", 70), ("鮮蔬蛋包飯", 80), ("茄汁肉醬麵", 80), ("咖哩豬肉飯", 90), ("日式炸雞飯", 100), ("奶油培根麵", 100), ("紅燒牛腩飯", 110), ("橙汁雞丁飯", 120), ("白酒蛤蜊麵", 120), ("海鮮墨魚麵", 140), ("嫩烤豬腳飯", 150)]
R(raw, D + "s1_6_f1.png", 540, 245, tx(270, 18, "價　目　表") + "".join(f'<rect class="l" x="{12 + i * 43}" y="38" width="43" height="195"/>' + "".join(tx(33.5 + i * 43, 58 + j * 22, ch) for j, ch in enumerate(n)) + tx(33.5 + i * 43, 186, p, "n") + tx(33.5 + i * 43, 210, "元") for i, (n, p) in enumerate(menu)))

f = Fig(size=250); q = [(0, 8), (8, 8), (8, 6), (11, 6), (11, 0), (2, 0), (2, 4), (0, 4)]; f.line(*q, q[0]).right(q[1], q[0], q[7]).right(q[0], q[1], q[2]).right(q[2], q[3], q[4]).right(q[3], q[4], q[5]).right(q[4], q[5], q[6]).right(q[5], q[6], q[7]).right(q[6], q[7], q[0])
f.items += [("brace", q[0], q[1], "4x", 20), ("brace", q[3], q[4], "3x", 22), ("brace", q[4], q[5], "4x+1", 20), ("brace", q[7], q[0], "2x", 22), ("mid", q[1], q[2], "2", 13, 1, None), ("mid", q[2], q[3], "3", 14, -1, None)]; S(f, "doc_112_彰化_埤頭_數學_g8s1e1/s3_1_f1.png")
D = "doc_112_彰化_埤頭_數學_g8s1e2/"
f = Fig(size=210, A=(0, 10), B=(0, 0), C=(10, 0), D=(10, 10)); f.seg("ABCDA").line((7, 10), (7, 0), cls="d").line((0, 3), (10, 3), cls="d").brace("AD", "3a", 20, 1).brace("AB", "3a", 22, -1); f.items += [("brace", (7, 0), (10, 0), "2b", 20, ), ("brace", (10, 3), (10, 0), "2b", 22)]; f.items = [("brace", i[1], i[2], i[3], -20) if i[0] == "brace" and i[1] == (7, 0) else i for i in f.items]; S(f, D + "s1_11_f1.png")
f = Fig(size=260, A=(12, 5), B=(0, 0), C=(12, 0), D=(12 - sqrt(5), 0)); S(f.seg("ABCA AD").right("A", "C", "D").names().mid("AB", "13").mid("AC", "5").text(f.mix("A", "D", .55), "√30", -19, 0), D + "s1_5_f1.png")
S(Fig(size=210, A=(0, 3), B=(-4, 0), C=(0, -6), D=(sqrt(28), 0), O=(0, 0)).seg("ABCDA AC BD").right("A", "O", "B").names("ABCD").text("O", "O", 11, 12, "v"), D + "s1_6_f1.png")
S(Fig(size=210, A=(0, 0), B=(3, 0), C=(3, sqrt(40))).seg("ABCA").right("A", "B", "C").mid("AC", "7公尺", off=32).mid("AB", "3公尺", off=20).mid("BC", "？", off=16), D + "s1_7_f1.png")
q = [(0, 0), (3, 0), (3, 2), (2, 2), (2, 3), (6, 3)]; f = Fig(size=250).line(*q).dot(q[0], q[5]).text(q[0], "A", -13, 0, "v").text(q[5], "B", 13, 0, "v"); f.items += [("mid", q[0], q[1], "3", 14, -1, None), ("mid", q[1], q[2], "2", 13, 1, None), ("mid", q[2], q[3], "1", 14, 1, None), ("mid", q[3], q[4], "1", 13, 1, None), ("mid", q[4], q[5], "4", 14, 1, None)]
f.items = [i if not (i[0] == "mid" and i[3] == "1" and i[1] == q[2]) else ("mid", q[2], q[3], "1", 14, 1, None) for i in f.items]
S(f.line((5.2, -.1), (5.2, .9), arrow=1).line((4.8, .3), (6, .3), arrow=1).text((5.2, .9), "北", 0, -12).text((6, .3), "東", 13, 0), D + "s1_9_f1.png")
S(Fig(size=260, A=(0, 0), B=(0, 12), C=(18, 0), D=(5, 0)).seg("ABCA BD").right("B", "A", "C").names(), D + "s2_3_f1.png")
D = "doc_112_彰化_埤頭_數學_g8s1e3/"
R(chart, D + "s1_22_f1.png", range(1, 8), [5, 15, 35, 20, 15, 10], 40, 10, "本數(本)", "相對次數(%)", "line", unit=36, cut=False)
R(plot, D + "s1_24_f1.png", range(30, 66, 5), [0, 5, 10, 40, 50, 80, 90, 100], 0, 100, 10, "體重(公斤)", "累積相對次數(%)", unit=34, x0=16)
D = "doc_112_彰化_埤頭_數學_g8s2e1/"; h = sqrt(3) / 2; f = Fig(size=400)
for i, x in enumerate((0, 2.3, 5.3)):
    f.line((x, 0), (x + 1, 0), (x + .5, h), (x, 0)); x2 = x + .75
    if i: f.line((x + .5, h), (x + 1.5, h), (x + 1, 0))
    if i > 1: f.line((x + 1, 0), (x + 2, 0), (x + 1.5, h))
    f.text((x + (.5, .75, 1)[i], 0), f"第{i + 1}個", 0, 20)
for x in (1.3, 4.2, 7.6): f.line((x, h / 2), (x + .6, h / 2), arrow=1)
S(f.text((8.6, h / 2), "……"), D + "s1_2_f1.png")
T = [9, 13, 16, 16, 16.3, 17.3, 17.2, 15.5, 14.5, 15.3, 17, 16.5, 15.2, 14, 11.7, 10.7, 13.3, 15.2, 16, 15.3, 16.1, 18, 16.5, 19, 20.8, 17.5, 18, 17, 17.4, 16, 12.6]
R(plot, D + "s2_6_f1.png", range(1, 32), T, 8, 24, 2, "日期(日)", "平均溫度(°C)", unit=15, x0=8, every=5, H=210)

D = "doc_112_彰化_埤頭_數學_g8s2e2/"
def tri3(a, b, c): x = (b * b + c * c - a * a) / (2 * c); return (x, sqrt(b * b - x * x))  # A(0,0) B(c,0)
c1 = tri3(10, 18, 12); f = Fig(size=330, A=(0, 0), B=(12, 0), C=c1, X=(34, 9), Y=(22, 9.6)); f = Fig(size=330, A=(0, 0), B=(12, 0), C=c1)
rot = lambda p, a, o: (o[0] + p[0] * cos(a) - p[1] * sin(a), o[1] + p[0] * sin(a) + p[1] * cos(a)); g = [rot((p[0], p[1]), radians(172), (33, 7.5)) for p in ((0, 0), (12, 0), c1)]
f.seg("ABCA").line(*g, g[0]).mid("AB", "12").mid("BC", "10").mid("AC", "18"); f.items += [("mid", g[0], g[1], "12", 15, -1, None), ("mid", g[1], g[2], "10", 17, -1, None), ("mid", g[0], g[2], "18", 16, 1, None)]; S(f, D + "s1_10_f1.png")
k = 8 * sin(radians(110)) / sin(radians(40)); f = Fig(size=300, A=(0, 0), C=(k, 0), B=P(0, -30, 8)); o = (k + 4, -8.5); u = (o[0], o[1] + k); v = pol(o, 60, 8)
f.seg("ABCA").names().ang("B", "A", "C", "30°", r=20, d=42).ang("A", "C", "B", "40°", r=18, d=36).line(o, u, v, o).ang(u, o, v, "30°", r=20, d=52).ang(o, u, v, "40°", r=18, d=46).mid("AB", "8 cm", off=26, side=-1); f.items.append(("mid", o, v, "8 cm", 28, -1, None)); S(f, D + "s1_11_f1.png")
co = 12 / 13; ac = 24 * co; f = Fig(size=250, A=(0, 0), B=(24, 0), C=(ac * co, ac * 5 / 13), D=(12, 5), E=(12, 0))
S(f.seg("ABCA").line((12, -4), (12, 11)).right("A", "C", "B").right("D", "E", "B").names("ABC").text("D", "D", -11, -10, "v").text("E", "E", 11, 12, "v").text((12, 11), "L", 0, -11, "v"), D + "s1_14_f1.png")
C = (0, 0); f = Fig(size=250, C=C, A=P(0, 162, 2.3), B=P(0, 222, 2.3), E=P(0, 8, 1.2), D=P(0, -52, 1.2)); S(f.fill("ABC").fill("CDE").seg("ABCA CDEC AD BE").names(), D + "s1_16_f1.png")
r = 3 * sqrt(3); f = Fig(size=280, A=(0, 0), B=(r, 0), C=(0, 3), D=(r + 2, 3.6), F=(r + 5, 3.6), E=(r + 2, 3.6 - r)); S(f.seg("ABCA DEFD").right("B", "A", "C").right("E", "D", "F").names().mid("AC", "3", side=-1).mid("BC", "6", side=-1).mid("DF", "3", side=1).mid("EF", "6", side=1), D + "s1_17_f1.png")
f = Fig(size=200, **{k: P(0, 90 + 72 * i) for i, k in enumerate("ABCDE")}); f.pt(F=P(0, 118, 2 * sin(radians(36)), f.p["D"])); S(f.seg("ABCDEA CF DF EF").names(), D + "s1_19_f1.png")
S(Fig(size=230, A=(0, 2), B=(0, 0), C=(2, 0), D=(2, 2), E=(1, 0), F=(2, -2)).seg("ABCDA AF DF").names("ABCDF").text("E", "E", -9, 13, "v"), D + "s1_20_f1.png")
def T3(A, B, size=230, a=5): C = 180 - A - B; c = a * sin(radians(C)) / sin(radians(A)); return Fig(size=size, B=(0, 0), C=(a, 0), A=P(0, B, c))
f = T3(45, 40); f.pt(p=f.mix("B", "A", 1.22), q=(6.1, 0)); S(f.line("B", "p").line("B", "q").seg("AC").names("BC").text("A", "A", -10, -9, "v").ang("C", "A", "p", "1", r=13, d=24).ang("q", "C", "A", "2", r=13, d=24), D + "s1_4_f1.png")
f = Fig(size=230, A=(3.6, 5.2), B=(.5, 4.6), C=(.2, 1.4), D=(3, 0), E=(5.2, 2.4)); f.pt(x=f.meet("A", "C", "B", "E"), y=f.meet("A", "D", "B", "E")); S(f.seg("AC CE EB BD DA").names("ABCDE").ang("A", "x", "E", "1", r=12, d=22).ang("A", "y", "B", "2", r=12, d=22), D + "s1_5_f1.png")
f = Fig(size=270, A=(3.6, 2.3), B=(0, 1)); th = atan2(1.3, 3.6) + radians(180 + 100); f.pt(C=(3.6 + 2.9 * cos(th), 2.3 + 2.9 * sin(th))); f.pt(p=f.mix("A", "B", 1.25), q=f.mix("B", "C", 1.16), r=f.mix("C", "A", 1.25), Q=f.mix("A", "B", .45), P=f.mix("A", "C", .52))
S(f.fill("ABC").line("A", "p").line("B", "q").line("C", "r").dot("Q", "P").text("A", "A", 14, -6, "v").text("B", "B", -4, -15, "v").text("C", "C", -4, 16, "v").text("Q", "Q", -4, -15, "v").text("P", "P", 14, 2, "v").ang("B", "A", "C", "100°", r=12, d=30).line((5, 1.15), (4.55, 2.0), arrow=1), D + "s1_6_f1.png")
f = Fig(size=240, A=(0, 3), C=(0, 1)); f.pt(B=leg2(-1, 20, 25) if 0 else (-2 * sin(radians(20)) / sin(radians(25)) * sin(radians(45)), 1 - 2 * sin(radians(20)) / sin(radians(25)) * cos(radians(45))), D=(2 * sin(radians(20)) / sin(radians(30)) * sin(radians(50)), 1 - 2 * sin(radians(20)) / sin(radians(30)) * cos(radians(50))))
S(f.seg("ABCDA").names().ang("B", "A", "D", "40°", r=24, d=43).ang("A", "B", "C", "25°", r=28, d=50).ang("C", "D", "A", "30°", r=26, d=46), D + "s1_7_f1.png")
f = T3(40, 60); pa = f.p; s = lambda x, y: __import__("math").dist(pa[x], pa[y]); a, b, c = s("B", "C"), s("C", "A"), s("A", "B"); f.pt(P=tuple((a * pa["A"][i] + b * pa["B"][i] + c * pa["C"][i]) / (a + b + c) for i in (0, 1))); S(f.seg("ABCA PB PC").names().ang("B", "A", "C", "40°", r=18, d=36), D + "s1_9_f1.png")
S(Fig(size=140, A=(0, 0), B=(1, 0)).seg("AB").names(A=(-14, 0), B=(14, 0)).text((.5, 0), "1", 0, -13), D + "s2_1_f1.png")
S(Fig(size=210, B=(0, 0), C=(5, 0), A=(3.2, 2.9)).seg("ABCA").names(), D + "s2_2_f1.png")
S(Fig(size=230, A=(0, 3.6), B=(5, 0)).seg("AB").axes(-.9, 6.1, -.9, 4.6).text("A", "A", -13, 0, "v").text("B", "B", 0, 15, "v"), D + "s2_3_f1.png")
f = T3(66, 76, 250); bd = 5 * __import__("math").dist(f.p["A"], (0, 0)) / (__import__("math").dist(f.p["A"], (0, 0)) + __import__("math").dist(f.p["A"], (5, 0))); f.pt(D=(bd, 0)); S(f.seg("ABCA AD").names(), D + "s2_4_f1.png")
D = "doc_112_彰化_埤頭_數學_g8s2e3/"
def quad(w, a, sl, bl=None): return Fig(size=200, A=P(0, a, sl), B=(0, 0), C=(w, 0), D=(P(0, a, sl)[0] + w, P(0, a, sl)[1]))
f = quad(3, 65, 1.9); S(f.seg("ABCDA").ang("B", "A", "D", "115°", r=12, d=29).ang("C", "B", "A", "65°", r=13, d=32).ang("A", "D", "C", "64°", r=13, d=32), D + "1_9_optA.png")
S(quad(2.4, 68, 2.4).seg("ABCDA").mid("AB", "5").mid("BC", "5").mid("CD", "5").mid("DA", "5"), D + "1_9_optB.png")
f = Fig(size=230, A=(-3, 2.65), C=(3, -2.65)); al, be = radians(18), radians(-32); f = Fig(size=230, B=(-6 * cos(al), -6 * sin(al)), D=(6 * cos(al), 6 * sin(al)), A=(-4 * cos(be), -4 * sin(be)), C=(4 * cos(be), 4 * sin(be)), o=(0, 0))
S(f.seg("ABCDA AC BD").mid("Ao", "4", side=1).mid("oC", "4", side=-1).mid("Bo", "6", side=1, off=13).mid("oD", "6", side=-1, off=13), D + "1_9_optC.png")
f = quad(3, 106, 1.9); S(f.seg("ABCDA").mid("AD", "6").mid("BC", "6").ang("D", "A", "B", "74°", r=13, d=31).ang("C", "B", "A", "106°", r=12, d=30), D + "1_9_optD.png")
if __name__ == "__main__": render(DONE); print(len(DONE))
