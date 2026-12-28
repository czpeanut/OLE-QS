"""埤頭 數學 第四批重畫（112 學年 八下段三、九年級）。"""
from pitou_math_3 import *; import math
DONE = []
def S(f, file): f.save(file); DONE.append(file)
def R(fn, file, *a, **k): fn(file, *a, **k); DONE.append(file)
def dist(p, q): return math.dist(p, q)
def tri(a, b, c, size=220, flip=1): """B(0,0) C(a,0)，AC=b，AB=c"""; x = (a * a + c * c - b * b) / (2 * a); return Fig(size=size, A=(x, sqrt(c * c - x * x)), B=(0, 0), C=(a, 0))
def inc(f, A="A", B="B", C="C"): p = f.p; a, b, c = dist(p[B], p[C]), dist(p[C], p[A]), dist(p[A], p[B]); return tuple((a * p[A][i] + b * p[B][i] + c * p[C][i]) / (a + b + c) for i in (0, 1))
def circum(p, q, r):
    ax, ay, bx, by, cx, cy = *p, *q, *r; d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by)); s = lambda x, y: x * x + y * y
    return ((s(ax, ay) * (by - cy) + s(bx, by) * (cy - ay) + s(cx, cy) * (ay - by)) / d, (s(ax, ay) * (cx - bx) + s(bx, by) * (ax - cx) + s(cx, cy) * (bx - ax)) / d)
