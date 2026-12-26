"""court_dim.py — 球场 2 垫面与限制区的精确尺寸、跑道道次线间距（长基线）
"""
import cv2, numpy as np

root = r"F:\codexworkspace\longhua_school"
img = cv2.imread(root + r"\tmp\vid1080\f_103.jpg")
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
H, S, V = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
cm = ((H >= 62) & (H <= 88) & (S >= 45) & (S <= 120) & (V >= 195)).astype(np.uint8)

# ---- 球场 2 上下边：按列取最上/最下（避开中间的限制区） ----
xs, yt, yb = [], [], []
for x in list(range(462, 496)) + list(range(566, 604)):
    col = np.nonzero(cm[250:600, x])[0]
    if len(col) < 40:
        continue
    xs.append(x)
    yt.append(250 + col[0])
    yb.append(250 + col[-1])
xs, yt, yb = np.array(xs, float), np.array(yt, float), np.array(yb, float)
kt, bt = np.polyfit(xs, yt, 1)
kb, bb = np.polyfit(xs, yb, 1)
print(f"上边 y={kt:.4f}x+{bt:.1f}  下边 y={kb:.4f}x+{bb:.1f}  斜率角 上{np.degrees(np.arctan(kt)):.2f}° 下{np.degrees(np.arctan(kb)):.2f}°  n={len(xs)}")
print("  上边残差sd", round(float(np.std(yt - (kt * xs + bt))), 2), " 下边残差sd", round(float(np.std(yb - (kb * xs + bb))), 2))

# ---- 球场 2 左右边：按行取最左/最右 ----
ys, xl, xr = [], [], []
for y in range(290, 565):
    row = np.nonzero(cm[y, 430:650])[0]
    if len(row) < 60:
        continue
    ys.append(y)
    xl.append(430 + row[0])
    xr.append(430 + row[-1])
ys, xl, xr = np.array(ys, float), np.array(xl, float), np.array(xr, float)
kl, bl = np.polyfit(ys, xl, 1)
kr, br = np.polyfit(ys, xr, 1)
print(f"左边 x={kl:.4f}y+{bl:.1f}  右边 x={kr:.4f}y+{br:.1f}  角度 左{np.degrees(np.arctan(kl)):.2f}° 右{np.degrees(np.arctan(kr)):.2f}°  n={len(ys)}")
print("  左边残差sd", round(float(np.std(xl - (kl * ys + bl))), 2), " 右边残差sd", round(float(np.std(xr - (kr * ys + br))), 2))

# ---- 尺寸：沿长轴方向（取左右边斜率平均）与垂直方向 ----
kx = 0.5 * (kl + kr)
ax = np.array([kx, 1.0]) / np.hypot(kx, 1.0)          # 长轴方向（图像，向下）
nx = np.array([1.0, -kx]) / np.hypot(kx, 1.0)         # 垂直方向（图像，向右）
# 上边与下边的方向向量
dt = np.array([1.0, kt]) / np.hypot(1.0, kt)
db = np.array([1.0, kb]) / np.hypot(1.0, kb)
nt = np.array([-dt[1], dt[0]])
nb = np.array([-db[1], db[0]])
p0 = np.array([530.0, kt * 530 + bt])
p1 = np.array([530.0, kb * 530 + bb])
length_px = abs(float(np.dot(p1 - p0, nt)))
q0 = np.array([kl * 418 + bl, 418.0])
q1 = np.array([kr * 418 + br, 418.0])
width_px = abs(float(np.dot(q1 - q0, nx)))
print(f"球场2 长={length_px:.1f}px  宽={width_px:.1f}px  长宽比={length_px / width_px:.3f}  (28/15=1.867)")
print(f"  若长=28m: {length_px / 28:.2f}px/m, 宽={width_px / (length_px / 28):.2f}m； 若宽=15m: {width_px / 15:.2f}px/m, 长={length_px / (width_px / 15):.2f}m")

# ---- 限制区（红色）外接框 ----
rm = (((H <= 8) | (H >= 172)) & (S >= 50) & (S <= 130) & (V >= 200)).astype(np.uint8)
for name, (y0, y1) in (("上限制区", (262, 345)), ("下限制区", (460, 545))):
    sub = np.zeros_like(rm)
    sub[y0:y1, 470:580] = rm[y0:y1, 470:580]
    n, lab, st, cen = cv2.connectedComponentsWithStats(sub, 8)
    if n > 1:
        k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        print(name, "bbox x", st[k, 0], "y", st[k, 1], "w", st[k, 2], "h", st[k, 3], "area", st[k, 4])

# ---- 道次线：左直道与右直道，长基线剪切校正剖面 ----
white = (V.astype(float) - S.astype(float)).astype(np.float32)


def lane_spacing(x0, x1, y0, y1, slope):
    ys_ = np.arange(y0, y1)
    xs_ = np.arange(x0, x1)
    acc = np.zeros(len(xs_))
    for y in ys_:
        xx = xs_ + slope * (y - (y0 + y1) / 2)
        acc += cv2.remap(white, xx.astype(np.float32).reshape(1, -1), np.full((1, len(xs_)), y, np.float32), cv2.INTER_LINEAR)[0]
    acc /= len(ys_)
    m, sd = acc.mean(), acc.std()
    pk = [i for i in range(1, len(acc) - 1) if acc[i] >= acc[i - 1] and acc[i] > acc[i + 1] and acc[i] > m + 1.0 * sd]
    # 亚像素：抛物线
    pos = []
    for i in pk:
        a, b, c = acc[i - 1], acc[i], acc[i + 1]
        d = 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) != 0 else 0
        pos.append(x0 + i + d)
    return np.array(pos), acc


for name, (x0, x1, y0, y1, sl) in (("左直道", (700, 830, 330, 800, 0.1221)), ("右直道", (1100, 1220, 330, 800, 0.1176))):
    pos, acc = lane_spacing(x0, x1, y0, y1, sl)
    d = np.diff(pos)
    print(f"{name} 道次线 x={np.round(pos, 1).tolist()}  间距={np.round(d, 2).tolist()}  平均={d.mean():.2f}px  垂直={d.mean() * np.cos(np.arctan(sl)):.2f}px")
