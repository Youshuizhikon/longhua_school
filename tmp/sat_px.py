# tmp/sat_px.py — 卫星图像素空间放大裁图（不旋转），带像素坐标网格与标记点
import sys, cv2, numpy as np
SRC = r'F:/codexworkspace/longhua_school/assets/refs/SAT-01.png'

def pxview(x0, y0, x1, y1, zoom, out, marks=(), grid=20, lines=()):
    img = cv2.imread(SRC, cv2.IMREAD_COLOR)
    c = img[y0:y1, x0:x1]
    c = cv2.resize(c, None, fx=zoom, fy=zoom, interpolation=cv2.INTER_CUBIC)
    lab = cv2.cvtColor(c, cv2.COLOR_BGR2LAB)
    lab[..., 0] = cv2.createCLAHE(clipLimit=1.5, tileGridSize=(4, 4)).apply(lab[..., 0])
    c = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    for x in range((x0 // grid + 1) * grid, x1, grid):
        u = int((x - x0) * zoom); cv2.line(c, (u, 0), (u, c.shape[0]), (0, 255, 255), 1)
        cv2.putText(c, str(x), (u + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
    for y in range((y0 // grid + 1) * grid, y1, grid):
        v = int((y - y0) * zoom); cv2.line(c, (0, v), (c.shape[1], v), (0, 255, 255), 1)
        cv2.putText(c, str(y), (2, v - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
    for kind, v in lines:
        if kind == 'v':
            u = int((v[0] - x0) * zoom)
            cv2.line(c, (u, int((v[1] - y0) * zoom)), (u, int((v[2] - y0) * zoom)), (255, 0, 255), 1)
        else:
            w = int((v[0] - y0) * zoom)
            cv2.line(c, (int((v[1] - x0) * zoom), w), (int((v[2] - x0) * zoom), w), (255, 0, 255), 1)
    for (x, y, col) in marks:
        cv2.circle(c, (int((x - x0) * zoom), int((y - y0) * zoom)), 7, col, 2)
    cv2.imwrite(out, c, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print('PX', out, c.shape[1], 'x', c.shape[0])

if __name__ == '__main__':
    a = sys.argv
    x0, y0, x1, y1, zoom, out = int(a[1]), int(a[2]), int(a[3]), int(a[4]), float(a[5]), a[6]
    marks = [(1200, 560, (255, 0, 255)), (1238, 487, (255, 255, 0)), (1220, 554, (255, 255, 0)), (1203, 609, (255, 255, 0))]
    lines = []
    for s in a[7:]:
        kind, vals = s.split(':'); lines.append((kind, [float(v) for v in vals.split(',')]))
    pxview(x0, y0, x1, y1, zoom, out, marks, lines=lines)
