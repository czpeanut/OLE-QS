"""整卷橫放拍攝的附圖：轉正＋裁掉殘留題文（第一批 34 份考卷）；截壞的在 rotate_2.py 重畫。
裁切框用檢視表座標：每張圖縮進 228×187 的格子，左上角 (0,12)。底圖在 out/rotate_src。"""
import json, sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent.parent)]
import cv2, numpy as np
from PIL import Image
from figure_clean import clean
from tag_png_dpi import tag
ROOT = Path(__file__).resolve().parents[2]; SRC = ROOT / "out/rotate_src"; F = json.loads((Path(__file__).parent / "rotate_1_files.json").read_text())
rng = lambda s: [j for p in s.split() for j in (range(int(p.split("-")[0]), int(p.split("-")[1]) + 1) if "-" in p else [int(p)])]
L = rng("0 13-15 17 20-22 28 32 33 35 36 137-143 165 166 185 186 188-191 201 204 222-237 255-257 259-261 284 285 291-293 301 302 305 314 315")
R = rng("2 3 8-12 16 18 19 23 29-31 37-41 50-56 58 76-90 92-96 103 104 160-164 173-177 179-184 192-196 205 207 208 210-214 290 304 306-309 337-344 346 347 349 350")
BOX = {0: (0, 51, 228, 126), 93: (0, 0, 196, 200), 201: (0, 22, 228, 200), 8: (18, 12, 228, 150), 10: (18, 12, 228, 150), 15: (36, 14, 172, 166), 21: (0, 38, 228, 180), 22: (0, 23, 228, 125), 31: (9, 8, 228, 200), 32: (0, 30, 228, 200), 35: (0, 0, 228, 118), 36: (0, 37, 228, 200), 38: (0, 0, 228, 140), 41: (10, 0, 228, 200),
       56: (0, 0, 228, 109), 76: (0, 26, 228, 140), 77: (0, 25, 228, 200), 78: (26, 24, 182, 185), 80: (0, 24, 228, 200), 82: (0, 25, 228, 200), 84: (0, 27, 228, 200), 87: (0, 28, 228, 200), 88: (0, 27, 228, 200), 95: (4, 23, 225, 167), 96: (0, 28, 228, 117),
       137: (0, 0, 228, 150), 138: (0, 0, 228, 144), 139: (33, 19, 228, 128), 140: (8, 0, 228, 181), 160: (0, 28, 228, 200), 161: (0, 44, 228, 200), 162: (0, 0, 228, 116), 163: (0, 0, 228, 151), 164: (0, 45, 228, 200), 175: (10, 44, 180, 132), 176: (0, 0, 228, 124), 179: (8, 64, 228, 200), 180: (10, 35, 228, 172), 181: (8, 37, 222, 150),
       185: (0, 0, 228, 154), 186: (0, 14, 206, 153), 188: (0, 10, 228, 124), 189: (56, 15, 214, 158), 190: (78, 16, 228, 165), 192: (33, 46, 152, 200), 193: (0, 0, 228, 117), 194: (0, 0, 228, 106), 195: (0, 0, 228, 107), 196: (0, 0, 228, 163), 207: (0, 0, 228, 131), 208: (0, 63, 228, 200), 211: (20, 86, 215, 166), 213: (3, 57, 228, 138), 214: (0, 0, 228, 174),
       229: (24, 0, 228, 200), 231: (0, 44, 228, 200), 233: (0, 45, 228, 200), 255: (0, 36, 146, 164), 257: (0, 0, 228, 148), 259: (0, 0, 228, 150), 261: (38, 31, 228, 152), 292: (0, 27, 228, 200), 305: (0, 28, 228, 200), 307: (3, 58, 158, 167), 308: (0, 28, 228, 84), 309: (0, 27, 228, 148), 314: (0, 0, 228, 143), 315: (0, 0, 228, 64),
       340: (58, 0, 228, 128), 341: (0, 0, 183, 200), 346: (0, 0, 228, 98), 347: (0, 0, 153, 200)}
