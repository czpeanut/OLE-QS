#!/usr/bin/env python3
"""網點（影印的灰階）還原成平整灰色。只處理規則網點：小點密集、大小相近、最近鄰距離一致；稀疏或不規則的點（人口分布、砂粒）不動。
descreen(灰階圖) → (灰階圖 或 None, 說明)"""
import cv2, numpy as np
from scipy.spatial import cKDTree


def descreen(g):
    h, w = g.shape; ink = (g < 150).astype(np.uint8); n, lab, st, ce = cv2.connectedComponentsWithStats(ink, connectivity=4)
    a, bw, bh = st[1:, 4], st[1:, 2], st[1:, 3]; lim = max(9, h * w / 9000); c = np.where((a <= min(lim, 30)) & (np.maximum(bw, bh) <= 8))[0] + 1
    if len(c) < 150: return None, "點少"
    P = ce[c]; T = cKDTree(P); D, I = T.query(P, k=7); d1 = D[:, 1:5].mean(1)
    cv = D[:, 1:5].std(1) / np.maximum(d1, .1); ok = (d1 < 9) & (cv < .30); med = np.median(d1[ok]) if ok.any() else 0   # 間距一致
    if ok.sum() < 120 or med < 2: return None, "不規則"
    ok &= d1 < med * 1.8; frac = np.array([ok[i].mean() for i in I]); core = frac >= .5
    if core.sum() < 120: return None, "不成片"
    # 方格紙：點排成水平垂直格線（鄰點方向幾乎全在 0/90 度且線段連續）
    dv = P[I[core][:, 1:5]] - P[core][:, None]; ang = np.abs(np.degrees(np.arctan2(dv[..., 1], dv[..., 0]))) % 90
    long_ = ((bw > .25 * w) | (bh > .25 * h)).sum()
    if long_ > 14 and float(((ang < 8) | (ang > 82)).mean()) > .8: return None, "方格"
    M = np.zeros((h, w), np.uint8); q = np.round(P[core]).astype(int); M[q[:, 1], q[:, 0]] = 1; r = int(np.ceil(med * 1.15)) | 1
    M = cv2.morphologyEx(M, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))); M = cv2.dilate(M, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r)))
    # 相連成小團的網點也算；貼在數字旁基線上的點（小數點）保留
    clump = np.zeros(n, bool); clump[1:] = (np.maximum(bw, bh) <= min(7, med * 2)); small = np.zeros(n, bool); small[c] = True; small |= clump
    big = [i for i in range(1, n) if not small[i] and 8 <= st[i, 3] <= 45 and st[i, 2] <= 45]
    if big:
        Bx = st[big]
        for i in np.where(small)[0]:
            if i == 0: continue
            x, y, cw, ch, _ = st[i]; cy = y + ch / 2; base = np.abs(Bx[:, 1] + Bx[:, 3] - (y + ch)) <= 2
            if (base & (np.abs(Bx[:, 0] + Bx[:, 2] - x) <= 5)).any() and (base & (np.abs(Bx[:, 0] - x - cw) <= 6)).any(): small[i] = False
    dot = small[lab] & (M > 0); line = (ink > 0) & ~dot; M = (M > 0) & ~line; out = g.copy().astype(np.float32); out[dot & ~M] = 255
    lineD = cv2.dilate(line.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; nr, rl = cv2.connectedComponents(M.astype(np.uint8), connectivity=4); m = np.full((h, w), 255, np.float32)
    v = M & ~lineD; s = np.bincount(rl[v], g[v].astype(np.float64), nr); k = np.bincount(rl[v], minlength=nr); lv = np.where(k > 0, s / np.maximum(k, 1), 235); lv = np.clip(np.round(lv / 12) * 12, 156, 240)
    m = lv[rl].astype(np.float32); m[~M] = 255; out[M] = m[M]
    near = lineD & ~line; mm = cv2.erode(m, np.ones((3, 3), np.uint8)); out[near] = np.minimum(np.where(mm[near] < 250, mm[near], out[near]), np.maximum(g[near], 110))
    # 成片度：M 內與周邊剩下的小點要很少，填色區內不可破碎
    rest = small[lab] & ~dot; wide = cv2.dilate(M.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0; left = len(np.unique(lab[rest & wide])); done = len(np.unique(lab[dot]))
    ar = np.bincount(rl.ravel())[1:]; frag = int((ar < 40).sum()); keep = int(((a > 9) & (np.maximum(bw, bh) <= 14) & (np.maximum(bw, bh) > 7)).sum())
    if left > .08 * done: return None, '殘點多'
    return out.astype(np.uint8), dict(left=left, done=done, frag=frag, mid=keep, dots=int(core.sum()), gap=round(float(med), 2), area=round(float(M.mean()), 3))