D = "doc_112_彰化_埤頭_數學_g8s2e3/"
x = 3 / math.tan(radians(77)); f = Fig(size=210).line((0, 3), (4, 3)).line((0, 0), (4, 0)).line((1.8 - x / 5, 3.6), (1.8 + x * 1.2, -.6)).ang((4, 3), (1.8, 3), (1.8 + x, 0), "3", r=13, d=24).ang((4, 0), (1.8 + x, 0), (1.8, 3), "4", r=13, d=24); S(lab(lab(f, (4, 3), 1, 15), (4, 0), 2, 15), D + "s1_2_f1.png")
f = Fig(size=220, A=(0, 3), B=(4.3, 3), C=(5.3, 0), D=(1, 0)); f.pt(O=f.meet("A", "C", "B", "D")); S(f.seg("ABCDA AC BD").names("ABCD").text("O", "O", 0, -16, "v"), D + "s1_3_f1.png")
a = (2, 3); v = pol(a, 240, 2); q = pol(v, -30, (v[1]) / sin(radians(30))); f = Fig(size=230).line((.2, 3), (4.8, 3)).line((.2, 0), (4.8, 0)).line(pol(a, 60, .6), v, pol(q, -30, .7)).ang((4, 3), a, v, "120°", r=13, d=30).ang(a, v, q, "90°", r=12, d=30).ang((5, 0), q, v, "1", r=13, d=24); S(lab(lab(f, (4.8, 3), 1, 15), (4.8, 0), 2, 15), D + "s1_4_f1.png")
f = Fig(size=230, A=(1.6, 4), D=(6.6, 4), B=(0, 0), C=(11, 0)); f.pt(M=f.mix("A", "B", .5), N=f.mix("D", "C", .5)); S(f.seg("ABCDA MN").names(), D + "s1_5_f1.png")
f = Fig(size=250, A=(4, 6), D=(11, 6), B=(0, 0), C=(18, 0), E=(7, 0), F=(11, 0)); f.pt(G=f.meet("A", "F", "D", "E")); S(f.seg("ABCDA AF DE").names("ABCDEF").text("G", "G", 14, 0, "v"), D + "s1_6_f1.png")
w = 5; h = w * math.tan(radians(31)); f = Fig(size=240, A=(0, h), D=(w, h), B=(0, 0), C=(w, 0)); d2 = refl((w, h), (0, h), (w, 0)); f.pt(P=f.meet("A", d2, "B", "C")); S(f.line("A", "B", "P").line("A", "C").line("A", d2, "C").line("A", "D", "C", "P", cls="d").names("ABCD").text("P", "P", -10, 12, "v").text(d2, "D′", 0, 15, "v"), D + "s1_7_f1.png")
h = 2 * sqrt(3); S(Fig(size=230, A=(2, h), D=(6, h), B=(0, 0), C=(8, 0), E=(4, 0)).seg("ABCDA").dot("E").names().mid("AB", "4").mid("CD", "4").mid("AD", "4"), D + "s2_10_f1.png")
S(Fig(size=230, A=(-8, 0), B=(0, -15), C=(8, 0), D=(0, 15), O=(0, 0)).seg("ABCDA AC BD").names("ABCD").text("O", "O", 12, -11, "v"), D + "s2_11_f1.png")
f = Fig(size=230, A=(0, 0), B=(12, 0), D=P(0, 60, 10), E=(10, 0)); f.pt(C=(17, f.p["D"][1])); S(f.seg("ABCDA DE").names("ABCDE").ang("A", "D", "E", "60°", r=18, d=34).ang("D", "C", "B", "60°", r=18, d=34), D + "s2_12_f1.png")
ac = 5; a = ac * sin(radians(70)) / sin(radians(50)); b = ac * sin(radians(60)) / sin(radians(50)); f = Fig(size=250, A=(0, 0), C=(ac, 0), B=P(0, 60, a)); c = ac * sin(radians(60)) / sin(radians(70)); d = ac * sin(radians(50)) / sin(radians(70)); f.pt(D=P(0, -60, d))
S(f.seg("ABCDA AC").names().mid("AB", "a").mid("BC", "b").mid("CD", "c").mid("DA", "d").ang("A", "B", "C", "50°", r=16, d=32).ang("B", "A", "C", "60°", r=16, d=32).ang("B", "C", "A", "70°", r=16, d=30).ang("D", "A", "C", "60°", r=16, d=32).ang("D", "C", "A", "50°", r=16, d=34).ang("A", "D", "C", "70°", r=16, d=30), D + "s2_13_f1.png")
A = (1.6, 3); B = pol(A, -40, 1.75); C = pol(B, 225, 1.9); q = pol(C, -45, C[1] / sin(radians(45))); f = Fig(size=230, A=A, B=B, C=C, D=q).line((.2, 3), (4.4, 3)).line((.2, 0), (4.4, 0)).seg("ABCD").right("B", "C", "D").text("A", "A", 0, -14, "v").text("B", "B", 14, 0, "v").text("C", "C", -14, 0, "v").text("D", "D", 0, 15, "v").ang((4, 3), "A", "B", "1", r=16, d=27).ang((0, 0), "D", "C", "2", r=16, d=27).text((4.4, 3), "L", 12, 0, "v").text((4.4, 0), "M", 13, 0, "v"); S(f, D + "s2_14_f1.png")
f = Fig(size=230, A=P(0, 50, 5 * sin(radians(80)) / sin(radians(50))), B=(0, 0), C=(5, 0)); f.pt(D=f.mix("A", "B", .52), E=f.mix("A", "C", .52)); f.pt(F=(f.p["E"][0] - f.p["D"][0], 0)); f.pt(F=(5 - (5 - 0) * .48, 0)); S(f.seg("ABCA DE EF").names().ang("B", "D", "E", "130°", r=13, d=30), D + "s2_15_f1.png")
f = Fig(size=230, B=(0, 0), C=(6, 0), A=((49 + 36 - 25) / 12, sqrt(24)), D=((4 + 36 - 36) / 12, -sqrt(4 - 1 / 9))); S(f.seg("ABDCA BC").names().mid("AB", "7").mid("AC", "5").mid("BD", "2").mid("DC", "6"), D + "s2_1_f1.png")
A, C = (0, 3.6), (0, 0); v = Fig(A=A, C=C).meet(A, pol(A, -32, 1), C, pol(C, 34, 1)); u = Fig(A=A, C=C).meet(A, pol(A, -64, 1), C, pol(C, 68, 1)); f = Fig(size=230, A=A, C=C).line((-.9, 3.6), (4.2, 3.6)).line((-.9, 0), (4.2, 0)).line(A, v, C).line(A, u, C)
S(f.text("A", "A", 0, -14, "v").text("C", "C", 0, 15, "v").text((4.2, 3.6), "L", 12, 0, "v").text((4.2, 0), "M", 13, 0, "v").ang((4, 3.6), A, v, "1", r=22, d=34).ang(v, A, u, "2", r=22, d=34).ang(u, C, v, "3", r=22, d=34).ang(v, C, (4, 0), "4", r=22, d=34).ang(A, u, C, "", r=8).text(u, "5", 19, 0), D + "s2_4_f1.png")
f = Fig(size=240, A=(0, 8), B=(0, 0), C=(6, 0), D=(14, 6), E=(8, 14), O=(7, 7)); S(f.seg("ABCDEA AC AD CE").right("A", "B", "C").names("ABCDE").text("O", "O", 10, 15, "v").mid("AB", "8").mid("BC", "6"), D + "s2_5_f1.png")
f = T3(62, 50, 260); f.pt(D=f.meet("B", pol((0, 0), 25, 1), "A", "C")); f.pt(E=f.meet("D", (0, f.p["D"][1]), "A", "B")); A, dd, C = f.p["A"], f.p["D"], f.p["C"]; ca = degrees(atan2(A[1], A[0] - 5)); r = .75
f.seg("ABCA BD DE").names(); f.arc("B", r * 1.4, -8, 60, "d"); m1, m2 = P(0, 0, r * 1.4), P(0, 50, r * 1.4); m = pol((0, 0), 25, r * 1.4 * cos(radians(25)) + sqrt(.8 ** 2 - (r * 1.4 * sin(radians(25))) ** 2))
for q in (m1, m2): z = degrees(atan2(m[1] - q[1], m[0] - q[0])); f.arc(q, .8, z - 18, z + 18, "d")
f.arc("C", r, ca - 12, 192, "d").arc("D", r, ca - 12, 192, "d"); q1, q2 = pol(dd, ca, r), pol(dd, 180, r); L0 = dist(q1, q2); z = degrees(atan2(q2[1] - q1[1], q2[0] - q1[0])); f.arc(q1, L0, z - 13, z + 13, "d"); c1, c2 = pol(C, ca, r), pol(C, 180, r); z = degrees(atan2(c2[1] - c1[1], c2[0] - c1[0])); f.arc(c1, L0, z - 13, z + 13, "d"); S(f, D + "s2_6_f1.png")
f = Fig(size=240, A=(.2, 3), D=(6.2, 3), B=(2.6, 0), C=(4.6, 0)); f.pt(E=f.meet("A", "C", "B", "D")); S(lab(lab(f.line((-.8, 3), (7, 3)).line((-.8, 0), (7, 0)).seg("AB AC DB DC").names("ABCD").text("E", "E", 0, -15, "v"), (7, 3), 1, 14), (7, 0), 2, 14), D + "s2_7_f1.png")
S(Fig(size=230, A=(5, 12), D=(15, 12), B=(0, 0), C=(20, 0), E=(5, 0)).seg("ABCDA").seg("AE", "d").right("A", "E", "C").names("ABCD").text("E", "E", 0, 14, "v"), D + "s2_8_f1.png")
S(Fig(size=250, A=(-3, 1), B=(4, 1), C=(3, 7), D=(-4, 7)).seg("ABCDA").axes(-6, 6, -1.6, 9).text("A", "A(−3, 1)", -34, 4).text("B", "B(4, 1)", 32, 4).text("C", "C(3, k)", 32, -4).text("D", "D", -12, -5, "v"), D + "s2_9_f1.png")

