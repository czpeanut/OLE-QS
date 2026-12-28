"""圖緣殘字的手動處理：整條裁、局部抹白、轉正、補字。座標為檢視表座標（每格 235×200、每列 8 張）。"""
import json, sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from PIL import Image, ImageDraw, ImageFont
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; P = json.loads((Path(__file__).parent / "edge_manual.json").read_text()); L, E = P["files"], P["trim"]
FULL = {2, 9, 11, 16, 18, 22, 25, 27, 28, 32, 35, 36, 37, 40, 41, 43, 45, 46, 48, 54, 59, 60, 61, 63, 66, 67, 71, 73, 80, 82, 83, 84, 85, 88, 92, 93, 97, 98, 101, 113, 114}
SIDE = {13: "b", 57: "t", 62: "t", 96: "b", 87: "l"}   # 只裁這幾邊
BL = {13: [(1175, 14, 1410, 22)], 14: [(1410, 14, 1640, 23)], 23: [(1645, 14, 1712, 28)], 26: [(470, 106, 550, 122)], 30: [(1410, 14, 1640, 19)], 31: [(1645, 14, 1875, 18)], 33: [(235, 14, 470, 21)], 34: [(470, 184, 670, 200)], 39: [(1645, 95, 1662, 140)], 44: [(940, 14, 1175, 20)], 47: [(1645, 14, 1880, 20)], 50: [(470, 14, 700, 17)], 51: [(705, 14, 940, 17)], 55: [(1645, 139, 1720, 152)], 58: [(470, 14, 497, 25), (520, 138, 600, 200), (470, 180, 560, 200)], 68: [(940, 134, 1015, 154)], 69: [(1175, 92, 1330, 110), (1175, 78, 1185, 96)], 76: [(940, 121, 1100, 132)], 79: [(1645, 14, 1880, 22)], 87: [(1645, 173, 1692, 200)], 89: [(235, 14, 300, 80)], 94: [(1410, 14, 1560, 30)], 99: [(705, 14, 717, 200), (705, 184, 900, 200)], 103: [(1800, 14, 1880, 26)], 105: [(235, 146, 300, 165)], 106: [(470, 190, 650, 200)], 107: [(705, 14, 940, 20)], 108: [(940, 14, 1060, 24)], 110: [(1410, 14, 1645, 22)], 111: [(1645, 14, 1880, 21)], 115: [(705, 14, 940, 20)], 119: [(1645, 135, 1660, 200)]}
CUT = {64: (0, 35, 232, 66), 81: (268, 14, 470, 186), 91: (705, 14, 940, 74), 86: (1432, 14, 1541, 200)}; ROT = {70, 86, 112}; BL[70] = [(1410, 60, 1433, 192)]
TXT = {3: "註：1 cm＝10 mm＝10000 μm", 52: "體重人口超標比例（%）"}
def build(i):
    g = Image.open(ROOT / "out/figs" / L[i]).convert("RGB"); w, h = g.size; s = min(229 / w, 184 / h, 2); X, oy = i % 8 * 235, 14; a = np.asarray(g); bg = tuple(int(v) for v in np.percentile(a.reshape(-1, 3), 90, axis=0)); d = ImageDraw.Draw(g)
    q = lambda b: (max(0, int((b[0] - X) / s)), max(0, int((b[1] - oy) / s)), min(w, int((b[2] - X) / s)), min(h, int((b[3] - oy) / s)))
    for b in BL.get(i, ()): d.rectangle(q(b), fill=bg)
    t, r, b, l = [v[0] if v else 0 for v in E[i]]
    if i in SIDE: t, r, b, l = (t if "t" in SIDE[i] else 0, r if "r" in SIDE[i] else 0, b if "b" in SIDE[i] else 0, l if "l" in SIDE[i] else 0)
    if i in CUT: g = g.crop(q(CUT[i]))
    elif i in FULL or i in SIDE or i in TXT: g = g.crop((l, t, w - r, h - b))
    if i in ROT: g = g.rotate(-90, expand=True)
    if i in TXT:
        z = max(14, g.width // 22); n = Image.new("RGB", (g.width, g.height + z * 2), bg); top = i == 52; n.paste(g, (0, z * 2 if top else 0)); ImageDraw.Draw(n).text((g.width / 2 if top else z // 2, z if top else g.height + z), TXT[i], fill="#111", font=ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", z), anchor="mm" if top else "lm"); g = n
    return g
ID = sorted(FULL | set(SIDE) | set(BL) | set(CUT) | ROT | set(TXT)); DONE = [L[i] for i in ID]
def render(F):
    for f in F: o = ROOT / "out/redraw/png" / f; o.parent.mkdir(parents=True, exist_ok=True); build(L.index(f)).save(o)
if __name__ == "__main__":
    render(DONE); print(len(DONE)); c = 10; W, H = 188, 160; im = Image.new("RGB", (W * c, H * ((len(ID) + c - 1) // c)), (200, 220, 255)); d = ImageDraw.Draw(im)
    for k, i in enumerate(ID):
        g = Image.open(ROOT / "out/redraw/png" / L[i]); s = min((W - 6) / g.width, (H - 16) / g.height, 2); im.paste(g.resize((max(1, int(g.width * s)), max(1, int(g.height * s))), 1), (k % c * W, k // c * H + 14)); d.text((k % c * W + 2, k // c * H + 1), str(i), fill="red")
    im.save("/tmp/em.png")
