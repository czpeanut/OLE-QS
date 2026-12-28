"""埤頭 數學 第二批重畫（111 學年 八下段三、九上、九下）。"""
from pitou_math_1 import *
DONE = []
def S(f, file): f.save(file); DONE.append(file)
def R(fn, file, *a, **k): fn(file, *a, **k); DONE.append(file)
def L(n): return f"L{n}"
D = "doc_111_彰化_埤頭_數學_g8s2e3/"
def lab(f, p, n, dx=0, dy=0): f.items.append(("text", f[p], f"L_{n}", dx, dy, "v")); return f
def pol(p, a, r): return P(0, a, r, p)

f = Fig(size=180).line((0, 0), (1.5, 0), (1.5, 1), (3, 1)).right((0, 0), (1.5, 0), (1.5, 1)).right((3, 1), (1.5, 1), (1.5, 0)); S(lab(lab(f, (3, 1), 1, 16), (0, 0), 2, -16), D + "1_4_optA.png")
V = (0, 0); p, q = P(0, 140, 1.2), P(0, 40, 1.2); a, b = pol(p, 230, 1.1), pol(q, 310, 1.1)
f = Fig(size=210).line(a, p, V, q, b).right(a, p, V).right(V, q, b).ang(q, V, p, "100°", d=36); S(lab(lab(f, a, 1, -8, 12), b, 2, 8, 12), D + "1_4_optB.png")
p = pol(V, 60, 1.3); a, b = pol(V, 120, 1.7), pol(p, 300, 1.7)
f = Fig(size=190).line(a, V, p, b).ang(p, V, a, "60°", d=38).ang(V, p, b, "60°", d=38); S(lab(lab(f, a, 1, -8, -10), b, 2, 10, 10), D + "1_4_optC.png")
a, b = (0, 1.1), (1.1, 0); f = Fig(size=200).line((0, 2.2), V, (2.4, 0)).line(a, b).line(a, pol(a, 30, 1.8)).line(b, pol(b, 30, 1.8)).right((0, 1), V, (1, 0)).ang((0, 2), a, pol(a, 30, 1), "60°", d=34).ang((2, 0), b, pol(b, 30, 1), "30°", r=26, d=48)
S(lab(lab(f, pol(a, 30, 1.8), 1, 13, -4), pol(b, 30, 1.8), 2, 13, -4), D + "1_4_optD.png")
f = Fig(size=280, A=(6, 8), B=(12, 8), C=(27, 0), D=(0, 0), E=(6, 0), F=(12, 0)); f.fill("ABCD", "#f1f1f1").seg("ABCDA").seg("AE BF", "d").right("A", "E", "F").right("B", "F", "C").names("ABCD").text("E", "E", 0, 14, "v").text("F", "F", 0, 14, "v").mid("AB", "6").mid("BC", "17").mid("DA", "10").brace("DC", "27", 34, -1); S(f, D + "g2_2_2_f1.png")
S(par(), D + "s1_12_f1.png")
f = Fig(size=270)
for (x, y), n, a in [((0, 1.45), "甲", 73), ((1.75, 1.45), "乙", 89), ((0, 0), "丙", 94), ((1.75, 0), "丁", 107)]:
    c, s = cos(radians(a)), sin(radians(a)); q = [(x, y), (x + 1, y), (x + 1 + c, y + s), (x + c, y + s)]; f.line(*q, q[0]).text((x + .5 + c / 2, y + .62 * s), n).ang(q[1], q[0], q[3], f"{a}°", r=12, d=27)
S(f, D + "s1_13_f1.png")
f = Fig(size=420); w, h, s = 1.9, 1.35, .75
for i, n in enumerate("甲乙丙"):
    x = i * 3.1; B, C, Dd, A = (x, 0), (x + w, 0), (x + w + s, h), (x + s, h); T = (x + s + .85, h); O = (x + 1.35, .62)
    for tri in ([[A, B, C]], [[A, B, T], [T, C, Dd]], [[A, O, Dd], [B, O, C]])[i]: f.fill(tri, "url(#h)").line(*tri, tri[0])
    f.line(A, B, C, Dd, A).text((x + w / 2, 0), n, 0, 18)
