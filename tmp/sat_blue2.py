# tmp/sat_blue2.py — 北侧蓝球场放大图（无网格线，带坐标刻度边距）
import sys, cv2, numpy as np
H7 = [-0.018638264298306183, 0.1809919984143918, -52.216084900673366,
      0.17282008690670062, 0.023472373403358837, -125.37288910153137, 0.00022512745916679813]
SRC = r'F:/codexworkspace/longhua_school/assets/refs/SAT-01.png'
X0, X1, Y0, Y1, spp = -42.0, -6.0, -122.0, -88.0, 20.0
Hm = np.array([[H7[0], H7[1], H7[2]], [H7[3], H7[4], H7[5]], [H7[6], 0, 1]], np.float64)
T = np.array([[0, 1 / spp, X0], [1 / spp, 0, Y0], [0, 0, 1]], np.float64)
M = np.linalg.inv(Hm) @ T
W = int(round((Y1 - Y0) * spp)); Hh = int(round((X1 - X0) * spp))
img = cv2.imread(SRC, cv2.IMREAD_COLOR)
dst = cv2.warpPerspective(img, M, (W, Hh), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)
lab = cv2.cvtColor(dst, cv2.COLOR_BGR2LAB)
lab[..., 0] = cv2.createCLAHE(clipLimit=1.2, tileGridSize=(4, 4)).apply(lab[..., 0])
dst = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
m = 44
canvas = np.full((Hh + m, W + m, 3), 255, np.uint8)
canvas[m:, m:] = dst
for Y in range(-120, int(Y1) + 1, 5):
    u = m + int(round((Y - Y0) * spp))
    cv2.line(canvas, (u, m - 8), (u, m), (0, 0, 0), 1)
    if Y % 10 == 0:
        cv2.putText(canvas, str(Y), (u - 14, m - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1)
for X in range(-40, int(X1) + 1, 5):
    v = m + int(round((X - X0) * spp))
    cv2.line(canvas, (m - 8, v), (m, v), (0, 0, 0), 1)
    if X % 10 == 0:
        cv2.putText(canvas, str(X), (2, v + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1)
out = r'F:/codexworkspace/longhua_school/tmp/sat_blue_zoom2.jpg'
cv2.imwrite(out, canvas, [cv2.IMWRITE_JPEG_QUALITY, 93])
print('OUT', out, canvas.shape[1], 'x', canvas.shape[0])
