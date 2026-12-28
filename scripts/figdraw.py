"""題庫附圖向量重畫工具：統一線寬、字型、標籤位置。用法：
    f = Fig(A=(0,0), B=(4,0), C=(1,3))       # 數學座標（y 向上），自動縮放
    f.seg("AB BC CA"); f.names(); f.right("A","D","B"); f.save(名稱)
輸出 SVG 由 render() 轉 PNG（3 倍解析度、白底）。
"""
import json, math, subprocess, tempfile
from pathlib import Path

CSS = ('.l{stroke:#111;stroke-width:1.6;fill:none;stroke-linecap:round;stroke-linejoin:round}.d{stroke-dasharray:5 4}.th{stroke-width:1.1}.b{stroke-width:2.4}.g{stroke:#bbb;stroke-width:.8}'
       '.v{font:italic 19px "Liberation Serif",serif}.n{font:18px "Liberation Serif",serif}.t{font:17px "WenQuanYi Zen Hei",sans-serif}text{text-anchor:middle;dominant-baseline:central}')
HATCH = '<pattern id="h" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0,0V6" stroke="#111" stroke-width="1.4"/></pattern>'
OUT = Path(__file__).resolve().parent.parent / "out/redraw"


class Fig:
    def __init__(s, size=230, **pts):
        s.p, s.size, s.items, s.lab = dict(pts), size, [], {}

    def __getitem__(s, k):
        return s.p[k] if isinstance(k, str) else k

    def pt(s, **k): s.p.update(k); return s
    def mix(s, a, b, t): a, b = s[a], s[b]; return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    def foot(s, p, a, b):
        p, a, b = s[p], s[a], s[b]; dx, dy = b[0] - a[0], b[1] - a[1]; t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy); return (a[0] + t * dx, a[1] + t * dy)
    def meet(s, a, b, c, d):
        a, b, c, d = s[a], s[b], s[c], s[d]; r = (b[0] - a[0], b[1] - a[1]); q = (d[0] - c[0], d[1] - c[1])
        k = ((c[0] - a[0]) * q[1] - (c[1] - a[1]) * q[0]) / (r[0] * q[1] - r[1] * q[0]); return (a[0] + k * r[0], a[1] + k * r[1])

    def seg(s, names, cls="", arrow=0):
        for w in (names.split() if isinstance(names, str) else [names]):
            s.items.append(("path", [s[c] for c in w], cls, arrow))
        return s
    def line(s, *pts, cls="", arrow=0): s.items.append(("path", [s[c] for c in pts], cls, arrow)); return s
    def fill(s, w, color="#e3e3e3"): s.items.insert(0, ("fill", [s[c] for c in w], color)); return s
    def circle(s, c, r, cls="", fill="none"): s.items.append(("circ", s[c], r, cls, fill)); return s
    def dot(s, *ks, r=3): [s.items.append(("dot", s[k], r, "#111")) for k in ks]; return s
    def open(s, *ks, r=3.6): [s.items.append(("dot", s[k], r, "#fff")) for k in ks]; return s
    def right(s, a, v, b, r=9): s.items.append(("right", s[a], s[v], s[b], r)); return s
    def ang(s, a, v, b, t="", r=20, k=1, d=None): s.items.append(("ang", s[a], s[v], s[b], r, t, k, d)); return s
    def tick(s, w, n=1): [s.items.append(("tick", s[x[0]], s[x[1]], n)) for x in w.split()]; return s
    def text(s, p, t, dx=0, dy=0, c=None): s.items.append(("text", s[p], str(t), dx, dy, c)); return s
    def mid(s, w, t, off=0, side=0, c=None):  # side 0：自動放到圖形外側
        s.items.append(("mid", s[w[0]], s[w[1]], str(t), (off or (14 if len(str(t)) < 2 else 16 + 2 * max(0, len(str(t)) - 2))), side, c)); return s
    def arc(s, c, r, a0, a1, cls=""):
        c = s[c]; n = max(8, int(abs(a1 - a0) / 5)); s.items.append(("path", [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)], cls + " arc", 0)); return s
    def cross(s, p, r): p = s[p]; [s.items.append(("path", [(p[0] - dx * r, p[1] - dy * r), (p[0] + dx * r, p[1] + dy * r)], "th arc", 0)) for dx, dy in ((1, .35), (.35, 1))]; return s
    def brace(s, w, t, off=16, side=1): s.items.append(("brace", s[w[0]], s[w[1]], str(t), off * side)); return s
    def names(s, ks=None, **over):
        for k in (ks or [k for k in s.p if len(k) == 1]): s.lab[k] = over.get(k)
        return s

    def axes(s, x0, x1, y0, y1, ticks=(), O=True):
        s.items += [("path", [(x0, 0), (x1, 0)], "", 1), ("path", [(0, y0), (0, y1)], "", 1), ("text", (x1, 0), "x", 9, 0, "v"), ("text", (0, y1), "y", 0, -10, "v")]
        if O: s.text((0, 0), "O", -10, 11, "v")
        for t in ticks: s.items += [("tk", (t, 0), 0), ("text", (t, 0), str(t), 0, 14, "n")]
        return s

    def numline(s, x0, x1, marks, ray=None):
        """數線：marks {位置: 文字}；ray (起點, 終點或 None→箭頭方向, 起點實心?, 終點實心?)"""
        s.items.append(("path", [(x0, 0), (x1, 0)], "", 1))
        for x, t in marks.items(): s.items += [("tk", (x, 0), 0), ("text", (x, 0), str(t), 0, 17, None)]
        if ray:
            a, b, fa, fb = ray; e = b if b not in (None, "L", "R") else (x1 - .35 * (x1 - x0) / 10 if b == "R" else x0)
            s.items += [("upray", a, e, b in ("L", "R"))]; s.items.append(("dot", (a, 0), 3.6, "#111" if fa else "#fff"))
            if b not in ("L", "R"): s.items.append(("dot", (b, 0), 3.6, "#111" if fb else "#fff"))
        return s

    def svg(s):
        pts = list(s.p.values())
        for it in s.items:
            if it[0] in ("path", "fill"): pts += it[1]
            elif it[0] == "circ": (x, y), r = it[1], it[2]; pts += [(x - r, y - r), (x + r, y + r)]
            elif it[0] in ("dot", "text", "tk"): pts.append(it[1])
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        W, H = max(xs) - min(xs), max(ys) - min(ys); k = s.size / max(W, H, 1e-9); m = 80
        T = lambda p: (round((p[0] - min(xs)) * k + m, 1), round((max(ys) - p[1]) * k + m, 1))
        q = [T(p) for p in s.p.values()] or [(0, 0)]; cen = (sum(x for x, _ in q) / len(q), sum(y for _, y in q) / len(q))
        dn = 24 if any(i[0] == "bar" for i in s.items) else 0; up = 26 if any(i[0] == "upray" for i in s.items) else 0
        o, tx = [], []
        esc = lambda t: t.replace("&", "&amp;").replace("<", "&lt;")

        def txt(x, y, t, c=None):
            import re
            if m2 := re.fullmatch(r"([A-Za-z])_(\w+)", t): tx.append(f'<text class="v" x="{x:.1f}" y="{y:.1f}">{m2[1]}<tspan font-size="13" font-style="normal" dy="5">{m2[2]}</tspan></text>'); return
            c = c or ("t" if any(ord(ch) > 0x2E80 for ch in t) else "v" if t.isalpha() and len(t) < 3 else "n")
            if c == "n" and any(ch.isalpha() for ch in t):
                b = "".join(f'<tspan font-style="italic">{esc(ch)}</tspan>' if ch.isalpha() and ord(ch) < 128 else esc(ch) for ch in t)
            else: b = esc(t)
            tx.append(f'<text class="{c}" x="{x:.1f}" y="{y:.1f}">{b}</text>')
        for it in s.items:
            K = it[0]
            if K == "path":
                q = [T(p) for p in it[1]]; o.append(f'<path class="l {it[2]}" d="M{"L".join(f"{x},{y}" for x, y in q)}"' + (' marker-end="url(#a)"' if it[3] else "") + (' marker-start="url(#b)"' if it[3] == 2 else "") + "/>")
            elif K == "fill": o.append(f'<path fill="{it[2]}" d="M{"L".join("%s,%s" % T(p) for p in it[1])}Z"/>')
            elif K == "circ": x, y = T(it[1]); o.append(f'<circle class="l {it[3]}" cx="{x}" cy="{y}" r="{it[2] * k:.1f}" style="fill:{it[4]}"/>')
            elif K == "dot": x, y = T(it[1]); o.append(f'<circle cx="{x}" cy="{y}" r="{it[2]}" fill="{it[3]}" stroke="#111" stroke-width="1.5"/>')
            elif K == "bar": x, y = T(it[1]); o.append(f'<path class="l th" d="M{x - 6},{y + it[2]}H{x + 6}"/>')
            elif K == "tk": x, y = T(it[1]); o.append(f'<path class="l" d="M{x},{y - 4}V{y + 4}"/>')
            elif K == "upray":
                a, b = T((it[1], 0)), T((it[2], 0)); o.append(f'<path class="l b" d="M{a[0]},{a[1] - 4}V{a[1] - 20}H{b[0]}' + ("" if it[3] else f"V{b[1] - 4}") + '"/>')
            elif K in ("right", "ang"):
                a, v, b = map(T, it[1:4]); u = lambda p: ((p[0] - v[0]) / math.dist(p, v), (p[1] - v[1]) / math.dist(p, v)); p, q = u(a), u(b)
                if K == "right": r = it[4]; o.append(f'<path class="l th" d="M{v[0] + p[0] * r:.1f},{v[1] + p[1] * r:.1f}l{q[0] * r:.1f},{q[1] * r:.1f}l{-p[0] * r:.1f},{-p[1] * r:.1f}"/>')
                else:
                    r, t, n, dd = it[4:]; sw = 1 if p[0] * q[1] - p[1] * q[0] > 0 else 0
                    for j in range(n): R = r + 4 * j; o.append(f'<path class="l th" d="M{v[0] + p[0] * R:.1f},{v[1] + p[1] * R:.1f}A{R},{R} 0 0 {sw} {v[0] + q[0] * R:.1f},{v[1] + q[1] * R:.1f}"/>')
                    if t:
                        c = (p[0] + q[0], p[1] + q[1]); L = math.hypot(*c) or 1; D = dd or r + 9 + 4 * len(t); txt(v[0] + c[0] / L * D, v[1] + c[1] / L * D, t)
            elif K == "tick":
                a, b = T(it[1]), T(it[2]); L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                for j in range(it[3]): e = (j - (it[3] - 1) / 2) * 5; x, y = c[0] + d[0] * e, c[1] + d[1] * e; o.append(f'<path class="l th" d="M{x - d[1] * 5:.1f},{y + d[0] * 5:.1f}L{x + d[1] * 5:.1f},{y - d[0] * 5:.1f}"/>')
            elif K == "brace":
                a, b = T(it[1]), T(it[2]); L = math.dist(a, b); nx, ny = (b[1] - a[1]) / L * it[4], -(b[0] - a[0]) / L * it[4]; tw = (9 * len(it[3]) + 10) / 2; c = (a[0] + b[0]) / 2 + nx, (a[1] + b[1]) / 2 + ny; h = tw if abs(b[0] - a[0]) > abs(b[1] - a[1]) else 13; ux, uy = (b[0] - a[0]) / L * h, (b[1] - a[1]) / L * h
                f = .55; o.append(f'<path class="l th" d="M{a[0] + nx * .15:.1f},{a[1] + ny * .15:.1f}Q{a[0] + nx * f + ux * .5:.1f},{a[1] + ny * f * 1.7 + uy * .5:.1f} {c[0] - ux:.1f},{c[1] - uy:.1f}M{b[0] + nx * .15:.1f},{b[1] + ny * .15:.1f}Q{b[0] + nx * f - ux * .5:.1f},{b[1] + ny * f * 1.7 - uy * .5:.1f} {c[0] + ux:.1f},{c[1] + uy:.1f}"/>'); txt(c[0], c[1], it[3])
            elif K == "text": x, y = T(it[1]); txt(x + it[3], y + it[4], it[2], it[5])
            elif K == "mid":
                a, b = T(it[1]), T(it[2]); L = math.dist(a, b); nx, ny = (b[1] - a[1]) / L, -(b[0] - a[0]) / L; sd = it[5] or (1 if nx * ((a[0] + b[0]) / 2 - cen[0]) + ny * ((a[1] + b[1]) / 2 - cen[1]) >= 0 else -1); e = it[4] * (1 - .25 * abs(ny)) * sd; txt((a[0] + b[0]) / 2 + nx * e, (a[1] + b[1]) / 2 + ny * e, it[3], it[6])
        # 頂點名稱：放在最大的空角方向（避開所有連到該點的線）
        sg = [(T(it[1][i]), T(it[1][i + 1])) for it in s.items if it[0] == "path" and "arc" not in it[2] for i in range(len(it[1]) - 1)]
        for n, ov in s.lab.items():
            x, y = T(s.p[n])
            if ov: txt(x + ov[0], y + ov[1], n, "v"); continue
            A = []
            for a, b in sg:
                L = math.dist(a, b)
                if L < 1 or abs((b[0] - a[0]) * (a[1] - y) - (a[0] - x) * (b[1] - a[1])) / L > 1.2: continue
                if not (min(a[0], b[0]) - 1 <= x <= max(a[0], b[0]) + 1 and min(a[1], b[1]) - 1 <= y <= max(a[1], b[1]) + 1): continue
                A += [math.atan2(q[1] - y, q[0] - x) for q in (a, b) if math.dist(q, (x, y)) > 2]
            A = sorted(A); A = [v for i, v in enumerate(A) if not i or v - A[i - 1] > .03]
            if len(A) > 1 and A[0] + 2 * math.pi - A[-1] < .03: A.pop()
            if not A: th = -math.pi / 2
            else: g, th = max(((A[(i + 1) % len(A)] - A[i]) % (2 * math.pi) or 2 * math.pi, A[i]) for i in range(len(A))); th += g / 2
            txt(x + math.cos(th) * 14, y + math.sin(th) * 13, n, "v")
        w, h = W * k + 2 * m, H * k + 2 * m + up + dn
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" viewBox="0 {-up} {w:.0f} {h:.0f}"><style>{CSS}</style><defs>{HATCH}<marker id="a" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0L10,4L0,8z" fill="#111"/></marker>'
                f'<marker id="b" markerWidth="10" markerHeight="8" refX="1" refY="4" orient="auto"><path d="M10,0L0,4L10,8z" fill="#111"/></marker></defs>{"".join(o)}{"".join(tx)}</svg>')

    def save(s, file): save_svg(file, s.svg())