S(f, D + "s1_14_f1.png")
f = Fig(size=210, A=(1.4, 6), B=(0, 0), C=(8, 0), D=(9.4, 6)); f.pt(P=(1.4 * 3.5 / 6 + 8 / 3, 3.5)); S(f.seg("ABCDA PA PB PC PD").names(), D + "s1_15_f1.png")
f = Fig(size=260, A=(0, 0), D=(12.5, 0), G=(4.5, -6), E=(3.6, -4.8), F=(6.1, -4.8), B=(-2, -4.8), C=(10.5, -4.8))
S(f.seg("ABCDA AG DG").right("A", "G", "D").names("ABCDG").text("E", "E", -10, 11, "v").text("F", "F", 11, 11, "v"), D + "s1_16_f1.png")
f = Fig(size=210, A=(1.6, 5), D=(5.6, 5), B=(0, 0), C=(8, 0)); f.pt(G=f.mix("A", "B", .5), H=f.mix("D", "C", .5)); f.pt(E=f.mix("A", "G", .5), F=f.mix("D", "H", .5)); S(f.seg("ABCDA GH EF").names(), D + "s1_19_f1.png")
t = 25; O = (0, 0); q1, q2, q3 = pol(O, t, 4), pol(pol(O, t, 4), t - 90, 4), pol(O, t - 90, 4); f = Fig(size=270, D=O, F=(1.5, -1.5)); f.pt(G=f.meet(O, q1, (1.5, 0), (1.5, 1)), E=f.meet(O, q3, (0, -1.5), (1, -1.5)))
f.fill("DEFG", "url(#h)").line((-1.5, -1.5), (1.5, -1.5), (1.5, 1.5), (-1.5, 1.5), (-1.5, -1.5)).line(O, q1, q2, q3, O).text("D", "D", -11, -3, "v").text("G", "G", 12, 10, "v").text("E", "E", -5, 15, "v").text("F", "F", 12, 11, "v")
f.items += [("mid", (-1.5, 1.5), (1.5, 1.5), "3公尺", 15, 0, None), ("mid", q1, q2, "4公尺", 28, 0, None)]; S(f, D + "s1_20_f1.png")
f = Fig(size=290, A=(0, 9), B=(0, 0), C=(23, 0), D=(23, 9)); S(f.fill("ABCD", "#f1f1f1").seg("ABCDA").line((7, 9), (16, 0), cls="d").brace("AD", "23", 24, 1).brace("DC", "9", 24, 1).right("A", "B", "C").right("B", "C", "D").right("C", "D", "A").right("D", "A", "B").ang((0, 0), (16, 0), (7, 9), "45°", r=18, d=38), D + "s1_22_f1.png")
f = Fig(size=240, A=(4, 10), B=(0, 0), C=(4, 0), E=(4, 8.6), D=(8.3, 4.3)); S(f.seg("ABCA EDC").right("B", "C", "A").right("E", "D", "C").names("ABCD").text("E", "E", 13, -4, "v").ang("C", "E", "D", "1", r=14, d=24).ang("B", "A", "C", "2", r=34, d=46).ang("C", "B", "A", "3", r=16, d=27), D + "s1_2_f1.png")
u = 57; f = Fig(size=230, B=(3, 2), A=(.2, 2)); f.pt(C=pol((3, 2), u + 180, 2 / sin(radians(u)))); c = f.p["C"]; f.pt(D=(c[0] + 1.1, 0), F=pol((1.9, 2), u, .75), G=pol((1.9, 2), u + 180, 2.35)); f.pt(E=pol(f.p["D"], u, .85)); x = (1.9, 2)
S(f.seg("ABCDE FG").names().ang("A", x, "G", "1", r=13, d=23).ang("E", "D", "C", "2", r=11, d=20), D + "s1_5_f1.png")
f = Fig(size=230, A=(0, 0), B=(0, -3)); f.pt(E=pol((0, 0), -60, 1.5)); f.pt(F=pol(f.p["E"], 58, 1.75)); f.pt(C=pol(f.p["F"], -45, .9)); c = f.p["C"]; f.pt(D=(c[0], -3))
S(f.seg("BAEFC").line((c[0], .5), "D").names("ABDEF").text("C", "C", 13, 0, "v").ang("A", "E", "F", "1", r=14, d=25).ang("E", "F", "C", "2", r=12, d=22), D + "s1_6_f1.png")
f = Fig(size=210, A=(2.2, 4), D=(2.2 + 3.6, 4), B=(0, 0), C=(6.6, 0)); f.pt(E=f.meet("A", "C", "B", "D")); S(f.seg("ABCDA AC BD").names("ABCD").text("E", "E", 0, 16, "v"), D + "s1_7_f1.png")
f = Fig(size=290, A=(-1.3, 3), B=(-1.3, 0), C=(9.2, 0), D=(9.2, 3), F=(5, 0)); f.pt(E=(5 - 3 / 2.7475, 3))
def refl(p, a, b): h = Fig(p=p, a=a, b=b).foot("p", "a", "b"); return (2 * h[0] - p[0], 2 * h[1] - p[1])
E = f.p["E"]; d2, c2 = refl((9.2, 3), E, (5, 0)), refl((9.2, 0), E, (5, 0)); X = f.meet(E, d2, (0, 0), (1, 0))
f.line("E", "A", "B", X).line("E", "F").line(E, d2, c2, "F").line("E", "D", "C", "F", cls="d").line(X, "F", cls="d").names("ABCDEF").text(d2, "D′", -12, 8, "v").text(c2, "C′", 0, 15, "v").ang("B", "F", "E", "1", r=14, d=24).ang("A", "E", X, "2", r=16, d=27); S(f, D + "s1_8_f1.png")
a0 = (2.6, 3); p1 = pol(a0, 222, 1.15); p2 = pol(p1, 255, 1.1); e = p2[1] / sin(radians(68)); p3 = pol(p2, -68, e); f = Fig(size=240)
f.line((0, 3), (4.4, 3)).line((0, 0), (4.4, 0)).line(pol(a0, 42, .6), pol(p1, 222, .8)).line(p1, pol(p2, 255, .85)).line(p2, pol(p3, -68, .5)).text((0, 3), "L_1", -16, 0, "v").text((0, 0), "L_2", -16, 0, "v")
f.ang((0, 3), a0, p1, "1", r=18, d=29).ang(pol(p1, 222, 1), p1, p2, "2", r=22, d=34).ang(pol(p2, 255, 1), p2, p3, "3", r=20, d=32).ang((0, 0), p3, p2, "4", r=15, d=26); S(f, D + "s1_9_f1.png")
f = Fig(size=240, A=(-2.4, 0), B=(0, 0)); f.pt(C=pol((0, 0), 60, 1.9)); f.pt(D=pol(f.p["C"], 290, 3.4)); f.pt(E=(f.p["D"][0] + 2.2, f.p["D"][1])); S(f.seg("ABCDE").names().ang("C", "B", "A", "120°", r=12, d=28).ang("E", "D", "C", "110°", r=12, d=28), D + "s2_1_f1.png")

