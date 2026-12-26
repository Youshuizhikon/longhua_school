"""arc.py — 用内场 A 顶端圆弧的逐行宽度检验图像是否各向同性（圆弧在长轴方向是否被拉长）
"""
import cv2, numpy as np
from scipy.optimize import least_squares

root = r"F:\codexworkspace\longhua_school"
img = cv2.imread(root + r"\tmp\vid1080\f_103.jpg")
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
H, S, V = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
gm = ((H >= 33) & (H <= 47) & (S >= 70) & (S <= 165) & (V >= 115) & (V <= 205)).astype(np.uint8)
gm = cv2.morphologyEx(gm, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))

rows = []
for y in range(112, 330):
    r = np.nonzero(gm[y, 700:1160])[0]
    if len(r) < 30:
        continue
    rows.append((y, 700 + r[0], 700 + r[-1]))
rows = np.array(rows, float)
y, xl, xr = rows[:, 0], rows[:, 1], rows[:, 2]
print("顶端圆弧逐行宽度（每 12 行）:")
for i in range(0, len(rows), 12):
    print(f"  y={int(y[i])} xl={xl[i]:.0f} xr={xr[i]:.0f} w={xr[i] - xl[i]:.0f} xc={(xl[i] + xr[i]) / 2:.1f}")

theta = np.deg2rad(6.83)
c = np.cos(theta)
# 水平宽度 -> 垂直于轴的宽度
wv = (xr - xl) * c


def model(p, yy):
    a, b, y0 = p
    t = np.clip((y0 + b - yy) / b, 0, 1)
    return 2 * a * np.sqrt(1 - t * t)


def res(p):
    return model(p, y) - wv


r1 = least_squares(res, [160.5, 160.5, 114.0], loss="soft_l1", f_scale=2.0)
print("自由拟合 a(横向半径) b(轴向半径) y0:", np.round(r1.x, 2), " b/a =", round(r1.x[1] / r1.x[0], 4), " 残差rms", round(float(np.sqrt(np.mean(r1.fun ** 2))), 2))


def res2(p):
    return model([p[0], p[0], p[1]], y) - wv


r2 = least_squares(res2, [160.5, 114.0], loss="soft_l1", f_scale=2.0)
print("各向同性拟合 a=b, y0:", np.round(r2.x, 2), " 残差rms", round(float(np.sqrt(np.mean(r2.fun ** 2))), 2))
# 只用圆弧上半段（y0..y0+b）
