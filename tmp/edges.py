"""edges.py — 逐行取边界点，量各直道的斜率与间距（不依赖整体形状拟合，避开字幕遮挡）
"""
import cv2, numpy as np

root = r"F:\codexworkspace\longhua_school"
img = cv2.imread(root + r"\tmp\vid1080\f_103.jpg")
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
H, S, V = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)


def row_edges(mask, x0, x1, y0, y1):
    ys, xl, xr = [], [], []
    for y in range(y0, y1):
        row = np.nonzero(mask[y, x0:x1])[0]
        if len(row) < 20:
            continue
        ys.append(y)
        xl.append(x0 + row[0])
        xr.append(x0 + row[-1])
    return np.array(ys, float), np.array(xl, float), np.array(xr, float)


def fit_line(ys, xs):
    k, b = np.polyfit(ys, xs, 1)
    r = xs - (k * ys + b)
    ok = np.abs(r) < 2.5
    if ok.sum() > 10:
        k, b = np.polyfit(ys[ok], xs[ok], 1)
        r = xs - (k * ys + b)
    return k, b, float(np.std(r[ok])), int(ok.sum())


def report(name, ys, xs, yref):
    k, b, sd, n = fit_line(ys, xs)
    print(f"{name}: dx/dy={k:+.4f} 角度={np.degrees(np.arctan(k)):+.2f}°  x(y={yref})={k * yref + b:.1f} 残差sd={sd:.2f} n={n}")
    return k, b


gm = ((H >= 33) & (H <= 47) & (S >= 70) & (S <= 165) & (V >= 115) & (V <= 205)).astype(np.uint8)
gm = cv2.morphologyEx(gm, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
# 内场 A：只保留 x∈[740,1130] 的行内最左/最右（避开树）
ys, xl, xr = row_edges(gm, 740, 1130, 300, 800)
kAl, bAl = report("内场A 左直道内缘", ys, xl, 558)
kAr, bAr = report("内场A 右直道内缘", ys, xr, 558)
print("  内场A 宽度@558 =", round((kAr * 558 + bAr) - (kAl * 558 + bAl), 1), "px")
# 内场 A 的上下端：按列取最上/最下
cols = np.arange(850, 1010)
top = []
for x in cols:
    col = np.nonzero(gm[60:300, x])[0]
    top.append(60 + col[0] if len(col) else -1)
top = np.array(top)
print("内场A 顶端 y(按列 850..1009 每 20 列):", top[::20].tolist())
# 内场 A 下端：字幕下方 y>985 的草
for x in range(880, 990, 10):
    col = np.nonzero(gm[985:1075, x])[0]
    print("  x", x, "下端最后草行 y =", (985 + col[-1]) if len(col) else None)

# 内场 B（画面左缘被切）：右直道内缘
ysB, xlB, xrB = row_edges(gm, 200, 420, 320, 800)
if len(ysB):
    report("内场B 右直道内缘", ysB, xrB, 558)

# 球场垫面（青绿）
cm = ((H >= 62) & (H <= 88) & (S >= 45) & (S <= 120) & (V >= 195)).astype(np.uint8)
cm = cv2.morphologyEx(cm, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
ysC, xlC, xrC = row_edges(cm, 425, 660, 290, 560)
if len(ysC):
    kCl, bCl = report("球场2 左边线", ysC, xlC, 418)
    kCr, bCr = report("球场2 右边线", ysC, xrC, 418)
    print("  球场2 宽度@418 =", round((kCr * 418 + bCr) - (kCl * 418 + bCl), 1), "px")
ysC2, xlC2, xrC2 = row_edges(cm, 425, 660, 770, 1060)
if len(ysC2):
    report("球场3 左边线", ysC2, xlC2, 900)
    report("球场3 右边线", ysC2, xrC2, 900)
ysC1, xlC1, xrC1 = row_edges(cm, 425, 660, 20, 230)
if len(ysC1):
    report("球场1 左边线", ysC1, xlC1, 120)
    report("球场1 右边线", ysC1, xrC1, 120)

# 跑道红色外缘：内场 A 左侧外缘（红色区域左边界，x∈[650,760]）
rm = (((H <= 10) | (H >= 170)) & (S >= 60) & (S <= 140) & (V >= 120) & (V <= 215)).astype(np.uint8)
rm = cv2.morphologyEx(rm, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
ysR, xlR, xrR = row_edges(rm, 640, 760, 300, 800)
if len(ysR):
    report("跑道A 左直道外缘", ysR, xlR, 558)
    print("  左直道红带宽@558 =", round((kAl * 558 + bAl) - (np.polyfit(ysR, xlR, 1)[0] * 558 + np.polyfit(ysR, xlR, 1)[1]), 1), "px")
ysR2, xlR2, xrR2 = row_edges(rm, 1110, 1230, 300, 800)
if len(ysR2):
    report("跑道A 右直道外缘", ysR2, xrR2, 558)
