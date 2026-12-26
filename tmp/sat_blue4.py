# -*- coding: utf-8 -*-
"""BLUE_CT 线型增强图：左=原始配色+5 m 网格，右=V 通道 top-hat 线型增强+网格。
用法: python sat_blue4.py X0 X1 Y0 Y1 out.jpg [ppm]
"""
import sys, json
import cv2
import numpy as np

ROOT = r'F:/codexworkspace/longhua_school'
img = cv2.imread(ROOT + '/assets/refs/SAT-01.png')
j = json.load(open(ROOT + '/tmp/sat_h7.json'))
h = j['h7'] if isinstance(j, dict) and 'h7' in j else (j if isinstance(j, list) else j['h'])
Hm = np.array([[h[0], h[1], h[2]], [h[3], h[4], h[5]], [h[6], 0.0, 1.0]], dtype=np.float64)
Hi = np.linalg.inv(Hm)


def g2p(X, Y):
    X = np.asarray(X, dtype=np.float64)
    Y = np.asarray(Y, dtype=np.float64)
    den = Hi[2, 0] * X + Hi[2, 1] * Y + Hi[2, 2]
    return (Hi[0, 0] * X + Hi[0, 1] * Y + Hi[0, 2]) / den, (Hi[1, 0] * X + Hi[1, 1] * Y + Hi[1, 2]) / den


def main():
    X0, X1, Y0, Y1 = [float(v) for v in sys.argv[1:5]]
    out = sys.argv[5]
    ppm = float(sys.argv[6]) if len(sys.argv) > 6 else 24.0
    W = int(round((Y1 - Y0) * ppm))
    Hh = int(round((X1 - X0) * ppm))
    us = (np.arange(W) + 0.5) / ppm + Y0          # 水平 = Y
    vs = (np.arange(Hh) + 0.5) / ppm + X0         # 垂直 = X
    UU, VV = np.meshgrid(us, vs)
    mx, my = g2p(VV, UU)
    raw = cv2.remap(img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC,
                    borderMode=cv2.BORDER_REPLICATE)
    hsv = cv2.cvtColor(raw, cv2.COLOR_BGR2HSV)
    V = hsv[..., 2]
    S = hsv[..., 1]
    Hc = hsv[..., 0]
    blue = ((Hc >= 95) & (Hc <= 130) & (S >= 40) & (V >= 50)).astype(np.uint8)
    strict = ((Hc >= 95) & (Hc <= 130) & (S >= 85) & (V >= 60)).astype(np.uint8)
    th = cv2.morphologyEx(V, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    th = np.clip(th.astype(np.float32) * 5.0, 0, 255).astype(np.uint8)
    enh = cv2.cvtColor(th, cv2.COLOR_GRAY2BGR)
    enh[..., 0] = np.maximum(enh[..., 0], strict * 70)      # 饱和蓝面染成暗蓝
    enh[..., 1] = np.maximum(enh[..., 1], blue * 25)
    M = 44
    panels = []
    for p in (raw, enh):
        c = cv2.copyMakeBorder(p, M, 8, M, 8, cv2.BORDER_CONSTANT, value=(255, 255, 255))
        for yv in np.arange(np.ceil(Y0 / 5.0) * 5.0, Y1 + 1e-6, 5.0):
            x = M + int(round((yv - Y0) * ppm))
            cv2.line(c, (x, M), (x, M + Hh - 1), (0, 220, 255) if abs(yv % 10) < 1e-6 else (0, 150, 200), 1)
            cv2.putText(c, '%d' % yv, (x - 14, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1, cv2.LINE_AA)
        for xv in np.arange(np.ceil(X0 / 5.0) * 5.0, X1 + 1e-6, 5.0):
            y = M + int(round((xv - X0) * ppm))
            cv2.line(c, (M, y), (M + W - 1, y), (0, 220, 255) if abs(xv % 10) < 1e-6 else (0, 150, 200), 1)
            cv2.putText(c, '%d' % xv, (2, y + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1, cv2.LINE_AA)
        panels.append(c)
    canvas = np.hstack([panels[0], np.full((panels[0].shape[0], 10, 3), 255, np.uint8), panels[1]])
    cv2.imwrite(out, canvas, [cv2.IMWRITE_JPEG_QUALITY, 90])
    print('wrote', out, canvas.shape)
    # 饱和蓝面的包围盒与逐行范围
    ys_, xs_ = np.where(strict > 0)
    if len(ys_):
        print('strict blue bbox: X[%.2f, %.2f] Y[%.2f, %.2f]  frac=%.3f' % (
            X0 + ys_.min() / ppm, X0 + ys_.max() / ppm, Y0 + xs_.min() / ppm, Y0 + xs_.max() / ppm, strict.mean()))
    step = max(1, int(round(1.0 * ppm)))
    print('strict rows (X: Ymin..Ymax) / cols (Y: Xmin..Xmax)')
    for r in range(0, Hh, step):
        idx = np.where(strict[r] > 0)[0]
        if len(idx) > 2:
            print('X=%6.1f Y[%7.2f, %7.2f] n=%d' % (X0 + r / ppm, Y0 + idx[0] / ppm, Y0 + idx[-1] / ppm, len(idx)))
    for c in range(0, W, step):
        idx = np.where(strict[:, c] > 0)[0]
        if len(idx) > 2:
            print('Y=%6.1f X[%7.2f, %7.2f] n=%d' % (Y0 + c / ppm, X0 + idx[0] / ppm, X0 + idx[-1] / ppm, len(idx)))


if __name__ == '__main__':
    main()
