"""gridview.py — 给帧叠加像素网格，便于读出控制点坐标
用法: python gridview.py <img> <out> [step=100] [x0 y0 x1 y1]
"""
import cv2, sys, numpy as np

img = cv2.imread(sys.argv[1])
out = sys.argv[2]
step = int(sys.argv[3]) if len(sys.argv) > 3 else 100
if len(sys.argv) > 7:
    x0, y0, x1, y1 = [int(v) for v in sys.argv[4:8]]
else:
    x0, y0, x1, y1 = 0, 0, img.shape[1], img.shape[0]
crop = img[y0:y1, x0:x1].copy()
k = 3 if (x1 - x0) <= 960 else 2
crop = cv2.resize(crop, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
h, w = crop.shape[:2]
for X in range((x0 // step) * step, x1 + 1, step):
    if X < x0:
        continue
    u = (X - x0) * k
    major = X % (step * 2) == 0
    cv2.line(crop, (u, 0), (u, h), (0, 255, 255) if major else (0, 200, 255), 1)
    cv2.putText(crop, str(X), (u + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1, cv2.LINE_AA)
for Y in range((y0 // step) * step, y1 + 1, step):
    if Y < y0:
        continue
    v = (Y - y0) * k
    major = Y % (step * 2) == 0
    cv2.line(crop, (0, v), (w, v), (0, 255, 255) if major else (0, 200, 255), 1)
    cv2.putText(crop, str(Y), (2, v - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1, cv2.LINE_AA)
cv2.imwrite(out, crop, [cv2.IMWRITE_JPEG_QUALITY, 90])
print("OK", out, w, h, "scale", k, "origin", x0, y0)
