#!/usr/bin/env python3
"""替已上站的重畫圖補 PNG 解析度標記（只加 pHYs，不動像素）。
  python scripts/tag_png_dpi.py   # FIGURE_REDRAW.json 裡經 figdraw 畫的模組"""
import concurrent.futures as cf, json, struct, sys, zlib
from apply_redraw import REPO, LOG, fetch, put, storage_key
SKIP = ("edge_manual", "line_manual", "line_trim", "line_manual_2")
def tag(b, dpi=363):
    p = round(dpi / .0254); d = b"pHYs" + struct.pack(">IIB", p, p, 1); c = struct.pack(">I", 9) + d + struct.pack(">I", zlib.crc32(d)); o, i = b[:8], 8
    while i < len(b):
        n = struct.unpack(">I", b[i:i + 4])[0]; t = b[i + 4:i + 8]; ch = b[i:i + 12 + n]; i += 12 + n
        if t != b"pHYs": o += ch
        if t == b"IHDR": o += c
    return o
def go(f):
    p = REPO / "out/redraw/png" / f; k = storage_key(f); cur = fetch(k)
    if cur.status_code != 200 or not p.is_file(): return f, "讀不到"
    old = p.read_bytes(); new = tag(cur.content)
    if cur.content == new: return f, "ok"
    if cur.content != old: return f, "雲端與本機不同"
    r = put(k, new, True)
    if r.status_code not in (200, 201) or fetch(k).content != new: return f, "上傳失敗"
    p.write_bytes(new); return f, "ok"
if __name__ == "__main__":
    F = sorted({f for m, L in json.loads(LOG.read_text()).items() if m not in SKIP for f in L})
    a, n = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 1); F = F[a::n]
    with cf.ThreadPoolExecutor(16) as ex: R = list(ex.map(go, F))
    C = {}
    for f, s in R: C.setdefault(s, []).append(f)
    print({s: len(v) for s, v in C.items()}, [v[:5] for s, v in C.items() if s != "ok"])