BL = {94: [(0, 10, 82, 28), (0, 178, 20, 201)], 189: [(0, 0, 58, 100), (0, 142, 95, 201)], 190: [(0, 0, 106, 60), (0, 90, 80, 201)], 191: [(161, 92, 229, 150)], 224: [(0, 26, 50, 62)], 225: [(0, 26, 66, 60)], 232: [(0, 0, 14, 32)], 234: [(0, 0, 92, 46)], 236: [(0, 0, 16, 165)], 229: [(24, 20, 30, 90)], 260: [(0, 6, 19, 42)], 31: [(0, 0, 14, 60)], 33: [(0, 0, 6, 200)]}
BOXF = {58: (.034, .172, .998, .855)}   # 直接給比例
DONE = [F[i] for i in L + R]; ROT = {**{F[i]: (i, 90) for i in L}, **{F[i]: (i, -90) for i in R}}
def base(i, a, box=None, bl=(), frac=None):
    f = F[i]; p = ROOT / "out/figs" / f if frac else SRC / f; g = Image.open(p).convert("RGB").rotate(a, expand=True); w, h = g.size; s = min(228 / w, 187 / h); dpi = Image.open(p).info.get("dpi", (220,))[0]
    q = lambda b: tuple(round(min(m, max(0, v))) for v, m in zip((b[0] / s, (b[1] - 12) / s, b[2] / s, (b[3] - 12) / s), (w, h, w, h)))
    for b in bl: g.paste((255, 255, 255), q(b))
    if frac: g = g.crop(tuple(round(v * m) for v, m in zip(frac, (w, h, w, h))))
    elif box: g = g.crop(q(box))
    return g
def trim(g, pad=6):
    a = np.asarray(g.convert("L")) < 170; a = cv2.morphologyEx(a.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); y, x = np.where(a)
    return g.crop((max(0, x.min() - pad), max(0, y.min() - pad), min(g.width, x.max() + pad), min(g.height, y.max() + pad))) if len(x) else g
def render(files):
    for f in files:
        i, a = ROT[f]; g = trim(base(i, a, BOX.get(i), BL.get(i, ()), BOXF.get(i))); im = cv2.cvtColor(np.asarray(g), cv2.COLOR_RGB2BGR); b, m = clean(im); k = 1
        if b is None or m["lost"] > .06 or m["add"] > .04 or m["fill"] < .85: b = im; print(i, "未清理", m)
        else: k = round(b.shape[1] / im.shape[1])
        o = ROOT / "out/redraw/png" / f; o.parent.mkdir(parents=True, exist_ok=True); o.write_bytes(tag(cv2.imencode(".png", b, [cv2.IMWRITE_PNG_COMPRESSION, 9])[1].tobytes(), 220 * k))
def sheet(ids, out, c=8, W=232, H=200):
    from PIL import ImageDraw
    im = Image.new("RGB", (W * c, H * ((len(ids) + c - 1) // c)), (200, 220, 255)); d = ImageDraw.Draw(im)
    for j, i in enumerate(ids): g = Image.open(ROOT / "out/redraw/png" / F[i]).convert("RGB"); s = min((W - 6) / g.width, (H - 15) / g.height); im.paste(g.resize((int(g.width * s), int(g.height * s)), 1), (j % c * W, j // c * H + 13)); d.text((j % c * W + 2, j // c * H), str(i), fill="red")
    im.save(out)
if __name__ == "__main__":
    import concurrent.futures as cf
    assert not set(L) & set(R)
    with cf.ProcessPoolExecutor(8) as ex: list(ex.map(render, [DONE[k::16] for k in range(16)]))
    S = sorted(L + R); [sheet(S[k:k + 48], f"/tmp/r{k // 48}.png") for k in range(0, len(S), 48)]; print(len(S), len(set(S)))
