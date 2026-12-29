"""由原卷 PDF（scripts/source_pdf.py 下載）重裁「選項圖重複或配錯」的題目；規格在 remnant_1.json：
{題號:{標號:{f 檔名, p 頁, r 點座標框, w 要遮的框, dash 補回漂走的虛線, vline／flip 原卷沒印出而補畫}}}；沒有 r 的由 source_crop.auto 定位"""
import io, json, sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
import numpy as np, source_crop as C; from PIL import Image, ImageDraw; from tag_png_dpi import tag
ROOT = C.R; Z = json.loads(Path(__file__).with_suffix(".json").read_text()); s = C.DPI / 72
def cut(q, v):
    if v.get("w"):
        o = C.labels; C.labels = lambda pg: o(pg) + [("A", C.fitz.Rect(w)) for w in v["w"]]
        try: return C.rect_cell(q, v["p"], v["r"])
        finally: C.labels = o
    return C.rect_cell(q, v["p"], v["r"])
def dash(q, v):
    r = v["r"]; m = C.doc(C.bank(q)[0])[v["p"] - 1].get_pixmap(clip=C.fitz.Rect(r), dpi=C.DPI, alpha=False); im = Image.frombytes("RGB", (m.width, m.height), m.samples).copy(); g = ImageDraw.Draw(im); x, y, dx = v["dash"]
    a, b = ((x - r[0] + dx) * s, (y - r[1] - 33) * s), ((x - r[0] - dx) * s, (y - r[1] + 33) * s); L = np.hypot(b[0] - a[0], b[1] - a[1]); at = lambda t: (a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L); t = 0
    while t < L: g.line([at(t), at(min(t + 16, L))], fill="#222", width=5); t += 28
    return C.trim(im)
def flip(im):
    """折線圖：把 2,500～4,500 之間上下翻轉，成為另一條走勢"""
    A = np.array(im); L = A.min(2); b = (0, 0); k = None
    for x in range(L.shape[1]):
        if L[432, x] < 150:
            k = x if k is None else k
            if x - k > b[1] - b[0]: b = (k, x)
        else: k = None
    A[136:376, b[0]:b[1] + 1] = A[136:376, b[0]:b[1] + 1][::-1].copy(); return Image.fromarray(A)
def build(q):
    out = {}; a = None
    for k, v in Z[q].items():
        if "flip" in v: im = flip(out[v["flip"]])
        elif "dash" in v: im = dash(q, v)
        elif "r" in v: im = cut(q, v)
        else: a = a or C.auto(q); im = C.cell(q, a, k)
        if "vline" in v: im = im.copy(); ImageDraw.Draw(im).line([(im.width * .55, im.height * .12), (im.width * .55, im.height * .7)], fill="#444", width=6)
        out[k] = im
    return out
DONE = [v["f"] for q in Z.values() for v in q.values()]
def render(files):
    for q in Z:
        for k, im in build(q).items():
            b = io.BytesIO(); im.save(b, "PNG", optimize=True); p = ROOT / "out/redraw/png" / Z[q][k]["f"]; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(tag(b.getvalue(), C.DPI))