D = "doc_112_彰化_埤頭_數學_g9s1e1/"
def poly(f, q, labs, angs=()):
    f.items.append(("fill", list(q), "#eeeeee")); f.line(*q, q[0]); c = (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)); n = len(q); f.items += []
    for i, t in enumerate(labs):
        if t: a, b = q[i], q[(i + 1) % n]; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); nx, ny = (b[1] - a[1]), -(b[0] - a[0]); l = math.hypot(nx, ny); s_ = 1 if nx * (m[0] - c[0]) + ny * (m[1] - c[1]) > 0 else -1; f.text(m, t, nx / l * s_ * 14, -ny / l * s_ * 13)
    for i, t in angs: (f.right(q[i - 1], q[i], q[(i + 1) % n]) if t == 90 else f.ang(q[i - 1], q[i], q[(i + 1) % n], f"{t}°", r=11, d=27))
    return f
def rhom(cx, s, v): c, d = s * sin(radians(30)), s * cos(radians(30)); return [(cx - c, 0), (cx, -d), (cx + c, 0), (cx, d)] if v else [(cx - d, 0), (cx, -c), (cx + d, 0), (cx, c)]
S(poly(poly(Fig(size=300), rhom(0, 3, 1), [3] * 4, [(1, 60)]), rhom(7.2, 4, 0), [4] * 4, [(0, 60)]), D + "1_9_optA.png")
def pent(ox, sc, L5, deg):  # 依邊長與角度大致作圖
    pts = [(ox, 0)]; a = 0
    for l, t in zip(L5[:-1], deg): pts.append(pol(pts[-1], a, l * sc)); a += 180 - t
    return pts
S(poly(poly(Fig(size=330), pent(0, .11, [18, 24, 18, 24, 18], [120, 90, 112, 108]), [18, 24, 18, 24, 18], [(1, 120), (2, 90)]), pent(6.2, .11, [24, 32, 24, 32, 24], [110, 100, 113, 108]), [24, 32, 24, 32, 24], [(1, 110), (2, 100)]), D + "1_9_optB.png")
rec = lambda x, y, w, h: [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]; al4 = [(i, 90) for i in range(4)]
S(poly(poly(Fig(size=240), rec(0, 2, 3, 2), ["", 2, 3, ""], al4), rec(5, 0, 4, 6), ["", 6, 4, ""], al4), D + "1_9_optC.png")
hexa = lambda cx, s: [P(0, 60 * i, s, (cx, 0)) for i in range(6)]
S(poly(poly(Fig(size=330), hexa(0, 3), [3] * 6, [(0, 120), (2, 120), (4, 120)]), hexa(9.2, 4), [4] * 6, [(0, 120), (2, 120), (4, 120)]), D + "1_9_optD.png")
f = Fig(size=280); C = P(0, 25, .45); B = P(0, 205, .55); A = pol(C, 115, sqrt(3)); k2 = lambda p: (2 * p[0], 2 * p[1]); f.pt(A=A, B=B, C=C); f.line(A, B).line(A, C).line(k2(A), k2(B), k2(C), k2(A)).line((0, 0), k2(A), cls="d").dot((0, 0)).text((0, 0), "O", 7, 14, "v").text(A, "A", -13, -4, "v").text(B, "B", 5, 15, "v").text(C, "C", 6, 15, "v").text(k2(A), "A′", 0, -14, "v").text(k2(B), "B′", -8, 13, "v").text(k2(C), "C′", 15, 4, "v"); S(f, D + "g2_9_10_f1.png")
f = Fig(size=230, A=(1.7, 3.6), B=(0, 1.1)); f.pt(B=pol(f.p["A"], 238, 4), C=pol(f.p["A"], -48, 6)); f.pt(D=f.mix("A", "B", .75), E=f.mix("A", "C", 1 / 3)); S(f.seg("ABCA DE").names(), D + "s1_10_f1.png")
f = Fig(size=270, A=(0, 0), B=(5, 0)); u = lambda t: P(0, -37, t); f.pt(P=u(2.05), Q=u(4.1), R=u(6.15), C=u(7.6), S=(5 / 3, 0), T=(10 / 3, 0)); bd = degrees(atan2(0 - f.p["R"][1], 5 - f.p["R"][0]))
f.seg("AB AC RB").line("P", f.mix("P", "S", 1.35)).line("Q", f.mix("Q", "T", 1.2)).names("ABC").text("P", "P", -3, 16, "v").text("Q", "Q", -3, 16, "v").text("R", "R", -3, 16, "v").text("S", "S", 12, -11, "v").text("T", "T", 12, -11, "v")
for k in "PQR":
    f.arc(k, .8, bd - 14, 157, "d"); q1, q2 = pol(f.p[k], 143, .8), pol(f.p[k], bd, .8); l = dist(q1, q2); z = degrees(atan2(q2[1] - q1[1], q2[0] - q1[0])); f.arc(q1, l, z - 16, z + 16, "d")
