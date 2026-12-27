"""埤頭 數學 第五批重畫（111 學年 九上，原圖方向正確但夾鄰題殘字）。"""
from pitou_math_4 import *
DONE = []
def S(f, file): f.save(file); DONE.append(file)
D = "doc_111_彰化_埤頭_數學_g9s1e1/"
f = Fig(size=220, A=(0, 5), B=(0, 0), C=(12, 0), D=(12, 10)); f = Fig(size=220, A=(0, 5), B=(0, 0), C=(12, 0), D=(12, 10), E=(0, 2.5), F=(6, 0), G=(12, 5), H=(6, 7.5)); S(f.seg("ABCDA EFGHE").right("A", "B", "C").right("B", "C", "D").names(), D + "s1_16_f1.png")
f = Fig(size=240, A=(1.5, 3), D=(6, 3), B=(0, 0), C=(4.5, 0)); f.pt(E=f.mix("D", "C", .55)); f.pt(F=f.meet("A", "E", "B", "C")); S(f.seg("ABCDA AF CF").names("ABCDF").text("E", "E", 14, -5, "v"), D + "s1_19_f1.png")
f = tri(8.6, 4, 6, 270); f.pt(D=f.mix("A", "B", 1 / 3), E=f.mix("A", "C", .75)); S(f.seg("ABCA DE").names().mid("AD", "2").mid("DB", "4").mid("AE", "3").mid("EC", "1"), D + "s1_21_f1.png")
f = tri(5, 4.6, 5.8, 250); f.pt(D=f.mix("A", "C", .62)); A, B, C, d0 = (f.p[k] for k in "ABCD"); f.pt(E=f.mix("A", "B", .62 * 4.6 * 4.6 / 5.8 ** 2)); E = f.p["E"]
ba, da, de = degrees(atan2(A[1], A[0])), degrees(atan2(A[1] - d0[1], A[0] - d0[0])), degrees(atan2(E[1] - d0[1], E[0] - d0[0])); r = 1.25; l = dist(P(0, 0, r), P(0, ba, r))
f.seg("ABCA").line(f.mix("D", "E", -.25), f.mix("D", "E", 1.25)).arc("B", r, -10, ba + 12, "d").arc("D", r, da - 10, de + 12, "d")
for q1, q2 in ((P(0, 0, r), P(0, ba, r)), (pol(d0, da, r), pol(d0, de, r))): z = degrees(atan2(q2[1] - q1[1], q2[0] - q1[0])); f.arc(q1, l, z - 14, z + 14, "d")
S(f.names("ABC").text("D", "D", 13, -7, "v").text("E", "E", -9, -14, "v"), D + "s1_22_f1.png")
f = Fig(size=230, C=(3.4, 4.2), A=(0, 0), B=(5, 0)); f.pt(D=f.mix("C", "A", .6), E=f.mix("C", "B", .6)); f.pt(F=(3, 0)); S(f.seg("ABCA DE EF").names(), D + "s1_7_f1.png")
f = Fig(size=250, A=(1, 3), B=(0, 0), C=(5, 0), D=(6, 3)); f.pt(F=f.mix("A", "D", .68)); f.pt(E=f.meet("B", "F", "C", "D"), G=f.meet("A", "C", "B", "F")); S(f.seg("ABCDA BE DE AC").names("ABCDE").text("F", "F", -5, -14, "v").text("G", "G", 2, 18, "v"), D + "s2_2_f1.png")
D = "doc_111_彰化_埤頭_數學_g9s1e2/"
def reg(k, q, *ls, big=0):
    f = Fig(size=180); f.items.append(("fill", q, "url(#h)")); f.circle((0, 0), 1); [f.line(*l) for l in ls]; S(f.dot((0, 0)), D + f"1_11_opt{k}.png")
