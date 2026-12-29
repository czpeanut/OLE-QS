"""殘留題文修圖共用：規格 {檔名:{q,p,r 由原卷重裁} 或 {b:[x0,y0,x1,y1] 裁切, w:[[…]] 塗白（皆為現行圖的像素），s 改以另一張為底，c 由原卷去題文重裁（source_clean），B／W 為比例裁框與塗白}}"""
import io, sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
import source_crop as C; from figure_live import live; from PIL import Image, ImageDraw; from tag_png_dpi import tag
OUT = C.R / "out/redraw/png"; SRC = C.R / "out/remnant_src"
def src(f):
    p = SRC / f
    if not p.is_file(): p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(live(f).read_bytes())
    return p
def make(f, v):
    if "r" in v:
        o = C.labels; C.labels = lambda pg: o(pg) + [("A", C.fitz.Rect(w)) for w in v.get("w", [])]
        try: return C.rect_cell(v["q"], v["p"], v["r"]), C.DPI
        finally: C.labels = o
    if "c" in v:   # 原卷重裁去題文；B 比例裁框、W 比例塗白
        import source_clean; im, d = source_clean.clean(f), C.DPI
    else: im = Image.open(src(v.get("s", f))); d = im.info.get("dpi", (220,))[0]; im = im.convert("RGB")
    X = lambda b: [round(b[0] * im.width), round(b[1] * im.height), round(b[2] * im.width), round(b[3] * im.height)]; v = {**v, "w": v.get("w", []) + [X(w) for w in v.get("W", [])], **({"b": X(v["B"])} if "B" in v else {})}
    g = ImageDraw.Draw(im)
    for w in v.get("w", []): g.rectangle(w, fill="white")
    return C.trim(im.crop(v["b"]) if "b" in v else im), round(d) if d > 100 else 220
def render(Z, files=None):
    for f in files or Z: im, d = make(f, Z[f]); b = io.BytesIO(); im.save(b, "PNG", optimize=True); p = OUT / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(tag(b.getvalue(), d))