S(f, D + "s1_4_f1.png")
f = Fig(size=220, A=(1, 4), D=(5.5, 4), B=(0, 0), C=(3, 0)); S(f.line((-1, 4), (6.6, 4)).line((-1, 0), (6.6, 0)).seg("AB AC BD").names("ABCD").text((6.6, 4), "L", 12, 0, "v").text((6.6, 0), "M", 13, 0, "v"), D + "s1_5_f1.png")
f = Fig(size=220, A=(4, 4.4), B=(0, 0), C=(6, 0), D=(3.5, 0)); S(f.seg("ABCA AD").names(), D + "s1_6_f1.png")
f = Fig(size=210, A=(0, 5), B=(0, 0), C=(5.6, 0), D=(0, 2.5), E=(2.8, 2.5)); S(f.seg("ABCA DE").names(), D + "s2_5_f1.png")
f = Fig(size=230, A=(1.9, 5), B=(0, 0), C=(5, 0)); f.pt(D=f.mix("A", "B", .75), F=f.mix("A", "C", .75)); f.pt(E=f.mix("A", "C", .5625)); S(f.seg("ABCA BF DF DE").names(), D + "s2_6_f1.png")
f = tri(10, 10, 5); f = Fig(size=240, B=(0, 0), D=f.p["C"], A=f.p["A"]); bx = 5; f.pt(C=(5, -sqrt(400 - 25))); S(f.seg("ABCDA BD").names().mid("AB", "5").mid("AD", "10").mid("BC", "20").mid("CD", "20").text(f.mix("B", "D", .42), "10", 0, 13), D + "s2_7_f1.png")
f = Fig(size=230, A=(3.6, 5), B=(0, 0), C=(6.5, 0)); [f.pt(**{x: f.mix("A", "B", t), y: f.mix("A", "C", t)}) for x, y, t in (("D", "E", .5), ("F", "G", 5 / 6))]; S(f.seg("ABCA DE FG").names(), D + "s3_2_f1.png")
f = Fig(size=230, A=(4, 9), D=(13.6, 9), B=(0, 0), C=(24, 0)); f = Fig(size=240, A=(4, 14), D=(13.6, 14), B=(0, 0), C=(24, 0)); f.pt(E=f.mix("A", "B", 4 / 9), F=f.mix("D", "C", 4 / 9)); S(f.seg("ABCDA EF").names(), D + "s3_3_f1.png")
f = Fig(size=230, A=(5, 14), D=(18.33, 14), B=(0, 0), C=(20, 0)); f.pt(E=f.mix("A", "B", .4), F=f.mix("D", "C", .4), G=f.meet("A", "C", "B", "D")); S(f.seg("ABCDA EF AC BD").names("ABCDEF").text("G", "G", 2, 18, "v"), D + "s3_4_f1.png")
f = tri(6.4, 8, 6); f.pt(D=f.mix("A", "B", 4 / 6), E=f.mix("A", "C", 3 / 8)); S(f.seg("ABCA DE").names().ang("C", "B", "A", "", r=15).ang("A", "E", "D", "", r=13).mid("AD", "4").mid("AE", "3").mid("DB", "2"), D + "s3_5_f1.png")

