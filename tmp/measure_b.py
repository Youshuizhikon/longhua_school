"""measure_b.py — f_103 的定量量测：内场/外廓跑道形状、球场矩形、道次线间距
输出全部为 f_103 像素坐标下的拟合参数。
"""
import cv2, numpy as np

root = r"F:\codexworkspace\longhua_school"
img = cv2.imread(root + r"\tmp\vid1080\f_103.jpg")
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
H, S, V = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
try:
    import scipy
    from scipy.optimize import minimize
    print("scipy", scipy.__version__)
except Exception as e:
    minimize = None
    print("no scipy", e)


def grass_mask():
    m = ((H >= 33) & (H <= 47) & (S >= 70) & (S <= 165) & (V >= 115) & (V <= 205)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    return m


def largest(mask, x0, x1, y0=0, y1=1080):
    sub = np.zeros_like(mask)
    sub[y0:y1, x0:x1] = mask[y0:y1, x0:x1]
    n, lab, st, _ = cv2.connectedComponentsWithStats(sub, 8)
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    return (lab == k).astype(np.uint8) * 255, st[k]


def stadium_poly(A, c, L, n=48):
    """单位体育场形（R=1，半直段长 L），A: 2x2，c: 中心 -> 图像多边形"""
    t = np.linspace(0, np.pi, n)
    top = np.stack([np.cos(t), -L - np.sin(t)], 1)      # 上半圆（v 负向）
    bot = np.stack([-np.cos(t), L + np.sin(t)], 1)      # 下半圆
    pts = np.concatenate([top, bot], 0)
    return (pts @ A.T + c).astype(np.float32)


def fit_stadium(mask, c0, ang_deg, R0, L0, scale=0.5):
    """拟合仿射体育场形：p = c + A·(u, v)，|A·(0,1)| 为长轴方向 R 像素"""
    h, w = mask.shape
    sm = cv2.resize(mask, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    sm = (sm > 127).astype(np.uint8)
    a = np.deg2rad(ang_deg)
    d = np.array([np.sin(a), np.cos(a)])       # 长轴方向（图像）
    e = np.array([np.cos(a), -np.sin(a)])      # 横向方向
    A0 = np.stack([e * R0, d * R0], 1)
    p0 = np.array([c0[0], c0[1], A0[0, 0], A0[0, 1], A0[1, 0], A0[1, 1], L0], float)

    def cost(p):
        A = np.array([[p[2], p[3]], [p[4], p[5]]])
        poly = stadium_poly(A, p[:2], p[6]) * scale
        m = np.zeros_like(sm)
        cv2.fillPoly(m, [np.round(poly).astype(np.int32)], 1)
        return float(np.count_nonzero(m ^ sm))

    res = minimize(cost, p0, method="Nelder-Mead", options={"maxiter": 3000, "xatol": 1e-3, "fatol": 1.0})
    p = res.x
    A = np.array([[p[2], p[3]], [p[4], p[5]]])
    return p[:2], A, p[6], res.fun


gm = grass_mask()
# ---- 内场 A ----
mA, stA = largest(gm, 700, 1200)
cnts, _ = cv2.findContours(mA, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
hull = cv2.convexHull(max(cnts, key=cv2.contourArea))
mAh = np.zeros_like(mA)
cv2.fillPoly(mAh, [hull], 255)
print("infield A bbox", stA[:4], "area", stA[4], "hull area", cv2.contourArea(hull))
if minimize is not None:
    c, A, L, f = fit_stadium(mAh, (928, 553), 1.5, 178, 1.5)
    print("infield A fit: center", np.round(c, 1), "A", np.round(A, 2).tolist(), "L(R units)", round(L, 3), "xor", f)
    ax_long = np.linalg.norm(A[:, 1])
    ax_cross = np.linalg.norm(A[:, 0])
    print("  R_px cross", round(ax_cross, 2), "R_px long", round(ax_long, 2), "S_px", round(2 * L * ax_long, 1), "axis angle deg", round(float(np.degrees(np.arctan2(A[0, 1], A[1, 1]))), 2), "cross angle deg", round(float(np.degrees(np.arctan2(A[1, 0], A[0, 0]))), 2))

# ---- 球场 2 绿色垫面 ----
mc, stc = largest(gm, 430, 650, 240, 600)
cnts, _ = cv2.findContours(mc, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
hc = cv2.convexHull(max(cnts, key=cv2.contourArea))
rect = cv2.minAreaRect(hc)
box = cv2.boxPoints(rect)
print("court2 pad bbox", [int(v) for v in stc[:4]], "minAreaRect center", [round(float(v), 2) for v in rect[0]], "size", [round(float(v), 2) for v in rect[1]], "ang", round(float(rect[2]), 2))
print("court2 box", np.round(box, 1).tolist())
# 用外接四边形（凸包逼近）
eps = 0.02 * cv2.arcLength(hc, True)
ap = cv2.approxPolyDP(hc, eps, True)
print("court2 approx poly", ap.reshape(-1, 2).tolist())

# ---- 调试图 ----
dbg = img.copy()
cnts, _ = cv2.findContours(mA, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
cv2.drawContours(dbg, cnts, -1, (0, 255, 0), 2)
cv2.drawContours(dbg, [hull], -1, (0, 0, 255), 2)
if minimize is not None:
    cv2.polylines(dbg, [np.round(stadium_poly(A, c, L)).astype(np.int32)], True, (0, 255, 255), 2)
cv2.drawContours(dbg, [hc], -1, (255, 255, 0), 2)
cv2.imwrite(root + r"\tmp\dbg_measure_b.jpg", dbg, [cv2.IMWRITE_JPEG_QUALITY, 88])

# ---- 道次线剖面（沿跑道方向剪切校正后的白度） ----
white = (V.astype(float) - S.astype(float))


def line_profile(x0, y0, x1, y1, slope, n=400):
    """在 (x0,y0)-(x1,y1) 的线段上取样，slope=dx/dy 表示线沿 y 方向倾斜；返回横向坐标与平均白度"""
    xs = np.linspace(x0, x1, n)
    ys = np.linspace(y0, y1, n)
    acc = np.zeros(n)
    cnt = 0
    for dy in range(-25, 26):
        yy = ys + dy
        xx = xs + slope * dy
        ok = (yy >= 0) & (yy < 1079) & (xx >= 0) & (xx < 1919)
        v = cv2.remap(white.astype(np.float32), xx.astype(np.float32).reshape(1, -1), yy.astype(np.float32).reshape(1, -1), cv2.INTER_LINEAR)[0]
        v[~ok] = np.nan
        acc += np.nan_to_num(v)
        cnt += 1
    return xs, acc / cnt


xs, pr = line_profile(725, 830, 825, 830, 0.10)
print("lane profile A-left x:", np.round(xs[::8], 0).astype(int).tolist())
print("lane profile A-left w:", np.round(pr[::8], 0).astype(int).tolist())
# 找峰
pk = [i for i in range(2, len(pr) - 2) if pr[i] > pr[i - 1] and pr[i] >= pr[i + 1] and pr[i] > np.nanmean(pr) + 0.6 * np.nanstd(pr)]
print("peaks x", np.round(xs[pk], 1).tolist(), "vals", np.round(pr[pk], 0).astype(int).tolist())
