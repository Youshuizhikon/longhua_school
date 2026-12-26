import cv2, numpy as np, os, json
P0 = r'F:\codexworkspace\longhua_school\assets\refs\SAT-01.png'
OUT = r'F:\codexworkspace\longhua_school\tmp'
REP = r'F:\codexworkspace\longhua_school\reports'
im = cv2.imread(P0, cv2.IMREAD_COLOR)
fit = json.load(open(os.path.join(OUT, 'sat_h7.json')))
hh = fit['h7']
Hm = np.array([[hh[0], hh[1], hh[2]], [hh[3], hh[4], hh[5]], [hh[6], 0.0, 1.0]])
Hi = np.linalg.inv(Hm)

SPP = 6.0
X0, X1, Y0, Y1 = -62.0, 110.0, -114.0, 120.0
W = int(round((Y1 - Y0) * SPP)); H = int(round((X1 - X0) * SPP))
u, v = np.meshgrid(np.arange(W), np.arange(H))
Y = Y0 + u / SPP
X = X0 + v / SPP
den = Hi[2, 0] * X + Hi[2, 1] * Y + Hi[2, 2]
px = (Hi[0, 0] * X + Hi[0, 1] * Y + Hi[0, 2]) / den
py = (Hi[1, 0] * X + Hi[1, 1] * Y + Hi[1, 2]) / den
ortho = cv2.remap(im, px.astype(np.float32), py.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
mask = ((px >= 0) & (px <= im.shape[1] - 1) & (py >= 0) & (py <= im.shape[0] - 1)).astype(np.uint8)
print('ortho', W, H, 'valid fraction %.3f' % mask.mean())

def m2o(X, Y):
    return (int(round((Y - Y0) * SPP)), int(round((X - X0) * SPP)))

def draw_grid(img, step=10, major=50):
    for X in range(int(np.ceil(X0 / step) * step), int(X1) + 1, step):
        p1, p2 = m2o(X, Y0), m2o(X, Y1)
        cv2.line(img, p1, p2, (0, 255, 255) if X % major == 0 else (0, 170, 170), 1)
        if X % major == 0:
            cv2.putText(img, 'X%+d' % X, (4, p1[1] - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 3)
            cv2.putText(img, 'X%+d' % X, (4, p1[1] - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
    for Y in range(int(np.ceil(Y0 / step) * step), int(Y1) + 1, step):
        p1, p2 = m2o(X0, Y), m2o(X1, Y)
        cv2.line(img, p1, p2, (0, 255, 255) if Y % major == 0 else (0, 170, 170), 1)
        if Y % major == 0:
            cv2.putText(img, 'Y%+d' % Y, (p1[0] + 4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 3)
            cv2.putText(img, 'Y%+d' % Y, (p1[0] + 4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)

cv2.imwrite(os.path.join(OUT, 'ortho_clean.png'), ortho)
g = ortho.copy()
draw_grid(g)
# scale bar 20 m
p1 = m2o(X1 - 8, Y0 + 6); p2 = m2o(X1 - 8, Y0 + 26)
cv2.line(g, p1, p2, (255, 255, 255), 3)
cv2.putText(g, '20 m', (p1[0], p1[1] - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
cv2.imwrite(os.path.join(REP, 'site_ortho.png'), g)
cv2.imwrite(os.path.join(OUT, 'site_ortho.jpg'), g, [cv2.IMWRITE_JPEG_QUALITY, 88])
print('saved', os.path.join(REP, 'site_ortho.png'))
