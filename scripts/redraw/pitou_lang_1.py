"""埤頭 英語／國文。原本就清楚的保留：6–11、14、16、19–21、28。"""
import sys, json, io, base64; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from geohist import *
from pitou_bio_1 import pic
from PIL import Image
DONE = []; F = json.loads((Path(__file__).parent / "pitou_lang_files.json").read_text()); ROOT = Path(__file__).resolve().parents[2]
def S(i, w, h, *b): raw(F[i], w, h, PAT + "".join(b)); DONE.append(F[i])
def Crop(i, rot="", box=(0, 0, 1, 1), W=420, **k): s, H = pic(F[i], rot, box, W=W, **{"lo": 30, "hi": 235, **k}); S(i, W, round(H), s)
def emb(g, W):
    k = W * 3 / g.width; g = g.resize((round(g.width * k), round(g.height * k)), Image.LANCZOS); o = io.BytesIO(); g.save(o, "PNG"); H = W * g.height / g.width
    return f'<image width="{W}" height="{H:.1f}" href="data:image/png;base64,{base64.b64encode(o.getvalue()).decode()}"/>', round(H)
# 書法四圖：A 由兩張截圖接合、B 取完整石刻；C、D 原圖不存，借用同校另一題的楷書、小篆匾額
im = lambda i: Image.open(ROOT / "out/figs" / F[i]).convert("L").rotate(90, expand=True)
p, q = im(0), im(1); c = Image.new("L", (224, 183 + q.height), 255); c.paste(p.crop((44, 122, 224, 200)), (44, 122)); c.paste(q.crop((0, 0, 146, q.height)), (74, 183)); s, h = emb(c.crop((74, 124, 218, c.height)), 180); S(0, 180, h, s)
s, h = emb(q.crop((188, 7, q.width, q.height)), 200); S(1, 200, h, s)
FR = (.2, .02, .985, .96)
for i, j in ((2, 24), (3, 25)): s, h = pic(F[j], "", FR, 330, lo=30, hi=235); S(i, 330, round(h), s)
for i in (22, 23, 24, 25): Crop(i, "", FR, 330)
Crop(4, "l", (.01, .008, .99, .992), 600); Crop(5, "", (0, 0, 1, .915), 400)
Crop(12, "l", (.005, .095, .996, .572), 620); Crop(13, "", W=300, blank=((.85, 0, 1, .035),)); Crop(15, "", W=360, blank=((.34, .02, .66, .19), (0, .05, .065, .22))); Crop(17, "", (.02, .025, .975, .96), 420, lo=20); Crop(18, "", W=260, blank=((0, .8, .04, 1),))
Crop(26, "", (.01, .026, .992, .995), 620, blank=((0, 0, .55, .046),)); Crop(27, "", (0, .2, 1, 1), 580)
LV = [("自我實現", "發揮潛能、實現理想"), ("尊重需求", "受到尊重與肯定"), ("社會需求", "愛情、友誼、歸屬感"), ("安全需求", "保護、秩序、穩定"), ("生理需求", "呼吸、水、食物、睡眠")]
S(29, 520, 330, *[(lambda y0, y1, x: area((160 - x(y0), y0), (160 + x(y0), y0), (160 + x(y1), y1), (160 - x(y1), y1), fill=("#f4f4f4", "#e4e4e4", "#d4d4d4", "#c2c2c2", "#b0b0b0")[j]) + ("".join(tx(160, 50 + k * 21, t[k * 2:k * 2 + 2], "t", 18) for k in (0, 1)) if j == 0 else tx(160, (y0 + y1) / 2, t, "t", 20)) + tx(max(175 + x((y0 + y1) / 2), 215), (y0 + y1) / 2 + (8 if j == 0 else 0), f"（{u}）", "t", 17, "start"))(0 if j == 0 else 85 + (j - 1) * 60, 85 + j * 60, lambda y: y * 150 / 325) for j, (t, u) in enumerate(LV)])
Crop(30, "l", (.142, .1, .876, .75), 560)
Crop(31, "r", (.03, .1, .975, .985), 520, lo=20, blank=((.6, .87, .9, .925),)); Crop(32, "", (0, .042, 1, 1), 480, lo=20); Crop(33, "r", (.018, .05, .957, .935), 460, lo=20); Crop(34, "r", W=460, lo=20); Crop(35, "r", (.038, .145, .985, .94), 460, lo=20)
for i in (36, 37, 38, 39): Crop(i, "r", (.025, .03, .975, .975), 320, lo=20)
Crop(40, "r", W=230); Crop(41, "r", W=300); Crop(42, "", (0, 0, .955, .985), 420); Crop(43, "r", W=300); Crop(44, "r", (.018, .065, .978, .963), 560, lo=20); Crop(45, "r", W=260); Crop(46, "r", (0, .035, .952, .943), 320, lo=20)
def Pe(i, V):
    L = ["Children|under 12", "Teenagers", "Adults between|20 and 40", "Adults between|40 and 60", "Adults|over 60"]; g = ["#fff", "url(#sand)", "#8a8a8a", "#cfcfcf", "url(#lh)"]; a0 = 90; s = ""; c = (210, 145); r = 100
    for t, v, f in zip(L, V, g):
        a1 = a0 - v * 3.6; P = lambda a, k=r: (c[0] + k * math.cos(math.radians(a)), c[1] - k * math.sin(math.radians(a))); m = (a0 + a1) / 2; (x0, y0), (x1, y1) = P(a0), P(a1)
        s += path(f"M{c[0]},{c[1]}L{R(x0)},{R(y0)}A{r},{r} 0 0 1 {R(x1)},{R(y1)}Z", f) + halo(*P(m, 64), f"{v}%", "n", 17) + line(P(m, r), P(m, r + 14), cls="th"); x, y = P(m, r + (30 if .3 < abs(math.cos(math.radians(m))) < .85 else 20)); w = t.split("|"); e = math.cos(math.radians(m)); an = "start" if e > .25 else "end" if e < -.25 else "middle"; y += -10 * (len(w) - 1) if m > 0 else 6
        s += "".join(f'<text x="{R(x)}" y="{R(y + k * 19)}" class="n" style="font:16px Liberation Sans;text-anchor:{an}">{u}</text>' for k, u in enumerate(w)); a0 = a1
    S(i, 430, 300, '<defs><pattern id="lh" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="9" height="9" fill="#fff"/><path d="M0,0V9" stroke="#111" stroke-width="1.6"/></pattern></defs>', s)
for i, V in ((47, (15, 15, 5, 40, 25)), (48, (25, 10, 35, 15, 15)), (49, (10, 15, 15, 25, 35)), (50, (10, 15, 35, 15, 25))): Pe(i, V)
Crop(51, "r", (0, .2, 1, 1), 360); Crop(52, "r", (.135, .175, .92, .963), 260, lo=20); Crop(53, "r", (.11, .035, .975, .955), 400, lo=15, hi=245); Crop(54, "r", (.26, .03, .97, .88), 280); Crop(55, "r", (.49, 0, 1, .985), 280, hi=248); Crop(56, "r", W=260)
if __name__ == "__main__": render(DONE); print(len(DONE), len(set(DONE)), sorted(set(range(57)) - {F.index(f) for f in DONE}))