def save_svg(file, svg):
    p = OUT / "svg" / (file[:-4] + ".svg"); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(svg, encoding="utf-8")


def chart(file, xs, vals, ymax, ystep, xl, yl, kind="hist", labels=None, unit=30, H=190, cut=True, torn=None, skip=0):
    """次數分配直方圖／折線圖。xs 組界（折線圖的點在組中點）；torn=(由第幾根, 高度) 以上破損"""
    L, T0 = 52, 30; X = lambda i: L + 24 + i * unit; Y = lambda v: T0 + H - v / ymax * H; W = X(len(xs) - 1) + 24; o = []
    for v in range(ystep, ymax + 1, ystep): o.append(f'<path class="l" style="stroke:#bbb;stroke-width:.8" d="M{L},{Y(v)}H{W}"/><text class="n" style="font-size:15px" x="{L - 17}" y="{Y(v)}">{v}</text>')
    if kind == "line": o += [f'<path class="l" style="stroke:#bbb;stroke-width:.8" d="M{X(i)},{T0}V{Y(0)}"/>' for i in range(len(xs))]
    if kind == "hist": o += [f'<path class="l" style="fill:#e3e3e3" d="M{X(i)},{Y(0)}V{Y(v)}H{X(i + 1)}V{Y(0)}Z"/>' for i, v in enumerate(vals)]
    else:
        P = [(X(i) + unit / 2, Y(v)) for i, v in enumerate(vals)]; o.append(f'<path class="l" d="M{"L".join(f"{x},{y}" for x, y in P)}"/>'); o += [f'<circle cx="{x}" cy="{y}" r="3.2" fill="#111"/>' for x, y in P]
    for i, t in enumerate(labels or []):
        if t != "": o.append(f'<text class="n" style="font-size:15px;paint-order:stroke;stroke:#fff;stroke-width:4px" x="{X(i) + unit / 2 + (kind == "line") * (0 if i and vals[i] > max(vals[i - 1:i] + vals[i + 1:i + 2]) else -13 if i + 1 < len(vals) and vals[i + 1] > vals[i] else 13)}" y="{Y(vals[i]) - 11}">{t}</text>')
    if torn:
        i, h = torn; x0, x1 = X(i) - 6, W + 6; n = 12; z = [(x0 + (x1 - x0) * j / n, Y(h) + (-7 if j % 2 else 5)) for j in range(n + 1)]; o.append(f'<path fill="#fff" d="M{x0},{T0 - 12}L{"L".join(f"{x:.1f},{y:.1f}" for x, y in z)}L{x1},{T0 - 12}Z"/><path class="l th" d="M{x0},{T0 - 12}L{"L".join(f"{x:.1f},{y:.1f}" for x, y in z)}"/>')
    z = f'H{L + 6}l3,-6l5,12l3,-6' if cut else ""; o.append(f'<path class="l" d="M{L},{T0 - 8}V{Y(0)}{z}H{W + 4}"/><text class="n" style="font-size:15px" x="{L - 12}" y="{Y(0)}">0</text>')
    o += [f'<text class="n" style="font-size:15px" x="{X(i)}" y="{Y(0) + 15}">{x}</text>' for i, x in enumerate(xs) if not (skip and i % skip)]
    o.append(f'<text class="t" style="font-size:15px;text-anchor:start" x="6" y="9">{yl}</text><text class="t" style="font-size:15px;text-anchor:end" x="{W + 4}" y="{Y(0) + 36}">{xl}</text>')
    save_svg(file, f'<svg xmlns="http://www.w3.org/2000/svg" width="{W + 20}" height="{Y(0) + 50}"><style>{CSS}</style>{"".join(o)}</svg>')