D = "doc_112_彰化_埤頭_數學_g9s1e2/"
f = Fig(size=260, O=(0, 0), P=(0, 5), A=(12, 5)); f.pt(B=f.mix("O", "A", 5 / 13)); S(f.circle("O", 5).seg("OA PA").seg("OP", "d").right("O", "P", "A").dot("O").names("PA").text("O", "O", -10, 11, "v").text("B", "B", 17, 9, "v").text(f.mix("O", "B", .5), "5", 4, 14), D + "s1_10_f1.png")
f = Fig(size=260, A=(0, 5), B=(0, 0), D=(8, 0), C=(8, 1), E=(10, 0)); q = [(-1.3, 1), (-.45, 2.1), (-.95, 2.1), (-.32, 3.2), (-.7, 3.2), (0, 5), (.7, 3.2), (.32, 3.2), (.95, 2.1), (.45, 2.1), (1.3, 1), (-1.3, 1)]; f.items.append(("fill", q, "#dcdcdc")); f.items.append(("path", q, "arc", 0))
f.items += [("fill", [(-.2, 0), (.2, 0), (.2, 1), (-.2, 1)], "#999")]
S(f.line((-.2, 0), (-.2, 1)).line((.2, 0), (.2, 1)).line("B", "E").line("A", "E").line("C", "D").names("AE").text("B", "B", 0, 15, "v").text("D", "D", 0, 15, "v").text("C", "C", 5, -13, "v").mid("BD", "8", off=17, side=-1).mid("DE", "2", off=17, side=-1), D + "s1_12_f1.png")
f = Fig(size=270, A=(0, 0), B=(36, 0), C=(0, 24), D=(0, 34), E=(-15, 34)); f.items.append(("fill", [(2, -3), (34, -3), (34, 21), (2, 21)], "#ededed"))
for i in range(4): f.items.append(("path", [(5 + j * 1.0, 2.5 + i * 5 + .55 * sin(j * 1.1)) for j in range(27)], "g arc", 0))
S(f.seg("AB AD DE EB").right("B", "A", "C").right("E", "D", "C").names("ABDE").text("C", "C", 12, -8, "v").mid("DE", "15").mid("CD", "10", side=1).mid("AC", "24", side=-1), D + "s1_13_f1.png")
b = 4 * sqrt(2); f = Fig(size=260, B=(0, 0), C=(4 * sqrt(3) - 4, 0), A=(-4, 4)); S(f.fill("ABC").seg("ABCA").names().ang("C", "B", "A", "135°", r=9, d=24).ang("A", "C", "B", "30°", r=26, d=46).mid("AB", "4√2", off=20, side=-1), D + "s1_14_f1.png")
f = tri(12, 7, 8, 270); f.pt(D=f.mix("A", "B", 3.5 / 8), E=f.mix("A", "C", 4 / 7)); S(f.fill("DBCE").seg("ABCA DE").names().mid("AE", "4").mid("DE", "6", side=1).mid("BC", "12").ang("C", "B", "A", "", r=16).ang("D", "E", "A", "", r=11), D + "s1_15_f1.png")
def circ(size=220, **pts): return Fig(size=size, **{k: (P(0, v) if not isinstance(v, tuple) else v) for k, v in pts.items()}).circle((0, 0), 1)
S(circ(A=130, B=230, C=70, D=-70).seg("AB CD AD BC").names(), D + "s1_16_f1.png")
S(circ(A=162, C=198, D=18, B=-18, O=(0, 0)).seg("AB CD").dot("O").names("ABCD").text("O", "O", 0, -16, "v"), D + "s1_17_f1.png")
S(circ(A=90, B=210, C=330, O=(0, 0)).seg("ABCA").seg("OB OC", "d").dot("O").names("ABC").text("O", "O", 0, 17, "v"), D + "s1_18_f1.png")
f = Fig(size=240, A=(1, 0), B=(-1, 0), O=(0, 0), P=P(0, 40), Q=P(0, 108)); S(f.arc((0, 0), 1, 0, 180).seg("AB AP PQ QB PB").dot("O").names("ABPQ").text("O", "O", 0, 15, "v").ang("P", "A", "B", "70°", r=15, d=32), D + "s1_19_f1.png")
f = Fig(size=230, A=(-1, 0), B=(1, 0), O=(0, 0), C=P(0, 105), D=P(0, 75)); f.pt(E=f.meet("A", "C", "B", "D")); S(f.arc((0, 0), 1, 0, 180).seg("AB AE BE").dot("O").names("ABE").text("O", "O", 0, 15, "v").text("C", "C", -13, -6, "v").text("D", "D", 13, -6, "v"), D + "s1_20_f1.png")
f = Fig(size=220, A=(2.2, 4), B=(0, 0), C=(5, 0)); f.pt(D=f.mix("A", "B", .5), E=f.mix("A", "C", .5)); S(f.seg("ABCA DE").names(), D + "s1_2_f1.png")
f = circ(270, A=90, O=(0, 0), C=(.8, 1)); bq = pol((.8, 1), 238, 1); f.pt(B=min([(x, y) for x, y in [P(0, t / 10) for t in range(1900, 2700)]], key=lambda p: abs((p[0] - .8) * (bq[1] - 1) - (p[1] - 1) * (bq[0] - .8)))); f.pt(D=min([P(0, t / 10) for t in range(0, 900)], key=lambda p: abs((p[0] - .8) * (bq[1] - 1) - (p[1] - 1) * (bq[0] - .8))))
S(lab(lab(lab(lab(f.line((-1.2, 1), (1.7, 1)).line((0, -1.4), (0, 1.7)).line(pol((.8, 1), 58, .65), pol(f.p["B"], 238, .3)).line(pol((.8, 1), 150, 1.2), pol((.8, 1), -30, .75)).dot("O"), (1.7, 1), 2, 15), (0, 1.7), 4, -3, -10), pol((.8, 1), 58, .65), 3, 13, -5), pol((.8, 1), -30, .75), 1, 14, 5).text("A", "A", -12, -11, "v").text("O", "O", -13, 0, "v").text("C", "C", -2, -19, "v").text("D", "D", 19, 5, "v").text("B", "B", -15, -4, "v"), D + "s1_4_f1.png")
f = circ(A=157.5, B=22.5, O=(0, 0)); f.items.insert(0, ("fill", [(0, 0)] + [P(0, 22.5 + 135 * i / 40) for i in range(41)], "#e3e3e3")); S(f.seg("AO OB").dot("O").names("AB").text("O", "O", 0, 16, "v"), D + "s1_7_f1.png")
f = circ(O=(0, 0), A=155, B=65); f.pt(M=f.mix("A", "B", .5)); S(f.seg("AB OM").right("O", "M", "B").dot("O").names("AB").text("O", "O", 5, 15, "v").text("M", "M", -8, -13, "v"), D + "s1_9_f1.png")
S(Fig(size=250, A=(0, 5), B=(12, 0), C=(0, 0)).seg("ABCA").right("A", "C", "B").names().mid("AC", "5").mid("BC", "12").mid("AB", "13"), D + "s2_1_f1.png")
f = Fig(size=210, O=(0, 0), A=(1, 0), B=P(0, 60)); f.items.insert(0, ("fill", [P(0, 60 * i / 30) for i in range(31)], "#d0d0d0")); S(f.arc((0, 0), 1, 0, 60).seg("OA OB AB").names(), D + "s2_2_f1.png")