D = "doc_111_彰化_埤頭_數學_g9s2e2/"
def choc(x, y): return f'<path class="l" style="fill:#bbb" d="M{x - 11},{y}a11,10 0 0 1 22,0Z"/><path class="l" style="fill:#e3e3e3" d="M{x - 9},{y}l3,11h12l3,-11Z"/>'
def lol(x, y): return f'<circle class="l" style="fill:#fff" cx="{x}" cy="{y - 3}" r="9.5"/><path class="l th" d="M{x},{y - 3}a2.5,2.5 0 0 1 4,2a5,5 0 0 1 -9,0a6.5,6.5 0 0 1 11,-5"/><path class="l b" d="M{x + 5},{y + 6}l7,11"/>'
b = '<rect class="l" x="10" y="10" width="250" height="150" rx="6"/>' + tx(135, 32, "楓糖小舖促銷！") + choc(75, 68) + lol(195, 66) + tx(75, 102, "莎莎巧克力") + tx(195, 102, "彩虹棒棒糖") + '<rect class="l th" x="37" y="118" width="76" height="28" rx="4"/><rect class="l th" x="157" y="118" width="76" height="28" rx="4"/>' + tx(75, 132, '<tspan style="font:italic 18px Liberation Serif">x</tspan> 元／顆') + tx(195, 132, '<tspan style="font:italic 18px Liberation Serif">y</tspan> 元／枝') + tx(135, 180, "圖(一)")
for i, (k, m, n) in enumerate([("A 款", 3, 2), ("B 款", 2, 4)]):
    y = 10 + i * 75; b += f'<rect class="l" x="290" y="{y}" width="220" height="75"/>' + tx(320, y + 38, k) + tx(367, y + 38, f"：{m}×") + choc(405, y + 34) + tx(440, y + 38, f"＋{n}×") + lol(476, y + 36)
R(raw, D + "g1_22_23_f1.png", 520, 195, b + tx(400, 180, "圖(二)"))
f = Fig(size=230, A=(2.6, 7), B=(0, 0), C=(9, 0), H=(6, 0)); f.pt(E=f.mix("A", "B", .5), D=f.mix("A", "C", .5), G=(11.6 / 3, 7 / 3)); S(f.fill("GBH").seg("ABCA BD CE GH").names("ABCDEH").text("G", "G", 0, -16, "v"), D + "s1_17_r10231622_1.png")
Y = lambda v: 30 + (75 - v) * 7; b = '<path class="l" d="M60,18V245l-4,3l8,4l-4,3V268H300"/>' + "".join(f'<path class="l" d="M56,{Y(v)}H60"/>' + tx(50, Y(v), v, "n", 15, "end") for v in range(45, 71, 5)) + tx(4, 8, "體重(公斤)", "t", 15, "start")
for x, q, n in ((130, (50, 55, 60, 65, 72), "男生"), (230, (45, 50, 52, 55, 63), "女生")):
    b += f'<path class="l" d="M{x},{Y(q[0])}V{Y(q[1])}M{x},{Y(q[3])}V{Y(q[4])}M{x - 12},{Y(q[0])}h24M{x - 12},{Y(q[4])}h24"/><rect class="l" style="fill:#e3e3e3" x="{x - 20}" y="{Y(q[3])}" width="40" height="{(q[3] - q[1]) * 7}"/><path class="l" d="M{x - 20},{Y(q[2])}h40"/>' + "".join(tx(x + 36, Y(v) + (4 if v == 50 and n == "女生" else 0), v, "n", 15) for v in q) + tx(x, 284, n, "t", 15)