def pie(file, parts, r=105, start=0, out=()):
    """圓形圖：parts [(名稱, 百分比, 顯示文字)]，自 12 點鐘順時針"""
    c, a, tot = r + 40, start, sum(p[1] for p in parts); o = [f'<circle class="l" cx="{c}" cy="{c}" r="{r}"/>']
    for n, v, t in parts:
        q = math.radians(a - 90); o.append(f'<path class="l" d="M{c},{c}L{c + r * math.cos(q):.1f},{c + r * math.sin(q):.1f}"/>'); m = math.radians(a + v / tot * 180 - 90); a += v / tot * 360
        rr = r + 24 if v / tot < .08 else r * .64; x, y = c + rr * math.cos(m), c + rr * math.sin(m); o.append(f'<text class="t" style="font-size:16px" x="{x:.1f}" y="{y - (9 if t else 0):.1f}">{n}</text>' + (f'<text class="n" style="font-size:16px" x="{x:.1f}" y="{y + 10:.1f}">{t}</text>' if t else ""))
    save_svg(file, f'<svg xmlns="http://www.w3.org/2000/svg" width="{2 * c}" height="{2 * c}"><style>{CSS}</style>{"".join(o)}</svg>')


def render(files):
    """SVG → 3 倍 PNG，裁掉多餘白邊（留 10px）。"""
    js = ("const {chromium}=require('playwright'),fs=require('fs');(async()=>{const J=JSON.parse(fs.readFileSync(process.argv[2]));const b=await chromium.launch();const p=await b.newPage({viewport:{width:1400,height:1000},deviceScaleFactor:3});"
          "for(const [i,o] of J){await p.setContent('<body style=\"margin:0;background:#fff\">'+fs.readFileSync(i,'utf8'));await p.locator('svg').first().screenshot({path:o})}await b.close()})()")
    J = []
    for f in files:
        o = OUT / "png" / f; o.parent.mkdir(parents=True, exist_ok=True); J.append([str(OUT / "svg" / (f[:-4] + ".svg")), str(o)])
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "r.js").write_text(js); (Path(t) / "j.json").write_text(json.dumps(J)); subprocess.run(["node", f"{t}/r.js", f"{t}/j.json"], check=True, timeout=300)
    import numpy as np
    from PIL import Image
    for _, o in J:
        im = Image.open(o).convert("RGB"); a = np.asarray(im).min(axis=2) < 245; ys, xs = np.where(a)
        if len(xs): im = im.crop((max(0, xs.min() - 30), max(0, ys.min() - 30), min(im.width, xs.max() + 31), min(im.height, ys.max() + 31)))
        im.save(o, optimize=True, dpi=(363, 363))   # 每單位 3 px、印成 0.21 mm：字級約 9.6 pt；網站依此換算印刷大小