D = "doc_112_彰化_埤頭_數學_g9s1e3/"
f = Fig(size=230, A=(-2.4, 0), B=(2.4, 0), P=(0, 1.1), C=(0, -1.1)); S(f.line((0, 1.9), (0, -1.1)).seg("AB AP PB AC").right((0, 1), (0, 0), "B").names("ABC").text("P", "P", 12, -9, "v").text((0, 1.9), "L", 0, -11, "v"), D + "s1_11_f1.png")
W, h = 5, 1.5; r = (W * W + h * h) / (2 * W); f = Fig(size=250, A=(0, h), B=(0, -h), C=(W, -h), D=(W, h), E=(0, 0)); px = r - sqrt(r * r - h * h); f.pt(P=(px, h), Q=(px, -h)); S(f.circle((r, 0), r).seg("ABCDA").dot("E").names("ABCD").text("E", "E", -13, 0, "v").text("P", "P", 13, 13, "v").text("Q", "Q", 13, -12, "v"), D + "s1_12_f1.png")
t1 = [(20, 120), (165, 25), (215, 120)]; g1 = '<path class="l" style="fill:#e3e3e3" d="M20,120L165,25L215,120Z"/><path class="l" d="M165,25L117.5,120"/>' + tx(165, 13, "A", "v") + tx(117, 135, "D", "v") + f'<text class="t" style="font-size:15px;paint-order:stroke;stroke:#e3e3e3;stroke-width:5px" x="141" y="76">24公分</text>' + tx(118, 165, "圖(一)")
g2 = '<path class="l" style="fill:#e3e3e3" d="M285,72L432,28L470,92Z"/><path class="l" style="fill:#fff" d="M386,150V80q0,-13 9,-13q9,0 9,13V118q12,-6 20,4q12,0 12,12V150"/><path class="l th" d="M390,75q5,-6 10,0M404,118V132M424,122V134"/>' + tx(400, 165, "圖(二)")
R(raw, D + "s1_14_f1.png", 490, 185, g1 + g2)
f = Fig(size=230, A=(.9, 3), D=(4.9, 3), B=(0, 0), C=(4, 0)); S(f.seg("ABCDA BD").names().ang("A", "D", "B", "1", r=20, d=32).ang("B", "D", "C", "2", r=14, d=24).ang("A", "B", "D", "3", r=14, d=24).ang("D", "B", "C", "4", r=20, d=32), D + "s1_15_f1.png")
f = Fig(size=260, A=(0, 0), B=(6, 0), D=(2, 0), C=((36 + 16 - 25) / 12, sqrt(16 - (27 / 12) ** 2))); f.pt(O=inc(f)); S(f.seg("ABCA AO BO OD").names("ABCD").text("O", "O", 0, -15, "v"), D + "s1_16_f1.png")
f = Fig(size=220, C=(0, 0), A=(0, 20), B=(-21, 0)); f.pt(G=(-7, 20 / 3)); f.pt(D=f.foot("G", "A", "B")); S(f.seg("ABCA GD").right("G", "D", "A").right("A", "C", "B").dot("G").names("ABCD").text("G", "G", 13, 6, "v"), D + "s1_17_f1.png")
f = T3(78, 47, 250); f.pt(I=inc(f), O=circum(f.p["A"], f.p["B"], f.p["C"])); r = f.p["I"][1]; f.circle("I", r); f.items = [("circ", *f.items.pop()[1:3], "", "#eeeeee")]; S(f.seg("ABCA IB IC OB OC").dot("I", "O").names("ABC").text("I", "I", 4, -14, "v").text("O", "O", 4, 15, "v"), D + "s1_18_f1.png")
f = Fig(size=240, A=(-.4, 1.6), B=(-2.6, 0), C=(2.2, 0)); f = Fig(size=240, A=(-.3, 1.7), B=(-2.6, 0), C=(2.5, 0)).seg("ABCA"); f.dot((-2.3, 1.6), (-.05, .8), (-.05, 0), (-.05, -1.35)).names(); [lab_ for lab_ in [f.items.append(("text", p, f"O_{i}", 16, 5 if i != 3 else 13, "v")) for i, p in enumerate([(-2.3, 1.6), (-.05, .8), (-.05, 0), (-.05, -1.35)], 1)]]; S(f, D + "s1_1_f1.png")
O = (0, 0); f = Fig(size=230, O=O, C=P(0, -42), A=P(0, 70), B=P(0, 200), E=P(0, 48)); f.pt(D=(f.p["C"][0] + f.p["E"][0], f.p["C"][1] + f.p["E"][1])); S(f.seg("ABCA OCDEO").names("ABCDE").text("O", "O", -14, 2, "v"), D + "s1_20_f1.png")
f = Fig(size=240, B=(0, 0), C=(6.2, 1.6), A=(2, 4.9), G=(8.2 / 3, 6.5 / 3)); f.pt(D=(6.2 - 1.6 / 6.5 * 8.2, 0)); f.pt(E=(f.p["D"][0] + 8.2 / 3, 6.5 / 3)); S(f.seg("ABCA BDEGB").names("ABD").text("C", "C", 10, 13, "v").text("E", "E", 13, -4, "v").text("G", "G", -7, -14, "v"), D + "s1_22_f1.png")
f = tri(6, 5, 5.6, 240); f.pt(O=inc(f)); r = f.p["O"][1]; Rr = r * 1.28; e = sqrt(Rr ** 2 - r * r); f.items.append(("circ", f.p["O"], Rr, "", "#eeeeee")); f.seg("ABCA").dot("O")
def cut(p, q, n1, n2): m = f.foot("O", p, q); a, b = f.p[p], f.p[q]; l = dist(a, b); u = ((b[0] - a[0]) / l * e, (b[1] - a[1]) / l * e); f.pt(**{n1: (m[0] - u[0], m[1] - u[1]), n2: (m[0] + u[0], m[1] + u[1])})
cut("A", "B", "D", "E"); cut("B", "C", "F", "G"); cut("C", "A", "H", "I"); S(f.names("ABC").text("O", "O", 0, 16, "v").text("D", "D", -13, -5, "v").text("E", "E", -13, -4, "v").text("F", "F", -6, 15, "v").text("G", "G", 6, 15, "v").text("H", "H", 13, -4, "v").text("I", "I", 12, -6, "v"), D + "s1_23_f1.png")
H = 3; s = 2 * H / sqrt(3); f = Fig(size=240, A=(0, 2), D=(0, 0), B=(-s / 2, -1), C=(s / 2, -1), E=(s / 2, 3), F=(-s / 2, 3)); f.pt(M=f.meet("A", "B", "D", "F"), N=f.meet("A", "C", "D", "E")); S(f.fill("AMDN", "#c4c4c4").seg("ABCA DEFD").names("BCEF").text("A", "A", 0, -13, "v").text("D", "D", 0, 14, "v").text("M", "M", -15, 0, "v").text("N", "N", 14, 0, "v"), D + "s1_24_f1.png")
ha = math.acos((25 + 36 - 25) / 60); f = Fig(size=240, A=(0, 0), D=P(0, -108, 5)); f.pt(E=P(0, -108 + degrees(ha), 6)); I = f.mix("D", "E", 5 / 11); r = 24 / 11; f.pt(B=P(0, -108, 8.6)); B = f.p["B"]; v = degrees(atan2(I[1] - B[1], I[0] - B[0])); half = v - 72; f.pt(I=I, C=f.meet("B", pol(B, v + half, 1), "A", "E")); f.p["C"] = f.meet("B", pol(B, 2 * v - 72, 1), "A", "E"); S(f.seg("ABCA DE").dot("I").names("ABCDE").text("I", "I", 3, 15, "v"), D + "s1_25_f1.png")
f = tri(5, 3.4, 5, 270); f.pt(M=(2.5, 0)); f.pt(Q=f.mix("A", "M", 2 / 3)); f.pt(P=f.mix("A", "Q", .5)); f.pt(S=f.meet("B", "P", "A", "C"), R=f.meet("B", "Q", "A", "C")); S(f.seg("ABCA AM QC").seg("BS BR", "d").dot(*"PQRSM").names("ABCMRS").text("P", "P", -9, -13, "v").text("Q", "Q", -13, -9, "v"), D + "s1_5_f1.png")
z = 14; y1 = (6 + sqrt(36 - 4 * 80 / 14)) / 2; x1 = 6 - y1; f = tri(x1 + y1, 14 + y1, 14 + x1, 270); f = tri(x1 + y1, 14 + max(x1, y1), 14 + min(x1, y1), 270); f.pt(I=inc(f)); S(f.circle("I", 2).seg("ABCA").dot("I").names("ABC").text("I", "I", 9, 9, "v"), D + "s1_9_f1.png")

