"""歷史／公民附圖共用：臺灣、中國、歐洲與西亞、世界、地球儀底圖。"""
from geodraw import *
def dpath(p): return "M" + "L".join(f"{R(x)},{R(y)}" for x, y in p)
def ringp(p, fill=LAND, w=.8, st="#555"): return f'<path d="{dpath(p)}Z" fill="{fill}" stroke="{st}" stroke-width="{w}" stroke-linejoin="round"/>'
def riv(X, names, w=1.3, c="#666"): return "".join(f'<path d="{dpath([X(*q) for q in l])}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>' for n in names for l in geo("hist")["riv"].get(n, []))
CNR = ("Huang", "Yellow", "Yangtze", "Xi")
def tag(x, y, t, size=19): return halo(x, y, t, "t", size)
def spot(X, lo, la, t, dx=13, dy=-10, size=19, r=3.6): x, y = X(lo, la); return dot(x, y, r) + tag(x + dx, y + dy, t, size)
def cring(x, y, t, r=15): return circ(x, y, r, "#fff") + tx(R(x), R(y), t, "t", 18)
def tw(W=250, H=350, k=88, lon0=119.35, lat0=25.55, fill="#dedede", border=True, body="", counties=False, frame=True):
    """臺灣地圖；回傳 (svg, X)。counties False 只畫外形"""
    X = flat(lon0, lat0, k); s = ""
    L = [(n, ring) for n, rr in geo("taiwan").items() if n not in ("金門縣", "連江縣") for ring in rr if ring[0][0] < 122.2 and ring[0][1] < 25.6]
    if counties: s = "".join(ringp([X(*c) for c in r_], fill(n) if callable(fill) else fill, .8, "#777") for n, r_ in L)
    else: s = "".join(ringp([X(*c) for c in r_], fill, 3.4, "#333") for n, r_ in L) + "".join(ringp([X(*c) for c in r_], fill, .9, fill) for n, r_ in L)
    return clip(s, 0, 0, W, H) + (rect(0, 0, W, H) if frame else ""), X
def cn(W=430, H=330, k=8.7, fill="#e4e4e4", rivers=True, prov=None, lon0=104, lat0=36.5, dx=-4, dy=6, frame=True, taiwan_=True, extra=None, coast=False):
    P = lcc(lon0, 25, 47, lat0); X = lambda lo, la: (W / 2 + dx + P(lo, la)[0] * k, H / 2 + dy + P(lo, la)[1] * k); s = ""; D = geo("hist")
    if coast: s += "".join(ringp([X(*c) for c in q], "#f3f3f3", .7, "#999") for q in geo("asia") if any(60 < a < 150 and 0 < b < 60 for a, b in q))
    if prov:
        for n, rr in D["prov"].items(): c, st = prov(n); s += "".join(ringp([X(*c_) for c_ in q], c, .8, st) for q in rr)
    if fill or not prov: s += "".join(ringp([X(*c) for c in q], fill if not prov else "none", 1.6, "#222") for q in D["china"])
    if taiwan_: s += "".join(ringp([X(*c) for c in q], "#fff", 1.4, "#222") for q in geo("asia") if 119 < q[0][0] < 122.5 and 21.5 < q[0][1] < 25.6 and len(q) > 8)
    if rivers: s += riv(X, CNR)
    if extra: s += extra(X)
    return clip(s, 0, 0, W, H) + (rect(0, 0, W, H) if frame else ""), X
def geomap(W, lo, la, fill=LAND, rivers=(), borders=False, extra=None, caspian=True, frame=True, sea="#fff"):
    """等距圓柱（以中緯度校正）。lo=(西,東) la=(南,北)；回傳 (svg, X, H)"""
    k = W / (lo[1] - lo[0]); c = math.cos(math.radians(sum(la) / 2)); X = lambda a, b: ((a - lo[0]) * k, (la[1] - b) * k / c); H = round(X(0, la[0])[1]); D = geo("hist"); s = f'<rect width="{W}" height="{H}" fill="{sea}"/>'
    if lo[1] <= 84: s += "".join(ringp([X(*p) for p in q], fill, .9) for q in D["west"])
    else:  # 兩份底圖相疊：先描邊、再填色蓋掉接縫
        for w_, c_ in ((1.8, "#555"), (0.1, fill)): s += "".join(ringp([X(*p) for p in q], fill, w_, c_) for q in geo("asia") + D["west"])
    if caspian: s += "".join(ringp([X(*p) for p in q], sea, .9) for q in D["caspian"])
    if borders: s += "".join(f'<path d="{dpath([X(*p) for p in q])}Z" fill="none" stroke="#333" stroke-width="1" stroke-dasharray="4 2.5"/>' for rr in D["eu"].values() for q in rr)
    s += riv(X, rivers)
    if extra: s += extra(X)
    return clip(s, 0, 0, W, H) + (rect(0, 0, W, H) if frame else ""), X, H
def wmap(W=520, lon0=-28, la=(-58, 78), extra=None, fill=LAND):
    k = W / 360; X = lambda a, b: (((a - lon0) % 360) * k, (la[1] - b) * k * 1.1); H = round(X(0, la[0])[1]); s = f'<rect width="{W}" height="{H}" fill="#fff"/>'
    for ring in geo("world"):
        q = [ring[0]]
        for a, b in ring[1:]: q.append([a + 360 * round((q[-1][0] - a) / 360), b])
        for o in (-360, 0, 360): s += ringp([((a + o - lon0) * k, X(0, b)[1]) for a, b in q], fill, .6, "#777")
    if extra: s += extra(X)
    return clip(s, 0, 0, W, H) + rect(0, 0, W, H), X, H
def globe(r=130, lon0=115, lat0=2, shade=(), dark="#555"):
    f0, c0, s0 = math.radians, math.cos(math.radians(lat0)), math.sin(math.radians(lat0))
    def P(lo, la):
        a, b = f0(lo - lon0), f0(la); x, y, z = math.cos(b) * math.sin(a), c0 * math.sin(b) - s0 * math.cos(b) * math.cos(a), s0 * math.sin(b) + c0 * math.cos(b) * math.cos(a)
        if z < 0: h = math.hypot(x, y) or 1; x, y = x / h, y / h
        return (r + 5 + r * x, r + 5 - r * y, z)
    s = circ(r + 5, r + 5, r, "#fff"); g = ""
    for lo in range(-180, 180, 30): g += "".join(line(*[P(lo, la)[:2] for la in range(-80, 81, 5) if P(lo, la)[2] > 0], cls="g") if any(P(lo, la)[2] > 0 for la in (0,)) else "" for _ in (0,))
    for la in range(-60, 61, 30):
        p = [P(lo, la)[:2] for lo in range(int(lon0) - 90, int(lon0) + 91, 5) if P(lo, la)[2] > 0]; g += line(*p, cls="g") if len(p) > 1 else ""
    for n, rr in geo("hist")["all"].items():
        for q in rr:
            t = [P(*c) for c in q]
            if any(z > 0 for *_, z in t): s += ringp([(x, y) for x, y, _ in t], dark if n in shade else LAND, .6, "#fff" if n in shade else "#888")
    return s + g + circ(r + 5, r + 5, r)
def card(lines, w=300, size=19, lh=30, pad=18, align="start", fill="#fff", rx=4): h = 2 * pad + lh * (len(lines) - 1) + size; return rect(0, 0, w, h, fill, rx) + "".join(tx(pad if align == "start" else w / 2, pad + size / 2 + i * lh, t, "t", size, align) for i, t in enumerate(lines)), h