def raw(file, w, h, body): save_svg(file, f'<svg xmlns="http://www.w3.org/2000/svg" width="{w + 160}" height="{h + 120}" viewBox="-80 -60 {w + 160} {h + 120}"><style>{CSS}</style><defs>{HATCH}<marker id="a" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0L10,4L0,8z" fill="#111"/></marker></defs>{body}</svg>')


def tx(x, y, t, c="t", size=None, anchor=None): return f'<text class="{c}" x="{x}" y="{y}" style="{f"font-size:{size}px;" if size else ""}{f"text-anchor:{anchor}" if anchor else ""}">{t}</text>'


def plot(file, xl, vals, y0, y1, step, xt, yt, unit=34, H=180, labels=None, grid=True, dots=True, x0=0, every=1, ylab=None):
    """折線圖（點在刻度上）。xl 刻度文字；y0>0 時縱軸加省略記號；labels {第幾點: (文字, dx, dy)}"""
    L, T0 = 52, 32; b = 18 if y0 else 0; X = lambda i: L + x0 + i * unit; Y = lambda v: T0 + H - (v - y0) / (y1 - y0) * H; W = X(len(xl) - 1) + 16; B = T0 + H + b; o = []
    n = round((y1 - y0) / step)
    for j in range(n + 1):
        v = y0 + j * step; o.append(f'<path class="l g" d="M{L},{Y(v):.1f}H{W}"/>' + tx(L - 7, round(Y(v), 1), f"{v:g}", "n", 15, "end"))
    if grid: o += [f'<path class="l g" d="M{X(i):.1f},{T0}V{B}"/>' for i in range(0, len(xl), every)]
    ax = f'V{B - 14}l-4,3l8,4l-4,3V{B}' if y0 else f"V{B}"; o.append(f'<path class="l" d="M{L},{T0 - 8}{ax}H{W + 4}"/>')
    if y0: o.append(tx(L - 7, B, "0", "n", 15, "end"))
    P = [(X(i), Y(v)) for i, v in enumerate(vals) if v is not None]; o.append('<path class="l" d="M' + "L".join(f"{x:.1f},{y:.1f}" for x, y in P) + '"/>')
    if dots: o += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="#111"/>' for x, y in P]
    o += [tx(round(X(i), 1), B + 15, t, "t" if any(ord(c) > 0x2E80 for c in str(t)) else "n", 15) for i, t in enumerate(xl) if t != "" and i % every == 0]
    for i, (t, dx, dy) in (labels or {}).items(): o.append(f'<text class="n" style="font-size:15px;paint-order:stroke;stroke:#fff;stroke-width:4px" x="{X(i) + dx:.1f}" y="{Y(vals[i]) + dy:.1f}">{t}</text>')
    raw(file, W + 24, B + 48, "".join(o) + tx(4, 10, yt, "t", 15, "start") + tx(W + 8, B + 36, xt, "t", 15, "end"))