def par2(a, h, k, x0, x1, n=40): return [(x0 + (x1 - x0) * i / n, a * (x0 + (x1 - x0) * i / n - h) ** 2 + k) for i in range(n + 1)]
D = "doc_112_彰化_埤頭_數學_g9s2e1/"
for k, (h, v) in dict(A=(-1.2, -1.3), B=(1.2, -1.3), C=(-1.2, .8), D=(1.2, .8)).items():
    f = Fig(size=170).axes(-3, 3, -2.2, 3.2); f.items.append(("path", par2(1, h, v, h - 1.45, h + 1.45), "", 0)); S(f, D + f"1_2_opt{k}.png")
R(chart, D + "s1_13_f1.png", range(40, 101, 10), [2, 9, 4, 12, 9, 4], 14, 2, "成績(分)", "次數(人)", "line", unit=36)
X = lambda v: 45 + v * 4; b = '<path class="l" d="M45,10V190H470"/>' + "".join(f'<path class="l" d="M{X(v)},190v5"/>' + tx(X(v), 207, v, "n", 15) for v in range(0, 101, 10)) + tx(500, 207, "分數(分)", "t", 15)
for i, (n, q) in enumerate([("甲", (12, 25, 65, 82, 98)), ("乙", (15, 20, 42, 64, 88)), ("丙", (25, 54, 78, 90, 100))]):
    y = 45 + i * 57; b += tx(22, y, n) + f'<path class="l" d="M{X(q[0])},{y}H{X(q[1])}M{X(q[3])},{y}H{X(q[4])}M{X(q[0])},{y - 7}v14M{X(q[4])},{y - 7}v14"/><rect class="l" style="fill:#e3e3e3" x="{X(q[1])}" y="{y - 10}" width="{(q[3] - q[1]) * 4}" height="20"/><path class="l" d="M{X(q[2])},{y - 10}v20"/>' + "".join(tx(X(v) + (-7 if (n, j) == ("乙", 0) else 5 if (n, j) == ("乙", 1) else 0), y - 20, v, "n", 14) for j, v in enumerate(q))
