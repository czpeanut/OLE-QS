"""地科／地理附圖共用元件：真實海岸線、縣市界、板塊邊界、天氣圖、岩層花紋。資料在 scripts/geo/。"""
import json, math
from functools import lru_cache
from pathlib import Path
from labdraw import *
GEO = Path(__file__).resolve().parent / "geo"
LAND = "#d4d4d4"
PAT = ('<defs><pattern id="sand" width="7" height="7" patternUnits="userSpaceOnUse"><rect width="7" height="7" fill="#f4f4f4"/><circle cx="1.8" cy="1.8" r=".9" fill="#333"/><circle cx="5.3" cy="5.3" r=".9" fill="#333"/></pattern>'
       '<pattern id="shale" width="16" height="9" patternUnits="userSpaceOnUse"><rect width="16" height="9" fill="#dedede"/><path d="M1,2.2h8M9,6.7h8M-7,6.7h8" stroke="#333" stroke-width="1"/></pattern>'
       '<pattern id="peb" width="20" height="18" patternUnits="userSpaceOnUse"><rect width="20" height="18" fill="#e9e9e9"/><g fill="#fff" stroke="#333"><circle cx="5" cy="5" r="3.2"/><circle cx="15" cy="13" r="3.8"/></g><circle cx="13" cy="3.5" r="1" fill="#333"/><circle cx="4" cy="14" r="1" fill="#333"/></pattern>'
       '<pattern id="gran" width="22" height="20" patternUnits="userSpaceOnUse"><rect width="22" height="20" fill="#efefef"/><path d="M3,3l5,5m0,-5l-5,5M14,12l5,5m0,-5l-5,5" stroke="#333"/></pattern>'
       '<pattern id="water" width="22" height="10" patternUnits="userSpaceOnUse"><path d="M1,3h9M12,8h9" stroke="#555"/></pattern></defs>')


@lru_cache(None)
def geo(n): return json.loads((GEO / f"{n}.json").read_text())


def smooth(p, closed=False):
    """Catmull-Rom → 貝茲曲線路徑"""
    n = len(p); g = (lambda i: p[i % n]) if closed else (lambda i: p[max(0, min(n - 1, i))]); d = f"M{R(p[0][0])},{R(p[0][1])}"
    for i in range(n if closed else n - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2); d += f"C{R(b[0] + (c[0] - a[0]) / 6)},{R(b[1] + (c[1] - a[1]) / 6)} {R(c[0] - (e[0] - b[0]) / 6)},{R(c[1] - (e[1] - b[1]) / 6)} {R(c[0])},{R(c[1])}"
    return d + ("Z" if closed else "")
def cur(*p, closed=False, fill="none", cls="", arrow=False, w=None): return path(smooth(p, closed), fill, cls, arrow, w)
def halo(x, y, t, c="n", size=16, anchor=None): return f'<text class="{c}" x="{R(x)}" y="{R(y)}" style="font-size:{size}px;paint-order:stroke;stroke:#fff;stroke-width:5px;stroke-linejoin:round{";text-anchor:" + anchor if anchor else ""}">{t}</text>'
_c = [0]
def clip(body, *shape):
    """shape：(x,y,w,h) 或路徑字串"""
    _c[0] += 1; i = f"c{_c[0]}"; s = f'<path d="{shape[0]}"/>' if isinstance(shape[0], str) else '<rect x="%s" y="%s" width="%s" height="%s"/>' % shape
    return f'<defs><clipPath id="{i}">{s}</clipPath></defs><g clip-path="url(#{i})">{body}</g>'
def fat(x1, y1, x2, y2, w=16, fill="#777", head=1.0):  # 粗箭頭
    L = math.dist((x1, y1), (x2, y2)); u = ((x2 - x1) / L, (y2 - y1) / L); v = (-u[1], u[0]); P = lambda a, b: (x1 + u[0] * a + v[0] * b, y1 + u[1] * a + v[1] * b); h = w * 1.1 * head
    return area(P(0, -w / 2), P(L - h, -w / 2), P(L - h, -w), P(L, 0), P(L - h, w), P(L - h, w / 2), P(0, w / 2), fill=fill)


def polyat(p, step):  # 沿折線等距取點與方向
    seg = [(a, b, math.dist(a, b)) for a, b in zip(p, p[1:])]; T = sum(s[2] for s in seg); n = max(1, round(T / step)); o = []
    for i in range(n):
        t = T * (i + .5) / n
        for a, b, L in seg:
            if t <= L: o.append((a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))); break
            t -= L
    return o
def sample(p, k=14):
    o = []; g = lambda i: p[max(0, min(len(p) - 1, i))]
    for i in range(len(p) - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2); B1 = [b[j] + (c[j] - a[j]) / 6 for j in (0, 1)]; B2 = [c[j] - (e[j] - b[j]) / 6 for j in (0, 1)]
        o += [tuple((1 - t) ** 3 * b[j] + 3 * (1 - t) ** 2 * t * B1[j] + 3 * (1 - t) * t * t * B2[j] + t ** 3 * c[j] for j in (0, 1)) for t in (q / k for q in range(k))]
    return o + [p[-1]]
def front(kind, p, step=24, r=7):
    """kind: cold／warm／stat。點由西往東排；冷鋒三角形在行進方向右側（東南），暖鋒半圓在左側（北），滯留鋒三角形朝南、半圓朝北"""
    q = sample(p); s = path("M" + "L".join(f"{R(x)},{R(y)}" for x, y in q), w=2.6)
    tri = f'<path d="M{-r},0L{r},0L0,{r * 1.5}Z" fill="#111"/>'; semi = f'<path d="M{-r},0A{r},{r} 0 0 1 {r},0Z" fill="#111"/>'
    for i, (x, y, a) in enumerate(polyat(q, step)): s += f'<g transform="translate({R(x)},{R(y)}) rotate({R(a)})">{tri if kind == "cold" or (kind == "stat" and i % 2) else semi}</g>'
    return s