def iso(file, H, arrows=None, s=1.0, front="前面"):
    """積木立體圖。H[r][c] 高度，r=0 為最前排、c=0 為最左；左下面＝前面。arrows 另給 [(文字, 'F'|'R'|'B')]"""
    ax, ay, bx, by, u = 27 * s, 14 * s, 31 * s, -12 * s, 34 * s; ox, oy = 130, 200; P = lambda c, r, z: (ox + c * ax + r * bx, oy + c * ay + r * by - z * u); o = []; R, C = len(H), max(map(len, H)); box = []
    def face(q, f): box.extend(q); o.append(f'<path class="l" style="fill:{f}" d="M{"L".join(f"{x:.1f},{y:.1f}" for x, y in q)}Z"/>')
    for r in range(R - 1, -1, -1):
        for c, h in enumerate(H[r]):
            for z in range(h):
                face([P(c, r, z), P(c + 1, r, z), P(c + 1, r, z + 1), P(c, r, z + 1)], "#fff"); face([P(c + 1, r, z), P(c + 1, r + 1, z), P(c + 1, r + 1, z + 1), P(c + 1, r, z + 1)], "#d4d4d4")
                if z == h - 1: face([P(c, r, h), P(c + 1, r, h), P(c + 1, r + 1, h), P(c, r + 1, h)], "#f4f4f4")
    ln = lambda p, q: o.append(f'<path class="l" marker-end="url(#a)" d="M{p[0]:.1f},{p[1]:.1f}L{q[0]:.1f},{q[1]:.1f}"/>')
    for t, d in (arrows or [(front, "F")]):
        if d == "F": e = P(C / 2 - .5, -.35, .2); q = (e[0] - 34 * s, e[1] + 13 * s); o.append(tx(q[0] - 24, q[1] + 6, t))
        if d == "R": e = P(C + .45, R / 2, .2); q = (e[0] + 34 * s, e[1] + 17 * s); o.append(tx(q[0] + 14, q[1] + 11, t))
        if d == "B": e = P(C / 2 + .5, R + .4, 1.2); q = (e[0] + 34 * s, e[1] - 13 * s); o.append(tx(q[0] + 22, q[1] - 6, t))
        ln(q, e)
    raw(file, 420, 330, "".join(o))