arcp = lambda a, b: [P(0, a + (b - a) * i / 50) for i in range(51)]
reg("A", [(-1, 0)] + arcp(-40, 0), [(-1, 0), (1, 0)], [(-1, 0), P(0, -40)])
reg("B", arcp(-30, 210), [P(0, -30), P(0, 210)]); reg("C", [(0, 0)] + arcp(53, 333), [P(0, 53), (0, 0), P(0, 333)]); reg("D", [P(0, 218)] + arcp(8, 84), [P(0, 84), P(0, 218), P(0, 8)])
f = Fig(size=430); x = 0
for i, (r, a, (u, v)) in enumerate([(1, 150, "AB"), (2, 120, "CD"), (3, 60, "EF"), (4, 50, "GH")], 1):
    c = (x + r, 0); f.circle(c, r); p, q = P(0, 270 - a / 2, r, c), P(0, 270 + a / 2, r, c); f.line(p, c, q).dot(c, r=2).ang(p, c, q, r=7).text((x + r, -r), f"{a}°", 0, 30).text(p, u, -9, 11, "v").text(q, v, 9, 11, "v"); f.items.append(("text", c, f"O_{i}", *((0, -13) if i > 2 else (0, -27 if i == 1 else -13)), "v")); x += 2 * r + 2.2
S(f, D + "s1_12_f1.png")
f = Fig(size=250, O=(0, 0), B=(0, 6), P=(-8, 6)); f.pt(A=f.mix("P", "O", .4)); S(f.circle("O", 6).seg("PB PO OB AB").dot("O").names("PB").text("O", "O", 11, 11, "v").text("A", "A", -11, 9, "v"), D + "s1_14_f1.png")
f = circ(**{k: 90 + 72 * i for k, i in zip("BCDEA", range(5))}); S(f.seg("ABCDEA").line("A", (0, 0), "B").dot((0, 0)).names().text((0, 0), "O", -11, 10, "v"), D + "s1_17_f1.png")
f = Fig(size=270, A=(0, 0), B=(36, 0), C=(0, 24), D=(0, 34), E=(-15, 34)); f.items.append(("fill", [(2, -3), (34, -3), (34, 21), (2, 21)], "#ededed"))
for i in range(4): f.items.append(("path", [(5 + j * 1.0, 2.5 + i * 5 + .55 * sin(j * 1.1)) for j in range(27)], "g arc", 0))
S(f.seg("AB AD DE EB").right("B", "A", "C").right("E", "D", "C").names("ABDE").text("C", "C", 12, -8, "v").mid("DE", "15").mid("CD", "10", side=1).mid("AC", "24", side=-1), D + "s1_1_f1.png")
f = Fig(size=240, O=(0, 0), P=(0, 1), A=(1 / math.tan(radians(40)), 1)); f.pt(B=P(0, 40)); S(f.circle("O", 1).seg("PA OA PB").dot("O").names("A").text("P", "P", -3, -14, "v").text("O", "O", -4, 15, "v").text("B", "B", 14, 9, "v"), D + "s1_23_f1.png")
S(circ(A=116, B=180, C=0, O=(0, 0)).seg("AB BC").dot("O").names("ABC").text("O", "O", 0, 16, "v"), D + "s1_2_f1.png")
c = 2 * sqrt(2) / sqrt(3); S(Fig(size=220, A=(2, 2), B=(0, 2), C=(0, 0), D=(c * cos(radians(-45)), c * sin(radians(-45)))).seg("ABCDA AC").right("A", "B", "C").right("A", "C", "D").names(), D + "s1_4_f1.png")
f = Fig(size=220, A=(-8, 0), B=(0, 0), C=(0, -6)); al = degrees(atan2(-6, 8)); th = degrees(math.acos((64 + 100 - 81) / 160)); f.pt(D=P(0, al - th, 8, (-8, 0))); S(f.seg("ABCDA").right("A", "B", "C").names(), D + "s1_9_f1.png")
if __name__ == "__main__": render(DONE); print(len(DONE))
