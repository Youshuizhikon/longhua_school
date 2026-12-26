"""control.py — 在 f_103 上叠加标称 200m 跑道、球场与米制网格，检验比例尺与坐标系
输出: reports/measure_103s.jpg
"""
import cv2, numpy as np, os

root = r"F:\codexworkspace\longhua_school"
img = cv2.imread(os.path.join(root, "tmp", "vid1080", "f_103.jpg"))
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
H, S, V = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)

PPM, CX, CY, LEAN = 10.70, 948.25, 558.0, np.deg2rad(6.83)
UX = np.array([np.cos(LEAN), -np.sin(LEAN)])
UY = np.array([-np.sin(LEAN), -np.cos(LEAN)])


def m2px(X, Y):
    p = np.array([CX, CY]) + (np.asarray(X)[..., None] * UX + np.asarray(Y)[..., None] * UY) * PPM
    return p


def px2m(x, y):
    d = np.array([x - CX, y - CY])
    return float(d @ UX / PPM), float(d @ UY / PPM)


# ---- 田径场 B 右直道：红色带左右边界 ----
rm = (((H <= 10) | (H >= 170)) & (S >= 60) & (S <= 140) & (V >= 120) & (V <= 215)).astype(np.uint8)
rm = cv2.morphologyEx(rm, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
ys, xl, xr = [], [], []
for y in range(330, 800):
    r = np.nonzero(rm[y, 250:440])[0]
    if len(r) < 30:
        continue
    ys.append(y)
    xl.append(250 + r[0])
    xr.append(250 + r[-1])
ys, xl, xr = np.array(ys, float), np.array(xl, float), np.array(xr, float)


def robust_line(y, x):
    k, b = np.polyfit(y, x, 1)
    for _ in range(3):
        r = x - (k * y + b)
        ok = np.abs(r) < max(2.5, 2.0 * np.std(r))
        k, b = np.polyfit(y[ok], x[ok], 1)
    return k, b, int(ok.sum())


ko, bo, no = robust_line(ys, xr)
ki, bi, ni = robust_line(ys, xl)
print(f"B 右直道外缘 dx/dy={ko:.4f} x(558)={ko * 558 + bo:.1f} n={no}；内缘 dx/dy={ki:.4f} x(558)={ki * 558 + bi:.1f} n={ni}；带宽={(ko * 558 + bo) - (ki * 558 + bi):.1f}px")
Xo, _ = px2m(ko * 558 + bo, 558)
Xi, _ = px2m(ki * 558 + bi, 558)
XB = Xo - 23.3
print(f"B 外缘 X={Xo:.2f}m 内缘 X={Xi:.2f}m 红带宽={Xo - Xi:.2f}m -> B 中心 X={XB:.2f}m（按外缘-23.3m）；按内缘+15m 得 {Xi + 15.0:.2f}m")
XB = 0.5 * (XB + Xi + 15.0)

# ---- 绘图 ----
ov = img.copy()


def poly(pts_m, col, th=1, closed=True):
    p = np.round(m2px(pts_m[:, 0], pts_m[:, 1])).astype(np.int32)
    cv2.polylines(ov, [p], closed, col, th, cv2.LINE_AA)


def stadium(cx, cy, R, S, n=90):
    t = np.linspace(0, np.pi, n)
    top = np.stack([cx + R * np.cos(t), cy + S / 2 + R * np.sin(t)], 1)
    bot = np.stack([cx - R * np.cos(t), cy - S / 2 - R * np.sin(t)], 1)
    return np.concatenate([top, bot], 0)


# 米制网格
for Xm in range(-120, 81, 10):
    poly(np.array([[Xm, -90], [Xm, 70]]), (255, 255, 255), 2 if Xm % 50 == 0 else 1, False)
for Ym in range(-90, 71, 10):
    poly(np.array([[-120, Ym], [80, Ym]]), (255, 255, 255), 2 if Ym % 50 == 0 else 1, False)
# 跑道 A、B
for cx, name in ((0.0, "A"), (XB, "B")):
    for k in range(0, 7):
        poly(stadium(cx, 0, 15.0 + 1.22 * k, 52.8), (255, 255, 0) if k in (0, 6) else (255, 255, 255), 1)
    poly(stadium(cx, 0, 23.3, 52.8), (0, 200, 255), 2)
# 球场（垫面 15.05 x 29.4，线 15 x 28）
courts = [(1, -36.4, 49.6), (2, -36.4, 17.5), (3, -36.4, -30.6), (4, -36.4, -62.7)]
for n, cx, cy in courts:
    for w2, l2, col in ((7.525, 14.7, (255, 0, 255)), (7.5, 14.0, (255, 255, 255))):
        poly(np.array([[cx - w2, cy - l2], [cx + w2, cy - l2], [cx + w2, cy + l2], [cx - w2, cy + l2]]), col, 1)
# 白色小楼（粗略）
poly(np.array([[-48.0, -14.4], [-28.6, -14.4], [-28.6, 0.6], [-48.0, 0.6]]), (0, 255, 0), 1)
out = cv2.addWeighted(ov, 0.75, img, 0.25, 0)
for Xm in (-100, -50, 0, 50):
    p = m2px(Xm, -88)
    cv2.putText(out, f"X={Xm}", (int(p[0]) + 2, int(p[1]) - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA)
for Ym in (-50, 0, 50):
    p = m2px(-118, Ym)
    cv2.putText(out, f"Y={Ym}", (int(p[0]) + 2, int(p[1]) - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA)
for n, cx, cy in courts:
    p = m2px(cx, cy)
    cv2.putText(out, str(n), (int(p[0]) - 5, int(p[1]) + 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 255), 2, cv2.LINE_AA)
for cx, name in ((0.0, "A"), (XB, "B")):
    p = m2px(cx, 0)
    cv2.putText(out, name, (int(p[0]) - 8, int(p[1]) + 8), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2, cv2.LINE_AA)
# 比例尺
p0 = np.array([40, 1040])
p1 = p0 + UX * 10 * PPM
cv2.line(out, tuple(p0.astype(int)), tuple(p1.astype(int)), (0, 255, 255), 3, cv2.LINE_AA)
cv2.putText(out, "10 m", (int(p1[0]) + 6, int(p1[1]) + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2, cv2.LINE_AA)
cv2.putText(out, "f_103 + nominal 200m track (R15, S52.8, 6x1.22) + courts 28x15 + 10 m grid | 10.7 px/m", (300, 1068), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
os.makedirs(os.path.join(root, "reports"), exist_ok=True)
cv2.imwrite(os.path.join(root, "reports", "measure_103s.jpg"), out, [cv2.IMWRITE_JPEG_QUALITY, 90])
print("OK reports/measure_103s.jpg  B 中心 X =", round(XB, 2))
