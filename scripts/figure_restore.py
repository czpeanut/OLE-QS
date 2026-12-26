#!/usr/bin/env python3
"""線稿類附圖自動精修：去邊緣殘渣、純白底、放大 3 倍重新銳化筆畫（接近印刷線稿）。灰階填色保留。
restore(BGR) → (BGR, 說明 dict)；照片與漫畫不適用（由呼叫端以 mid／sat 篩掉）。
"""
import cv2
import numpy as np


def flatten_bg(g):
    """除以局部背景亮度 → 均勻白底（掃描、翻拍的灰底與陰影）。大面積灰色填色（圖餅、地圖）不能這樣做，由 bg 判斷。"""
    k = max(31, (min(g.shape) // 4) | 1)
    bg = cv2.medianBlur(cv2.dilate(g, np.ones((7, 7), np.uint8)), min(k, 255))
    return np.clip(g.astype(np.float32) / np.maximum(bg, 1) * 255, 0, 255).astype(np.uint8)


def drop_edge_debris(g, thr):
    """貼著上下左右邊的小碎塊（鄰題文字殘筆、括號、單側線）塗白；主圖（最大塊與其鄰近）不動。"""
    h, w = g.shape
    ink = (g < thr).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(ink, np.ones((3, 3), np.uint8)), connectivity=8)
    if n <= 2:
        return g, 0
    big = 1 + int(np.argmax(st[1:, 2] * st[1:, 3]))
    out, k = g.copy(), 0
    for i in range(1, n):
        x, y, cw, ch, _a = st[i]
        if i == big:
            continue
        touch = (y <= 1) + (y + ch >= h - 1) + (x <= 1) + (x + cw >= w - 1)
        flat = (ch <= 5 and cw > .2 * w) or (cw <= 5 and ch > .2 * h)
        if touch and (flat or (cw * ch < .012 * w * h and min(cw, ch) < 26)):
            out[lab == i] = 255
            k += 1
    return out, k


def is_lineart(g, bg):
    """純線稿：幾乎沒有灰色填色或細網點（膨脹後仍存在的中間灰很少）。"""
    soft = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    return float((soft < bg - 12).mean()) < .012


def restore(c, scale=3):
    """純線稿：去殘渣＋白底＋銳化放大；其他（灰階、彩色、照片）：只去殘渣與裁白邊，內容像素不動。"""
    g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY)
    hist = np.bincount(g.ravel(), minlength=256)
    bg = int(np.argmax(np.convolve(hist, np.ones(5), "same")[128:]) + 128)
    color = float((cv2.cvtColor(c, cv2.COLOR_BGR2HSV)[:, :, 1] > 40).mean()) > .004
    cg, k = drop_edge_debris(g, 150)
    mode = "line" if not color and is_lineart(flatten_bg(cg) if bg < 246 else cg, 253 if bg < 246 else bg) else "keep"
    info = {"debris": k, "mode": mode}
    if mode == "keep":
        o = c.copy(); o[(cg == 255) & (g != 255)] = 255
        if bg >= 246:
            o[(o.min(axis=2) > 247)] = 255
        return o, info
    if bg < 246:
        cg = flatten_bg(cg)
    G = cv2.resize(cv2.copyMakeBorder(cg, 6, 6, 6, 6, cv2.BORDER_CONSTANT, value=255), None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    G = cv2.GaussianBlur(cv2.bilateralFilter(G, 0, 30, scale * .9), (0, 0), scale * .42).astype(np.float32)
    o = (255 / (1 + np.exp(-(G - 165) / 12))).astype(np.uint8)
    o[o > 240] = 255
    ys, xs = np.where(o < 200)
    if len(xs):
        p = 5 * scale
        o = o[max(0, ys.min() - p):ys.max() + p, max(0, xs.min() - p):xs.max() + p]
    return cv2.cvtColor(o, cv2.COLOR_GRAY2BGR), info
