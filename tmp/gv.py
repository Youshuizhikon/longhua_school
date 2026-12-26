"""gv.py — 任意倍率的像素网格放大图
用法: python gv.py <img> <out> <x0> <y0> <x1> <y1> <zoom> <step>
"""
import cv2, sys

img = cv2.imread(sys.argv[1])
out = sys.argv[2]
x0, y0, x1, y1, k, step = [int(v) for v in sys.argv[3:9]]
crop = img[y0:y1, x0:x1].copy()
crop = cv2.resize(crop, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
h, w = crop.shape[:2]
for X in range((x0 // step) * step, x1 + 1, step):
    if X < x0:
        continue
    u = (X - x0) * k
    major = X % (step * 5) == 0
    cv2.line(crop, (u, 0), (u, h), (0, 255, 255) if major else (0, 200, 255), 1)
    if major or step * k >= 40:
        cv2.putText(crop, str(X), (u + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1, cv2.LINE_AA)
for Y in range((y0 // step) * step, y1 + 1, step):
    if Y < y0:
        continue
    v = (Y - y0) * k
    major = Y % (step * 5) == 0
    cv2.line(crop, (0, v), (w, v), (0, 255, 255) if major else (0, 200, 255), 1)
    if major or step * k >= 40:
        cv2.putText(crop, str(Y), (2, v - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1, cv2.LINE_AA)
cv2.imwrite(out, crop, [cv2.IMWRITE_JPEG_QUALITY, 90])
print("OK", out, w, h)