def balance(file, left, right, tilt=0):
    """天平：left/right 由下往上每層的字串（□○△）；tilt>0 左低、<0 右低"""
    o = []; d = 9 * tilt; cx, py = 190, 120
    def pan(x, y, rows):
        o.append(f'<path class="l" d="M{x - 78},{y - 12}Q{x - 76},{y} {x - 62},{y}H{x + 62}Q{x + 76},{y} {x + 78},{y - 12}M{x},{y}V{y + 24}"/>'); yy = y
        for k, row in enumerate(rows):
            for j, ch in enumerate(row):
                a = x + (j - (len(row) - 1) / 2) * 31; f = 'class="l" style="fill:#e3e3e3"'
                o.append(f'<rect {f} x="{a - 14}" y="{yy - 28}" width="28" height="27"/>' if ch == "□" else f'<circle {f} cx="{a}" cy="{yy - 15}" r="14"/>' if ch == "○" else f'<path {f} d="M{a - 15},{yy - 1}L{a},{yy - 29}L{a + 15},{yy - 1}Z"/>')
            yy -= 29
    pan(95, py - 24 + d, left); pan(285, py - 24 - d, right); o.append(f'<path class="l" d="M95,{py + d}L285,{py - d}"/><path class="l" style="fill:#e3e3e3" d="M{cx - 17},{py + 36}L{cx},{py}L{cx + 17},{py + 36}Z"/><circle cx="{cx}" cy="{py}" r="4.5" fill="#111"/>'); raw(file, 380, 170, "".join(o))