R(raw, D + "s1_16_f1.png", 540, 220, b)
f = Fig(size=250).axes(-3.4, 3.4, -3.4, 3.4, O=False); f.text((0, 0), "O", -12, 12, "v")
for n, a, dx in (("A", 1.6, -11), ("B", .5, 13), ("D", -.5, 13), ("C", -1.6, -11)): w = sqrt(2.9 / abs(a)); f.items.append(("path", par2(a, 0, 0, -w, w), "", 0)); f.text((w, a * w * w), n, 4 if a in (1.6, -1.6) else 8, -11 if a > 0 else 12, "v")
S(f, D + "s1_4_f1.png")
f = Fig(size=290)
for i in range(-9, 4): f.line((i, -9), (i, 7), cls="g")
for i in range(-9, 8): f.line((-9, i), (3, i), cls="g")
S(f.axes(-9.5, 3.7, -9.5, 7.7), D + "s2_1_f1.png")
f = Fig(size=230, A=(3, -4 / 3), B=(4, 2 / 3), C=(0, 2 / 3), D=(1, -4 / 3)).axes(-1.2, 5.6, -2.8, 4); f.items.append(("path", par2(2 / 3, 2, -2, -.85, 4.85), "arc", 0)); S(f.seg("BC DA").text("A", "A", 12, 3, "v").text("B", "B", 12, 3, "v").text("C", "C", -13, 4, "v").text("D", "D", -11, 5, "v"), D + "s2_2_f1.png")
D = "doc_112_彰化_埤頭_數學_g9s2e2/"
f = Fig(size=240, A=(2, 5.2), B=(0, 0), C=(5.6, 0)); f.pt(D=f.mix("A", "B", .4), F=f.mix("A", "C", 2 / 7), G=f.mix("A", "C", 5 / 7), E=(5.6 * .6, 0)); S(f.seg("ABCA DF BF BG EG").names(), D + "s1_14_f1.png")
h = .866; f = Fig(size=250, A=(0, 0), D=(1, 0), C=(1.5, -h), B=(-h / math.tan(radians(50)), -h)); f.pt(I=inc(f, "A", "B", "D")); S(f.seg("ABCDA AC BD AI").dot("I").names("ABCD").text("I", "I", -11, 6, "v"), D + "s1_17_f1.png")
f = Fig(size=470); d = (6.2, 6.2); add = lambda p: (p[0] + d[0], p[1] + d[1]); A, B, C = (0, 6), (0, 0), (8, 0); w1, w2 = (0, 4), (8 / 3, 4)
f.fill([w1, w2, add(w2), add(w1)], "#d6d6d6").fill([C, w2, add(w2), add(C)], "#e8e8e8").fill([B, C, w2, w1], "#dedede").line(A, B, C, A).line(A, add(A), add(C), C).line(w1, w2, add(w2)).line(B, add(B), add(C), cls="d").line(add(B), add(A), cls="d").line(w1, add(w1), add(w2), cls="d")
for p, n, dx, dy in ((A, "A", -13, 0), (B, "B", -8, 13), (C, "C", 6, 14), (add(A), "D", 0, -13), (add(B), "E", -12, -4), (add(C), "F", 13, 0)): f.text(p, n, dx, dy, "v")
f.text((5, 0), "圖(一)", 0, 45); f.line((15.6, 9), (18.4, 9), arrow=1); d = (6, 3.6); s = lambda x, y: (x + 19, y); C, A, B = s(0, 0), s(10, 0), s(6.4, 4.8); w1, w2 = s(4.267, 3.2), s(7.6, 3.2)
f.fill([w1, w2, add(w2), add(w1)], "#d6d6d6").fill([A, w2, add(w2), add(A)], "#e8e8e8").fill([C, A, w2, w1], "#dedede").line(C, A, B, C).line(B, add(B), add(A), A).line(w1, w2, add(w2)).line(C, add(C), add(A), cls="d").line(add(C), add(B), cls="d").line(w1, add(w1), add(w2), cls="d")
for p, n, dx, dy in ((A, "A", 6, 14), (B, "B", -9, -12), (C, "C", -8, 13), (add(A), "D", 13, 0), (add(B), "E", 0, -13), (add(C), "F", -2, 14)): f.text(p, n, dx, dy, "v")
S(f.text(s(6, 0), "圖(二)", 0, 45), D + "s1_20_f1.png")
if __name__ == "__main__": render(DONE); print(len(DONE))
