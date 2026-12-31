#!/usr/bin/env python3
"""粗糙附圖自動精修（保守版）：polish(BGR, dpi) → (BGR, dpi, 說明)。照片與彩圖不處理（回傳 None）。
只做：灰底轉白、離開文字與線條的孤立雜點清除、封閉且均勻的掃描麻點區換成平整灰、深色筆畫放大銳化。
保留：貼近墨水的點（小數點、度數）、成排的點線、淡色線、疏密不均的點（人口分布）、大顆的點（砂岩符號）。"""
import cv2, numpy as np
def nn(x, y):   # 每點到最近點的距離
    n = len(x); o = np.full(n, 1e9)
    for s in range(0, n, 800): d = np.hypot(x[s:s + 800, None] - x[None], y[s:s + 800, None] - y[None]); d[np.arange(d.shape[0]), np.arange(s, s + d.shape[0])] = 1e9; o[s:s + 800] = d.min(1)
    return o
def flatten(g):
    b = cv2.resize(g, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(cv2.dilate(b, np.ones((9, 9), "uint8")), (0, 0), 6); b = cv2.resize(b, (g.shape[1], g.shape[0])); return np.clip(g.astype("f") / np.maximum(b, 1) * 255, 0, 255).astype("uint8")
def polish(im, dpi=220, target=440):
    if float((cv2.cvtColor(im, cv2.COLOR_BGR2HSV)[:, :, 1] > 45).mean()) > .01: return None
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); u = dpi / 220; h0 = np.bincount(g.ravel(), minlength=256); bg = int(np.argmax(np.convolve(h0, np.ones(5), "same")[150:]) + 150); info = {"bg": bg}
    # 只有整張都是髒灰底（幾乎沒有純白、四邊也是灰、有顆粒雜訊）才轉白；圖中的灰色填色不能動
    ed = np.concatenate([g[:3].ravel(), g[-3:].ravel(), g[:, :3].ravel(), g[:, -3:].ravel()]); pap = np.abs(g.astype(int) - bg) < 14; hp = (g.astype("f") - cv2.GaussianBlur(g.astype("f"), (0, 0), 2))[pap]
    if bg < 246:
        if bg > 165 and float((g > 250).mean()) < .02 and abs(float(np.median(ed)) - bg) < 16 and hp.std() > 1.2 and pap.mean() > .45: g = flatten(g); info["flat"] = 1
        elif bg < 200: return None
    ink = (g < 150).astype("uint8"); H, W = g.shape; n, lb, st, ct = cv2.connectedComponentsWithStats(ink, connectivity=8); a = st[:, 4]; small = (a <= 10 * u * u) & (np.maximum(st[:, 2], st[:, 3]) <= 4.6 * u); small[0] = False; I = np.where(small)[0]; fill = None; q = g.copy(); big = (ink > 0) & ~small[lb]; wipe = np.zeros(g.shape, bool)
    if 0 < len(I) < 30000:
        x, y = ct[I, 0], ct[I, 1]; D = nn(x, y) / u; far = cv2.distanceTransform((~big).astype("uint8"), cv2.DIST_L2, 5)[y.astype(int), x.astype(int)] / u
        kill = set(I[(far > 11) & ((D > 12) | (a[I] <= 3 * u * u) & (D > 7))].tolist())
        # 封閉麻點區
        wall = cv2.morphologyEx(big.astype("uint8"), cv2.MORPH_CLOSE, np.ones((3, 3), "uint8")); m, rg, rs, _ = cv2.connectedComponentsWithStats((wall == 0).astype("uint8"), connectivity=4); ri = rg[y.astype(int), x.astype(int)]; fill = np.full(g.shape, 255, "uint8"); info["fill"] = 0
        for r in range(1, m):
            A = rs[r, 4]
            if A < 500 * u * u: continue
            J = ri == r; k = int(J.sum())
            if k < 25 or np.median(D[J]) > 6.2 or k * 45 * u * u < A: continue
            dot = np.zeros(g.shape, "f"); dot[y[J].astype(int), x[J].astype(int)] = 1; R = (rg == r); s = 9 * u; de = cv2.GaussianBlur(dot, (0, 0), s) / np.maximum(cv2.GaussianBlur(R.astype("f"), (0, 0), s), .05); v = de[R]; p10, p50, p90 = np.percentile(v, [10, 50, 90])
            if p10 < .45 * p50 or p90 > 1.9 * p50: continue
            lum = float(g[R].mean()); fill[cv2.dilate(R.astype("uint8"), np.ones((3, 3), "uint8")) > 0] = int(np.clip(round(lum / 8) * 8, 120, 240)); kill |= set(I[J].tolist()); wipe |= R; info["fill"] += 1
        kv = np.zeros(n, bool); kv[list(kill)] = True; kill_m = cv2.dilate(kv[lb].astype("uint8"), np.ones((3, 3), "uint8")) > 0; q[kill_m & ~big] = 255; q[wipe & ~cv2.dilate(big.astype("uint8"), np.ones((3, 3), "uint8")).astype(bool)] = 255; info["kill"] = len(kill)
    z = max(1, target / dpi); s = 1.1 * z * u; Q = cv2.resize(cv2.copyMakeBorder(q, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=255), None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC); Q = cv2.GaussianBlur(cv2.bilateralFilter(Q, 0, 30, 1.4 * s), (0, 0), .5 * s).astype("f")
    base = cv2.morphologyEx(np.clip(Q, 0, 255).astype("uint8"), cv2.MORPH_CLOSE, np.ones((int(9 * s) | 1,) * 2, "uint8")).astype("f"); base[base > 243] = 255; e = np.clip((base - Q) / np.maximum(base, 1), 0, 1); w = 1 / (1 + np.exp(-(e - .38) / .05)); near = cv2.dilate((w > .5).astype("uint8"), np.ones((int(3.2 * s) | 1,) * 2, "uint8")) > 0
    o = np.where(near, base * (1 - w) + np.minimum(Q, base) * .3 * w, Q); o[o > 243] = 255
    if fill is not None and (fill < 255).any(): F = cv2.resize(cv2.copyMakeBorder(fill, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=255), (o.shape[1], o.shape[0]), interpolation=cv2.INTER_LINEAR).astype("f"); o = np.minimum(o, F)
    # 保全：原本的深色筆畫不能消失
    o8 = np.clip(o, 0, 255).astype("uint8"); chk = cv2.resize(o8, (W + 8, H + 8), interpolation=cv2.INTER_AREA)[4:-4, 4:-4]; info["lost"] = round(float((big & (cv2.erode(chk, np.ones((3, 3), "uint8")) > 190)).sum()) / max(1, big.sum()), 4)
    return cv2.cvtColor(o8, cv2.COLOR_GRAY2BGR), round(dpi * z), info
