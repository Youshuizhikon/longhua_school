"""mosaic.py — 在 f_103 像素坐标系下拼校园底图（各帧用地面单应变换），并画米制网格
用法: python mosaic.py [overview_scale]
输出: tmp/mosaic_full.jpg（原始分辨率）, tmp/mosaic_overview.jpg（缩小 + 米制网格）, tmp/ov_<帧>.jpg（逐帧叠加检查）
"""
import cv2, numpy as np, os, sys

root = r"F:\codexworkspace\longhua_school"
T_ = os.path.join(root, "tmp")
V = os.path.join(T_, "vid1080")
X0, Y0, W, Hh = -2200, -1600, 4600, 3500
T = np.array([[1, 0, -X0], [0, 1, -Y0], [0, 0, 1]], np.float64)

# 比例尺与坐标变换（f_103 像素 -> 米；X 向右，Y 向上；原点=内场 A 中心）
PPM = 10.70
CX, CY = 948.25, 558.0
LEAN = np.deg2rad(6.83)
UX = np.array([np.cos(LEAN), -np.sin(LEAN)])    # 米制 X 轴在图像中的方向（向右）
UY = np.array([-np.sin(LEAN), -np.cos(LEAN)])   # 米制 Y 轴在图像中的方向（向上）


def px2m(x, y):
    d = np.array([x - CX, y - CY])
    return float(d @ UX / PPM), float(d @ UY / PPM)


def m2px(X, Y):
    p = np.array([CX, CY]) + (X * UX + Y * UY) * PPM
    return float(p[0]), float(p[1])


def load(name):
    return cv2.imread(os.path.join(V, name + ".jpg"))


def H(*names):
    M = np.eye(3)
    for n in names:
        M = np.load(os.path.join(T_, n + ".npy")) @ M
    return M


FR = {
    "f_013": H("Hc_f_041_f_040", "Hc_f_040_f_039", "H_f_039", "Hc_f_013_f_041"),
    "f_016": H("H_f_039", "Hc_f_016_f_039"),
    "f_015": H("Hc_f_041_f_040", "Hc_f_040_f_039", "H_f_039", "Hc_f_015_f_041"),
    "f_014": H("H_f_039", "Hc_f_014_f_039"),
    "f_029": H("H_f_270", "Hc_f_029_f_270"),
    "f_266": H("H_f_270", "Hc_f_266_f_270"),
    "f_018": H("H_f_270", "Hc_f_277_f_270", "Hc_f_018_f_277"),
    "f_041": H("Hc_f_041_f_040", "Hc_f_040_f_039", "H_f_039"),
    "f_040": H("Hc_f_040_f_039", "H_f_039"),
    "f_039": H("H_f_039"),
    "f_277": H("H_f_270", "Hc_f_277_f_270"),
    "f_270": H("H_f_270"),
    "f_103": np.eye(3),
}

ref = load("f_103")
out = np.zeros((Hh, W, 3), np.float32)
for name, Hm in FR.items():
    img = load(name)
    M = T @ Hm
    wp = cv2.warpPerspective(img, M, (W, Hh), flags=cv2.INTER_LINEAR)
    mk = cv2.warpPerspective(np.full(img.shape[:2], 255, np.uint8), M, (W, Hh), flags=cv2.INTER_NEAREST)
    mk = cv2.erode(mk, np.ones((5, 5), np.uint8))
    dist = cv2.distanceTransform(mk, cv2.DIST_L2, 3)
    a = np.clip(dist / 30.0, 0, 1)[..., None]
    out = out * (1 - a) + wp.astype(np.float32) * a
    # 叠加检查：与 f_103 50% 混合（仅 f_103 画面范围）
    ox0, oy0 = -X0, -Y0
    sub = wp[oy0:oy0 + 1080, ox0:ox0 + 1920]
    sub_m = mk[oy0:oy0 + 1080, ox0:ox0 + 1920] > 0
    ov = ref.copy()
    ov[sub_m] = (0.5 * ref[sub_m] + 0.5 * sub[sub_m]).astype(np.uint8)
    cv2.imwrite(os.path.join(T_, f"ov_{name}.jpg"), ov, [cv2.IMWRITE_JPEG_QUALITY, 85])
    ys, xs = np.nonzero(mk)
    if len(xs):
        c = [px2m(xs.min() - X0, ys.max() - Y0), px2m(xs.max() - X0, ys.min() - Y0)]
        print(f"{name}: 覆盖 f_103 像素 x[{xs.min() - X0}..{xs.max() - X0}] y[{ys.min() - Y0}..{ys.max() - Y0}]  米 左下{c[0][0]:.0f},{c[0][1]:.0f} 右上{c[1][0]:.0f},{c[1][1]:.0f}")

full = np.clip(out, 0, 255).astype(np.uint8)
cv2.imwrite(os.path.join(T_, "mosaic_full.jpg"), full, [cv2.IMWRITE_JPEG_QUALITY, 90])
s = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
ovw = cv2.resize(full, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
# 米制网格
for Xm in range(-300, 301, 10):
    xa, ya = m2px(Xm, -250)
    xb, yb = m2px(Xm, 250)
    p0 = (int((xa - X0) * s), int((ya - Y0) * s))
    p1 = (int((xb - X0) * s), int((yb - Y0) * s))
    major = Xm % 50 == 0
    cv2.line(ovw, p0, p1, (255, 255, 255) if major else (190, 190, 190), 1)
    if major:
        cv2.putText(ovw, f"X{Xm:+d}", (p0[0] + 3, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA)
for Ym in range(-250, 251, 10):
    xa, ya = m2px(-300, Ym)
    xb, yb = m2px(300, Ym)
    p0 = (int((xa - X0) * s), int((ya - Y0) * s))
    p1 = (int((xb - X0) * s), int((yb - Y0) * s))
    major = Ym % 50 == 0
    cv2.line(ovw, p0, p1, (255, 255, 255) if major else (190, 190, 190), 1)
    if major:
        cv2.putText(ovw, f"Y{Ym:+d}", (3, p0[1] - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA)
# 内场 A 的标称 200m 跑道（R=15, 直段 52.8）叠加，检验比例尺
th = np.linspace(0, 2 * np.pi, 200)
for R, col in ((15.0, (0, 255, 0)), (23.3, (0, 200, 255))):
    pts = []
    for t in th:
        v = 26.4 + R * np.sin(t)
        u = R * np.cos(t)
        if v < 26.4:
            u = -u
        if v > 26.4 and np.cos(t) < 0:
            continue
        pts.append(m2px(u, v))
    pts = np.array(pts, np.int32)
    cv2.polylines(ovw, [np.round((pts - [X0, Y0]) * s).astype(np.int32)], True, col, 1)
cv2.imwrite(os.path.join(T_, "mosaic_overview.jpg"), ovw, [cv2.IMWRITE_JPEG_QUALITY, 88])
print("OK overview", ovw.shape, "scale", s)
