"""題組需要兩張圖或原卷沒印出來的圖：合併、補畫"""
import io, json, sys; from pathlib import Path
import remnant_lib as L, remnant_4 as R4; from PIL import Image, ImageDraw, ImageFont; from tag_png_dpi import tag
C = L.C; F = lambda n: ImageFont.truetype(R4.TF, n)
def cap(im, t): o = Image.new("RGB", (max(im.width, 200), im.height + 70), "white"); o.paste(im, ((o.width - im.width) // 2, 0)); ImageDraw.Draw(o).text((o.width / 2, im.height + 40), t, fill="#111", font=F(40), anchor="mm"); return o
def hj(*I, gap=60):
    h = max(i.height for i in I); o = Image.new("RGB", (sum(i.width for i in I) + gap * (len(I) - 1), h), "white"); x = 0
    for i in I: o.paste(i, (x, (h - i.height) // 2)); x += i.width + gap
    return o
def vj(*I, gap=50):
    w = max(i.width for i in I); o = Image.new("RGB", (w, sum(i.height for i in I) + gap * (len(I) - 1)), "white"); y = 0
    for i in I: o.paste(i, ((w - i.width) // 2, y)); y += i.height + gap
    return o
GH, LY, NP = "doc_113_高雄_光華_社會_g8s1e1", "doc_113_高雄_苓雅_社會_歷史_g7s1e3", "doc_112_新北_中平_自然_g8s2e3"
def gh(): q = GH + "_s1_21"; return vj(cap(C.rect_cell(q, 4, [453, 518, 595, 636]), "圖（三）"), cap(C.rect_cell(q, 5, [78, 172, 260, 320]), "圖（四）"))
def ly(): q = LY + "_s1_37"; return hj(cap(C.rect_cell(q, 2, [545, 468, 694, 565]), "出口值比較圖"), cap(C.rect_cell(q, 2, [542, 615, 705, 828]), "產業、新市鎮分布圖"), gap=90)
def np_():
    im, d = R4.cv(300, 110); R4.ln(d, (15, 85), (285, 85), w=2.5); d.rectangle([v * 3 for v in (60, 40, 130, 85)], fill="#d9d9d9", outline="#111", width=6); R4.tx(d, 95, 63, "木塊", 16, R4.TF); R4.ln(d, (130, 62), (150, 62))
    d.rounded_rectangle([v * 3 for v in (150, 54, 205, 70)], 12, outline="#111", width=5)
    for x in range(158, 200, 6): R4.ln(d, (x, 57), (x + 3, 67), w=1.2)
    R4.ar(d, (205, 62), (262, 62)); R4.tx(d, 245, 45, "外力 F", 15, R4.TF); R4.tx(d, 178, 40, "彈簧秤", 14, R4.TF); q = NP + "_s1_35"; import json as J, gzip
    g = Image.open(L.src(NP + "/1_35_optA.png")).convert("RGB"); g = g.resize((round(g.width * 420 / g.height), 420), 1); return hj(cap(im, "圖一"), cap(g, "圖二"), gap=90)
G = {GH + "/g1_21_23_f1.png": gh, LY + "/g1_37_40_f1.png": ly, NP + "/g1_35_37_f1.png": np_}; DONE = list(G)
def render(files):
    for f, g in G.items(): b = io.BytesIO(); C.trim(g()).save(b, "PNG", optimize=True); p = L.OUT / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(tag(b.getvalue(), 290 if f.startswith(NP) else C.DPI))