def lcc(lon0=121, p1=20, p2=50, lat0=23.7):  # 蘭伯特圓錐投影；回傳 (lon,lat)→(度,度)，y 向下
    r = math.radians; a, b = r(p1), r(p2); n = math.log(math.cos(a) / math.cos(b)) / math.log(math.tan(math.pi / 4 + b / 2) / math.tan(math.pi / 4 + a / 2)); F = math.cos(a) * math.tan(math.pi / 4 + a / 2) ** n / n
    rho = lambda la: F / math.tan(math.pi / 4 + r(la) / 2) ** n; r0 = rho(lat0); K = 180 / math.pi
    return lambda lo, la: (K * rho(la) * math.sin(n * r(lo - lon0)), K * (rho(la) * math.cos(n * r(lo - lon0)) - r0))


def wx(W=320, H=250, tw=(.5, .7), k=9.5, iso=(), fronts=(), labels=(), typhoon=None, extra="", grid=True, size=20):
    """地面天氣圖。tw＝臺灣在圖框的比例位置；k＝每度像素；iso 每條 [比例座標…]，末項 "c" 表封閉；labels [(文字,fx,fy)]；fronts [(種類,[比例座標])]"""
    P = lcc(); X = lambda lo, la: (tw[0] * W + P(lo, la)[0] * k, tw[1] * H + P(lo, la)[1] * k); S = lambda p: [(a * W, b * H) for a, b in p]; s = f'<rect width="{W}" height="{H}" fill="#fff"/>'
    for ring in geo("asia"):
        q = [X(*c) for c in ring]
        if any(-60 < x < W + 60 and -60 < y < H + 60 for x, y in q) or k > 14: s += f'<path d="M{"L".join(f"{R(x)},{R(y)}" for x, y in q)}Z" fill="{LAND}" stroke="#666" stroke-width=".7"/>'
    if grid:
        for lo in range(60, 181, 10): s += line(*[X(lo, la) for la in range(-10, 76, 5)], cls="d g", w=.9)
        for la in range(-10, 76, 10): s += line(*[X(lo, la) for lo in range(60, 181, 5)], cls="d g", w=.9)
    for p in iso: s += path(smooth(S(p[:-1]), True), w=1.5) if p[-1] == "c" else path(smooth(S(p)), w=1.5)
    if typhoon: x, y = typhoon[0] * W, typhoon[1] * H; s += "".join(ell(R(x), R(y), r, r * .95) for r in typhoon[2]) + move(path("M0,-3.5a3.5,3.5 0 1 1 -.1,0ZM3.4,0q1,-6 -3,-9M-3.4,0q-1,6 3,9", w=1.6), R(x), R(y), 1.1)
    for kd, p in fronts: s += front(kd, S(p))
    s += "".join(halo(a * W, b * H, t, "t" if ord(t[0]) > 0x2E80 else "n", size) for t, a, b in labels) + (extra(X) if callable(extra) else extra)
    return clip(s, 0, 0, W, H) + rect(0, 0, W, H)


def taiwan(X, fill="#eee", skip=("金門縣", "連江縣"), w=.8, merge=False):
    return "".join(f'<path d="M{"L".join(f"{R(a)},{R(b)}" for a, b in (X(*c) for c in ring))}Z" fill="{fill}" stroke="#555" stroke-width="{w}"/>' for n, rr in geo("taiwan").items() if n not in skip for ring in rr if ring[0][0] < 122.2 and ring[0][1] < 25.6)
def flat(lon0, lat0, k): c = math.cos(math.radians(23.7)); return lambda lo, la: ((lo - lon0) * k * c, (lat0 - la) * k)   # 臺灣地圖用


MAJ = {**dict.fromkeys("AM YA SU ON BU AS AT EU".split(), "EU"), **dict.fromkeys("AF SO".split(), "AF"), **dict.fromkeys("AN SW SC SL JZ".split(), "AN"), **dict.fromkeys("SA AP ND".split(), "SA"), **dict.fromkeys("NZ GP EA".split(), "NZ"), **dict.fromkeys("CO RI PM".split(), "CO"), **dict.fromkeys("PS MA".split(), "PS"), **dict.fromkeys("NA OK".split(), "NA"), **dict.fromkeys("PA JF".split(), "PA"), "CA": "CA", "AR": "AR"}
def world(W=520, lon0=-150, la1=80, la0=-72):
    k = W / 360; Y = lambda la: (la1 - la) * k * 1.12; H = Y(la0); s = f'<rect width="{W}" height="{H:.0f}" fill="#fff"/>'
    for ring in geo("world"):
        q = [ring[0]]
        for a, b in ring[1:]: q.append([a + 360 * round((q[-1][0] - a) / 360), b])   # 跨換日線接續
        ring = q
        for o in (-360, 0, 360): s += f'<path d="M{"L".join(f"{R((a + o - lon0) * k)},{R(Y(b))}" for a, b in ring)}Z" fill="{LAND}" stroke="#777" stroke-width=".6"/>'
    for n, L in geo("plates").items():
        a, b = (MAJ.get(x, "IA") for x in n.split("-"))
        if a == b: continue
        for p in L:
            for o in (0, 360): s += f'<path d="M{"L".join(f"{R((u + o - lon0) * k)},{R(Y(v))}" for u, v in p)}" fill="none" stroke="#111" stroke-width="1.7" stroke-linejoin="round"/>'
    return clip(s, 0, 0, W, round(H)) + rect(0, 0, W, round(H)), (lambda lo, la: (((lo - lon0) % 360) * k, Y(la))), round(H)
