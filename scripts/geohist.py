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
    L = [(n, ring) for n, rr in sorted(geo("taiwan").items(), key=lambda q: q[0] in ("台北市", "嘉義市", "基隆市", "新竹市")) if n not in ("金門縣", "連江縣") for ring in rr if ring[0][0] < 122.2 and ring[0][1] < 25.6]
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
# ---- 地理題共用 ----
def climate(T, P, cap="", t0=-40, t1=40, W=230, H_=215, rain="降水量", avg=True):
    """氣候圖 (svg)：T 月均溫、P 月降水量；右軸每 10℃ 對應 50mm"""
    L, B = 40, 20 + H_; n = (t1 - t0) // 10; yT, yP = lambda v: B - (v - t0) / (t1 - t0) * H_, lambda v: B - v / (n * 50) * H_; u = W / 12
    s = "".join((line((L, yT(t0 + 10 * i)), (L + 4, yT(t0 + 10 * i))) + line((L + W, yT(t0 + 10 * i)), (L + W - 4, yT(t0 + 10 * i))) + tx(L - 5, R(yT(t0 + 10 * i)), str(t0 + 10 * i).replace("-", "−"), "n", 14, "end") + tx(L + W + 5, R(yT(t0 + 10 * i)), 50 * i, "n", 14, "start")) for i in range(n + 1))
    s += "".join(rect(R(L + u * i + 1.5), R(yP(p)), R(u - 3), R(p / (n * 50) * H_), "#aaa") if p > 0 else "" for i, p in enumerate(P)) + "".join(tx(R(L + u * (i + .5)), B + 13, i + 1, "n", 13) for i in range(12)) + tx(L + W + 12, B + 13, "月", "t", 13)
    q = [(L + u * (i + .5), yT(t)) for i, t in enumerate(T)]; s += path(smooth(q), w=2.2) + rect(L, 20, W, H_)
    s += tx(L - 34, 4, "氣溫(℃)", "t", 14, "start") + tx(L + W + 36, 4, rain + "(mm)", "t", 14, "end")
    if avg: a, b = sum(T) / 12, sum(P); s += halo(L + 8, 34, f"年均溫 {a:.1f}℃".replace("-", "−"), "t", 13, "start") + halo(L + W - 8, 34, f"年降水量 {b:,.0f}mm", "t", 13, "end")
    return s
TG = {n: g for g, L in enumerate((("台北市", "新北市", "基隆市", "宜蘭縣", "桃園市", "新竹縣", "新竹市"), ("苗栗縣", "台中市", "彰化縣", "南投縣", "雲林縣"), ("嘉義縣", "嘉義市", "台南市", "高雄市", "屏東縣", "澎湖縣"), ("花蓮縣", "台東縣"))) for n in L}
def twg(X, grp=TG, gray=("#dcdcdc", "#f4f4f4", "#cccccc", "#ebebeb"), skip=("金門縣", "連江縣")):
    """臺灣分區圖：同組縣市不畫內界"""
    s = ""; ok = lambda q: q[0][0] < 122.2 and q[0][1] < 25.6
    for g in sorted(set(grp.values())):
        for w, c in ((2.6, "#444"), (.9, gray[g])):
            for n, rr in geo("taiwan").items():
                if grp.get(n) == g and n not in skip: s += "".join(ringp([X(*c_) for c_ in q], gray[g] if w < 1 else "none", w, c) for q in rr if ok(q))
    return s
def afmap(W, lo, la, body=None, borders=False, fill="#dcdcdc", hi={}, rivers=()):
    """非洲／西亞：W 寬；hi {國名: 色}"""
    k = W / (lo[1] - lo[0]); X = lambda a, b: ((a - lo[0]) * k, (la[1] - b) * k * 1.03); H = round(X(0, la[0])[1]); D = geo("hist"); s = f'<rect width="{W}" height="{H}" fill="#fff"/>'
    for w, c in ((2, "#444"), (.4, fill)): s += "".join(ringp([X(*p) for p in q], fill, w, c) for q in D["africa"] + (D["west"] if la[1] > 38 or lo[1] > 58 else []))
    s += "".join(ringp([X(*p) for p in q], "#fff", .9) for q in D["caspian"])
    if borders or hi:
        for n, rr in D["cty"].items():
            if borders or n in hi: s += "".join(ringp([X(*p) for p in q], hi.get(n, "none"), .8, "#777") for q in rr)
    s += riv(X, rivers) + (body(X) if body else ""); return clip(s, 0, 0, W, H) + rect(0, 0, W, H), X, H
def popyr(L, R_, W=230, h=8, k=None):
    """人口金字塔：由下(0歲)往上每 5 歲一組"""
    m = max(L + R_); k = (W / 2 - 14) / m; n = len(L); B = n * h + 10; s = ""
    for i, (a, b) in enumerate(zip(L, R_)): y = B - (i + 1) * h; s += rect(R(W / 2 - 13 - a * k), y, R(a * k), h - 1.5, "#8c8c8c", 0, "th") + rect(W / 2 + 13, y, R(b * k), h - 1.5, "#cfcfcf", 0, "th") + (tx(W / 2, y + h / 2, i * 5, "n", 11) if i % 2 == 0 else "")
    return s + line((0, B), (W, B)) + tx(W / 2 - 60, -6, "男", "t", 14) + tx(W / 2 + 60, -6, "女", "t", 14) + tx(W / 2, -6, "年齡", "t", 12), B
def contour(rings, labs, box=None, shade=None):
    """等高線：rings [點列…]（外→內）；labs [(x,y,文字)]；shade 各層灰階"""
    s = "".join(cur(*q, closed=True, fill=(shade[i] if shade else "none")) for i, q in enumerate(rings)) + "".join(halo(x, y, t, "n", 15) for x, y, t in labs)
    return s + (rect(*box) if box else "")
def blob(cx, cy, rx, ry, wob, seed=1, n=12):
    import random; g = random.Random(seed); w = [1 + g.uniform(-wob, wob) for _ in range(n)]
    return lambda k, dx=0, dy=0: [(cx + dx + rx * k * w[i] * math.cos(2 * math.pi * i / n), cy + dy + ry * k * w[i] * math.sin(2 * math.pi * i / n)) for i in range(n)]
