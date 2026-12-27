"""埤頭 數學 第一批重畫（111 學年 七上～八下）。"""
import sys; from pathlib import Path
from math import cos, sin, radians, sqrt, atan2, degrees
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); from figdraw import *
DONE = []
def S(f, file): f.save(file); DONE.append(file)
def P(n, a, r=1, c=(0, 0)): return (c[0] + r * cos(radians(a)), c[1] + r * sin(radians(a)))
D = "doc_111_彰化_埤頭_數學_"

f = Fig(size=250, A=(-3, 5), B=(-3, -5), C=(12, -5), D=(12, 5)).fill("ABCD").seg("ABCDA").axes(-4.5, 13.6, -6, 6.6, O=False)
for t in (-2, -1, 1, 2): f.items += [("tk", (t, 0), 0)]; f.line((-.2, t), (.2, t))
f.text((1, 0), "1", 0, 14).text((0, 1), "1", -11, 0).text((0, 0), "O", -9, 11, "v").text("A", "A(−3, 5)", -10, -14, "n").names("BCD"); S(f, D + "g7s2e2/s2_7_f1.png")
f = Fig(size=300)
for i in range(-7, 8): f.line((i, -7), (i, 7), cls="g").line((-7, i), (7, i), cls="g")
f.axes(-7.4, 7.6, -7.4, 7.6).text((1, 0), "1", 0, 13).text((0, 1), "1", -9, 0); S(f, D + "g7s2e2/s3_2_f1.png")
for k, m, r in [("A", {0: 0, 3: 3}, (3, "L", 1, 1)), ("B", {0: 0, 3: 3}, (3, "R", 1, 1)), ("C", {-3: "−3", 0: 0}, (-3, "L", 1, 1)), ("D", {-3: "−3", 0: 0}, (-3, "R", 1, 1))]:
    S(Fig(size=190).numline(-5, 5, m, r), D + f"g7s2e3/1_4_opt{k}.png")
def frac(f, x, a, b): f.text((x, 0), a, 0, 13, "n").text((x, 0), b, 0, 33, "n"); f.items.append(("bar", (x, 0), 23)); return f
for k, a, b, d in [("A", 3, 5, "R"), ("B", 3, 5, "L"), ("C", 5, 3, "R"), ("D", 5, 3, "L")]:
    S(frac(Fig(size=170).numline(-5, 5, {0: ""}, (0, d, 0, 0)), 0, a, b), D + f"g7s2e3/1_7_opt{k}.png")
chart(D + "g7s2e3/s1_12_f1.png", range(130, 181, 10), [60, 150, 270, 90, 30], 300, 50, "身高(公分)", "次數(人)", "line", [60, 150, 270, 90, ""], unit=40); DONE.append(D + "g7s2e3/s1_12_f1.png")
chart(D + "g7s2e3/s1_14_f1.png", range(40, 61, 5), [9, 14, 7, 6], 15, 3, "體重(公斤)", "次數(人)", labels=[9, 14, 7, 6], unit=44); DONE.append(D + "g7s2e3/s1_14_f1.png")
chart(D + "g7s2e3/s1_15_f1.png", range(30, 81, 10), [3, 6, 9, 8, 4], 10, 2, "體重(公斤)", "次數(人)", labels=[3, 6, "", "", ""], unit=40, torn=(2, 3)); DONE.append(D + "g7s2e3/s1_15_f1.png")
pie(D + "g7s2e3/s1_17_f1.png", [("房貸", 30, "30%"), ("餐飲", 25, "25%"), ("娛樂", 15, "15%"), ("雜支", 18, "18%"), ("交通", 12, "12%")], start=-46); DONE.append(D + "g7s2e3/s1_17_f1.png")
S(Fig(size=250).numline(-4.5, 2.8, {i: str(i).replace("-", "−") for i in range(-4, 3)}, (-1, 2, 0, 1)), D + "g7s2e3/s1_3_f1.png")
f = Fig(size=240).numline(8, 17, {10: 10, 12: "2x−1", 15: 15}); [f.text((x, 0), t, 0, -14, "v") for x, t in ((10, "A"), (12, "B"), (15, "C"))]; S(f, D + "g7s2e3/s1_6_f1.png")

D = "doc_111_彰化_埤頭_數學_"
for n, u, v, h, lab in [("s1_5_f1", 3, 4, "5", ("3", "a")), ("s1_6_f1", 5, 12, "13", ("5", "b"))]:
    f = Fig(size=180, A=(0, v), B=(u, 0), C=(0, 0)).seg("ABCA").right("A", "C", "B").names().mid("CB", lab[0]).mid("CA", lab[1]).mid("AB", h); S(f, D + "g8s1e2/" + n + ".png")
