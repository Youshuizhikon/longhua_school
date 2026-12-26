"""rectify.py — 把斜向航拍帧校正为正射平面图（单应变换，地面视为平面）
用法:
  python rectify.py --img a.jpg --out b.jpg --ppm 4 --pts "x,y,X,Y;x,y,X,Y;..." [--margin 20] [--step 10]
  x,y: 图像像素坐标；X,Y: 地面坐标（米，X 向右、Y 向下）
输出: 俯视图（1m = ppm 像素），叠加网格与坐标标注
"""
import cv2, numpy as np, argparse

ap = argparse.ArgumentParser()
ap.add_argument("--img", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--ppm", type=float, default=4.0)
ap.add_argument("--pts", required=True)
ap.add_argument("--margin", type=float, default=20.0)
ap.add_argument("--step", type=int, default=10)
a = ap.parse_args()

pairs = [p.split(",") for p in a.pts.split(";") if p.strip()]
src = np.array([[float(p[0]), float(p[1])] for p in pairs], dtype=np.float64)
dst = np.array([[float(p[2]), float(p[3])] for p in pairs], dtype=np.float64)
H, _ = cv2.findHomography(src, dst, method=0)
if H is None:
    raise SystemExit("homography failed")

proj = cv2.perspectiveTransform(src.reshape(-1, 1, 2), H).reshape(-1, 2)
err = np.linalg.norm(proj - dst, axis=1)
print("reproj err m:", np.round(err, 2), "mean", round(float(err.mean()), 2))

minX, minY = dst.min(axis=0) - a.margin
maxX, maxY = dst.max(axis=0) + a.margin
W = int((maxX - minX) * a.ppm)
Hh = int((maxY - minY) * a.ppm)
T = np.array([[a.ppm, 0, -minX * a.ppm], [0, a.ppm, -minY * a.ppm], [0, 0, 1]], dtype=np.float64)
img = cv2.imread(a.img)
warped = cv2.warpPerspective(img, T @ H, (W, Hh), flags=cv2.INTER_CUBIC, borderValue=(30, 30, 30))
step = a.step
g0x = int(np.floor(minX / step) * step)
g0y = int(np.floor(minY / step) * step)
for X in range(g0x, int(maxX) + step, step):
    u = int((X - minX) * a.ppm)
    if u < 0 or u >= W:
        continue
    major = X % (step * 5) == 0
    cv2.line(warped, (u, 0), (u, Hh), (255, 255, 255) if major else (170, 170, 170), 1)
    if major:
        cv2.putText(warped, str(X), (u + 2, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA)
for Y in range(g0y, int(maxY) + step, step):
    v = int((Y - minY) * a.ppm)
    if v < 0 or v >= Hh:
        continue
    major = Y % (step * 5) == 0
    cv2.line(warped, (0, v), (W, v), (255, 255, 255) if major else (170, 170, 170), 1)
    if major:
        cv2.putText(warped, str(Y), (2, v - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA)
cv2.imwrite(a.out, warped, [cv2.IMWRITE_JPEG_QUALITY, 90])
print("OK", a.out, W, Hh, "origin", round(minX, 1), round(minY, 1))
