# tmp/sat_view.py — 把卫星图按地面坐标重采样（方向同总图：u=+Y, v=+X），用于判读
import sys, cv2, numpy as np
H7 = [-0.018638264298306183, 0.1809919984143918, -52.216084900673366,
      0.17282008690670062, 0.023472373403358837, -125.37288910153137, 0.00022512745916679813]
SRC = r'F:/codexworkspace/longhua_school/assets/refs/SAT-01.png'

def view(X0, X1, Y0, Y1, spp, clahe=True, grid=10):
    Hm = np.array([[H7[0], H7[1], H7[2]], [H7[3], H7[4], H7[5]], [H7[6], 0, 1]], np.float64)
    T = np.array([[0, 1 / spp, X0], [1 / spp, 0, Y0], [0, 0, 1]], np.float64)  # dst(u,v) -> ground(X,Y)
    M = np.linalg.inv(Hm) @ T
    W = int(round((Y1 - Y0) * spp)); Hh = int(round((X1 - X0) * spp))
    img = cv2.imread(SRC, cv2.IMREAD_COLOR)
    dst = cv2.warpPerspective(img, M, (W, Hh), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderValue=(0, 0, 0))
    if clahe:
        lab = cv2.cvtColor(dst, cv2.COLOR_BGR2LAB)
        lab[..., 0] = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(4, 4)).apply(lab[..., 0])
        dst = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    if grid:
        for X in range(int(np.ceil(X0 / grid)) * grid, int(X1) + 1, grid):
            v = int(round((X - X0) * spp)); cv2.line(dst, (0, v), (W, v), (0, 255, 255), 1)
            cv2.putText(dst, str(X), (2, v - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
        for Y in range(int(np.ceil(Y0 / grid)) * grid, int(Y1) + 1, grid):
            u = int(round((Y - Y0) * spp)); cv2.line(dst, (u, 0), (u, Hh), (0, 255, 255), 1)
            cv2.putText(dst, str(Y), (u + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
    return dst

def orient(dst, X0, Y0, spp, box):
    xa, xb, ya, yb = box
    u0 = int((ya - Y0) * spp); u1 = int((yb - Y0) * spp)
    v0 = int((xa - X0) * spp); v1 = int((xb - X0) * spp)
    g = cv2.cvtColor(dst[v0:v1, u0:u1], cv2.COLOR_BGR2GRAY).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 1.2)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    Jxx = (gx * gx).mean(); Jyy = (gy * gy).mean(); Jxy = (gx * gy).mean()
    th = 0.5 * np.arctan2(2 * Jxy, Jxx - Jyy) + np.pi / 2
    coh = np.sqrt((Jxx - Jyy) ** 2 + 4 * Jxy ** 2) / (Jxx + Jyy + 1e-9)
    return [round(float(np.degrees(th)) % 180, 1), round(float(coh), 2), round(float(g.mean()), 1), round(float(g.std()), 1)]

if __name__ == '__main__':
    X0, X1, Y0, Y1, spp, out = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
    dst = view(X0, X1, Y0, Y1, spp, clahe=(len(sys.argv) < 8 or sys.argv[7] != 'noclahe'))
    cv2.imwrite(out, dst, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print('VIEW', out, dst.shape[1], 'x', dst.shape[0])
    boxes = {
        'B2_core  X30-45 Y66-76': (30, 45, 66, 76),
        'junction X5-18  Y68-78': (5, 18, 68, 78),
        'junction X2-18  Y64-74': (2, 18, 64, 74),
        'upper    X-15--3 Y72-80': (-15, -3, 72, 80),
        'B2_east  X50-65 Y70-79': (50, 65, 70, 79),
    }
    for k, b in boxes.items():
        if b[0] >= X0 and b[1] <= X1 and b[2] >= Y0 and b[3] <= Y1:
            print('ORIENT', k, orient(dst, X0, Y0, spp, b))