S(Fig(size=140, A=(0, 1), B=(0, 0), C=(1, 0), D=(1, 1)).seg("ABCDA BD").names().mid("BC", "6"), D + "g8s1e2/s1_7_f1.png")
f = Fig(size=190, A=(0, 24), B=(-7, 0), C=(7, 0)); S(f.seg("ABCA").names().mid("AB", "25").mid("AC", "25").mid("BC", "14"), D + "g8s1e2/s1_8_f1.png")

D = "doc_111_彰化_埤頭_數學_g8s2e2/"
f = Fig(size=210, A=(20, 250), B=(0, 80), D=(248, 80), E=(190, 222), C=(125, 20))
f.pt(Q=f.meet("A", "D", "B", "E"), R=f.meet("A", "C", "B", "E"), S=f.meet("A", "C", "B", "D"), T=f.meet("E", "C", "B", "D"), P=f.meet("E", "C", "A", "D"))
f.fill("AQEPDTCSBR").seg("AD BE AC EC BD").names("ABCDE").text("Q", "Q", 0, -15, "v").text("R", "R", -13, -3, "v").text("P", "P", 14, -2, "v").text("S", "S", -11, 13, "v").text("T", "T", 12, 13, "v"); S(f, D + "s1_13_f1.png")
C = (0, 0); f = Fig(size=250, C=C, A=P(0, 162, 2.3), B=P(0, 222, 2.3), E=P(0, 8, 1.2), D=P(0, -52, 1.2))
S(f.fill("ABC").fill("CDE").seg("ABCA CDEC AD BE").names(), D + "s1_14_f1.png")
f = Fig(size=210, A=(1.25, 2.1), B=(0, 0), C=(3.1, 0)); h = 2.22; w = sqrt(h * h - 2.1 ** 2)
S(f.seg("ABCA").arc("A", h, 238, 302, "d").cross((1.25, -.85), .16).names(), D + "s1_15_f1.png")
f = Fig(size=270, A=(0, 8), B=(0, 0), D=(6, 0)); t = 2 * atan2(6, 8); f.pt(C=(8 * sin(t) / cos(t), 0)); f.pt(E=f.foot("D", "A", "C"))
S(f.seg("ABCA AD DE").right("A", "B", "D").right("D", "E", "C").names().text(f.p["A"], "×", 7, 27, "n").text("A", "×", 21, 21, "n"), D + "s1_16_f1.png")
A = (0, 0); x, ytop = 1, 0; u = 1 / (1 / 1); f = Fig(size=250, P1=(0, 0)); y = 1; a = y / __import__("math").tan(radians(66)); d = a + y / __import__("math").tan(radians(63)); e = a + y / __import__("math").tan(radians(35))
f = Fig(size=270, P1=(0, 0), T1=(a, 1), D1=(d, 0), E1=(e, 0)); f.line("P1", "T1", "E1", "P1").line("T1", "D1").ang("T1", "P1", "D1", "66°").ang("E1", "D1", "T1", "117°", r=14, d=30).ang("T1", "E1", "D1", "35°", r=26, d=46).ang("P1", "T1", "D1", "x°", r=18, d=36).ang("D1", "T1", "E1", "y°", r=26, d=56); S(f, D + "s1_18_f1.png")
f = Fig(size=200, **{k: P(0, 90 + 72 * i) for i, k in enumerate("ABCDE")}); s = 2 * sin(radians(36)); f.pt(F=(f.p["C"][0] + 0, 0)); base = 180 - 62; f.pt(F=P(0, base, s, f.p["D"]))
S(f.seg("ABCDEA CF DF EF").names(), D + "s1_19_f1.png")
f = Fig(size=230, A=(0, 0), B=(20, 0), C=(12.8, 9.6)); f.pt(D=f.meet("A", "C", (10, 0), (10, 1)))
S(f.seg("ABCA").line((10, -4), (10, 12.5)).right("A", "C", "B").names("ABC").text("D", "D", -11, -9, "v").text((10, 12.5), "L", 0, -10, "v").right((10, 5), (10, 0), "B"), D + "s1_20_f1.png")
S(Fig(size=190).line(P(0, 30, 2), P(0, 210, 2)).line(P(0, 120, 1.7), P(0, 300, 1.7)).text(P(0, 30, 2), "L", 10, -8, "v").text(P(0, 300, 1.7), "M", 10, 9, "v").text((0, 0), "2", 5, -20).text((0, 0), "1", -20, -5).text((0, 0), "4", -5, 20).text((0, 0), "3", 20, 5), D + "s1_4_f1.png")
def tri(p, a, r, l, k): return P(0, a, l, p)
O = (0, 0); aA, aB, aD, aC = 72, 48, 67, 53; f = Fig(size=230, O=O, A=P(0, 150, sin(radians(aB)) * 1.3), D=P(0, -30, sin(radians(aC)) * 1.7)); f.pt(B=P(0, 210, sin(radians(aA)) * 1.3), C=P(0, 30, sin(radians(aD)) * 1.7))
S(f.seg("AB CD AD BC").names("ABCD").text("O", "O", 0, 17, "v").ang("B", "A", "O", "72°", r=14).ang("A", "B", "O", "48°", r=14).ang("O", "D", "C", "67°", r=14), D + "s1_7_f1.png")
f = Fig(size=240, A=(0, 3), C=(0, 1)); m = __import__("math"); 
# ∠A 被 AC 分成 a1+a2=35、∠B=25、∠D=30：取 a1=18
def leg(sg, a, b): c = a + b; L = 2 * sin(radians(180 - c)) / sin(radians(b)); r = 2 * sin(radians(a)) / sin(radians(b)); return (sg * r * sin(radians(c)), 1 - r * cos(radians(180 - c)) * -1 * -1) if 0 else (sg * r * sin(radians(c)), 3 - 2 - r * cos(radians(c)) * 1)
f.pt(B=leg(-1, 18, 25), D=leg(1, 17, 30)); S(f.seg("ABCDA").names().ang("B", "A", "D", "35°", r=26, d=48).ang("A", "B", "C", "25°", r=30, d=52).right("B", "C", "D"), D + "s1_8_f1.png")
k = 8 * sin(radians(98)) / sin(radians(57)); p, q, r = (0, 0), (8, 0), (8 - k * cos(radians(25)), -k * sin(radians(25)))
f = Fig(size=280).line(p, q, r, p).ang(r, p, q, "98°", r=12, d=26).ang(p, q, r, "25°", r=30, d=50); f.items.append(("brace", p, q, "8", 18)); sh = lambda t: (8.6 - t[0] + .6, -5.6 - t[1]); p2, q2, r2 = map(sh, (p, q, r))
f.line(p2, q2, r2, p2).ang(p2, q2, r2, "25°", r=30, d=50).ang(q2, r2, p2, "x°", r=16); f.items.append(("brace", p2, q2, "8", 18)); S(f, D + "s1_9_f1.png")
S(Fig(size=170, A=(0, 0)).line((2.6, 0), "A", P(0, 40, 2.2)).names(), D + "s2_1_f1.png")
S(Fig(size=200).line((0, 1), (3, 1)).line((0, 0), (5, 0)).text((1.5, 1), "a", 0, -13, "v").text((2.5, 0), "b", 0, -13, "v"), D + "s2_2_f1.png")
S(Fig(size=230, A=(0, 2), B=(0, 0), C=(2, 0), D=(2, 2), E=(1, 0), F=(2, -2)).seg("ABCDA AF DF").names("ABCDF").text("E", "E", -9, 13, "v"), D + "s2_3_f1.png")
D = "doc_111_彰化_埤頭_數學_g8s2e3/"; para = dict(A=(.9, 1.5), D=(3.7, 1.5), B=(0, 0), C=(2.8, 0))
def par(): return Fig(size=190, **para).seg("ABCDA").names("ABCD")
f = par(); f.pt(E=f.mix("A", "B", .5), F=f.mix("C", "D", .5)); S(f.seg("EF").names("ABCDEF"), D + "1_12_optA.png")
S(par().seg("BD"), D + "1_12_optB.png")
f = par(); f.seg("AC BD"); f.pt(O=f.meet("A", "C", "B", "D")); o = f.p["O"]; S(f.line((o[0] - .28, -.45), (o[0] + .28, 1.95)).text((o[0] + .28, 1.95), "L", 9, -5, "v").text("O", "O", 17, -2, "v"), D + "1_12_optC.png")
f = par(); f.pt(E=f.mix("A", "D", .35), F=f.mix("B", "C", .3)); S(f.seg("EF").names("ABCDEF"), D + "1_12_optD.png")
rh = dict(A=(0, 1.15), B=(-1.9, 0), C=(0, -1.15), D=(1.9, 0))
def rho(): return Fig(size=180, **rh).seg("ABCDA").names("ABCD")
S(rho().text("A", "○", 0, 17, "n").text("C", "○", 0, -17, "n").text("B", "×", 21, 0, "n").text("D", "×", -21, 0, "n"), D + "1_17_optA.png")
S(rho().tick("AB BC CD DA"), D + "1_17_optB.png")
S(rho().pt(o=(0, 0)).seg("AC BD").tick("Bo oD").tick("Ao oC", 2).right("A", "o", "D"), D + "1_17_optC.png")
S(rho().seg("AC").tick("AB AD").text("A", "○", -9, 22, "n").text("A", "○", 9, 22, "n").text("C", "○", -9, -22, "n").text("C", "○", 9, -22, "n"), D + "1_17_optD.png")
if __name__ == "__main__": render(DONE); print(len(DONE))