R(raw, D + "s1_19_r10231621_1.png", 310, 300, b)
R(raw, D + "s1_21_r10231622_1.png", 260, 250, '<path class="l" d="M50,190L125,20L200,190"/><path class="l" d="M50,190A75,20 0 0 0 200,190"/><path class="l d" d="M50,190A75,20 0 0 1 200,190M125,20V190H200"/><path class="l th" d="M125,181h9v9"/>' + tx(192, 100, "10 cm", "n") + tx(160, 200, "4 cm", "n", 16))
blob = lambda x, y, w, h: f'<path fill="#333" d="M{x},{y + h * .35}q{w * .1},{-h * .4} {w * .4},{-h * .33}q{w * .35},{-h * .06} {w * .5},{h * .25}q{w * .2},{h * .2} {w * .02},{h * .45}q{-w * .15},{h * .28} {-w * .5},{h * .2}q{-w * .4},{h * .1} {-w * .4},{-h * .25}Z"/>'
def two():
    chart("_a.png", range(130, 181, 10), [4, 8, 9, 9, 4], 14, 2, "身高(公分)", "次數(人)", unit=34); chart("_b.png", range(130, 181, 10), [4, 8, 14, 10, 4], 14, 2, "身高(公分)", "次數(人)", "line", unit=34)
    g = [(OUT / f"svg/{k}.svg").read_text().split("</style>")[1][:-6] for k in ("_a", "_b")]; Yv = lambda v: 220 - v / 14 * 190
    raw(D + "s1_4_r10231621_1.png", 600, 300, f'<g>{g[0]}{blob(139, Yv(15), 80, 135)}{tx(160, 285, "圖(一)")}</g><g transform="translate(300,0)">{g[1]}{blob(105, Yv(15), 80, 135)}{tx(160, 285, "圖(二)")}</g>')
two(); DONE.append(D + "s1_4_r10231621_1.png")
R(iso, D + "s1_7_r10231623_1.png", [[2, 0, 1], [0, 1, 0], [2, 0, 2]], arrows=[("佳俊", "F"), ("老婆", "R"), ("兒子", "B")])
def lin(file, m, k, t=None, pos=None, X=2.4, done=None, w=(-2.1, 2.1)):
    xs = [x for x in (w[0], w[1], (2.1 - k) / m, (-2.1 - k) / m) if w[0] - .01 <= x <= w[1] + .01 and abs(m * x + k) <= 2.11]; a, b = min(xs), max(xs)
    f = Fig(size=170).axes(-X, X, -X, X).line((a, m * a + k), (b, m * b + k))
    if t: q = (b, m * b + k); f.text(q, t, *(pos or (36, 0)))
    f.save(file); (DONE if done is None else done).append(file)
lin(D + "s1_8_r10231622_1.png", 1, .9, "y=x+b", (30, -10))
for i, (m, k) in enumerate([(.8, .8), (-.8, -.8), (.8, -.8), (-.8, .8)]): lin(D + f"s1_8_r10231622_{i + 2}.png", m, k, "y=bx−a", (34, -8 if m > 0 else 10))
f = Fig(size=230, A=(0, 36), B=(0, 0), C=(36, 0), D=(36, 36), E=(12, 36), N=(36, 26), M=(0, 2)); b2 = (-24 / 13, 36 / 13); f.p.pop("B"); f.p.pop("C")
f.fill(["A", "E", "N", "M"], "#f1f1f1").line("M", "A", "D", "N").line("M", "N", "E", b2, "M").line("M", (0, 0), (36, 0), "N", cls="d").names("AEDN").text((0, 0), "B", -3, 14, "v").text((36, 0), "C", 6, 14, "v").text("M", "M", -14, 11, "v").text(b2, "(B)", -17, -4).mid("ED", "24").mid("DN", "10"); S(f, D + "s2_2_r10231621_1.png")
if __name__ == "__main__": render(DONE); print(len(DONE))
