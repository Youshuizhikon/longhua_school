import cv2, numpy as np
from scipy.optimize import least_squares
src = 'F:/codexworkspace/longhua_school/assets/refs/VID1080_277s.jpg'
img = cv2.imread(src)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
H, S, V = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
red = (((H <= 12) | (H >= 168)) & (S >= 80) & (V >= 70)).astype(np.uint8)
green = ((H >= 35) & (H <= 90) & (S >= 50) & (V >= 50)).astype(np.uint8)
red = cv2.morphologyEx(red, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
green = cv2.morphologyEx(green, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
sub = np.zeros_like(red); sub[425:752, 600:1560] = red[425:752, 600:1560]
sub[425:470, 990:1140] = 0
ys, xs = np.nonzero(sub)
pr = np.stack([xs, ys], 1).astype(np.float64)
n, lab, stats, _ = cv2.connectedComponentsWithStats(green, 8)
infield = np.zeros_like(green)
for i in range(1, n):
    x, y, w, h, a = stats[i]
    if a > 2000 and x > 690 and x + w < 1470 and y > 430 and y + h < 710:
        infield[lab == i] = 1
ys2, xs2 = np.nonzero(infield)
pg = np.stack([xs2, ys2], 1).astype(np.float64)
rng = np.random.default_rng(1)
print('red px', len(pr), 'green px', len(pg))
pr = pr[rng.choice(len(pr), min(5000, len(pr)), replace=False)]
pg = pg[rng.choice(len(pg), min(5000, len(pg)), replace=False)]
def basis(cam):
    Xc, Yc, h, psi, p, f = cam[:6]
    fw = np.array([np.cos(psi) * np.cos(p), np.sin(psi) * np.cos(p), -np.sin(p)])
    r = np.array([np.sin(psi), -np.cos(psi), 0.0])
    u = np.array([np.cos(psi) * np.sin(p), np.sin(psi) * np.sin(p), np.cos(p)])
    return np.array([Xc, Yc, h]), fw, r, u
def backproject(q, cam, Z=0.0):
    C, fw, r, u = basis(cam)
    f = cam[5]
    dx = (q[:, 0] - 960) / f; dy = -(q[:, 1] - 540) / f
    d = fw[None, :] + dx[:, None] * r[None, :] + dy[:, None] * u[None, :]
    t = (Z - C[2]) / d[:, 2]
    return (C[None, :] + t[:, None] * d)[:, :2]
def sdist(P):
    return np.sqrt(P[:, 0] ** 2 + np.maximum(np.abs(P[:, 1]) - 26.4, 0) ** 2)
def resid(cam):
    w = cam[6]
    dr = sdist(backproject(pr, cam)); dg = sdist(backproject(pg, cam))
    rr = np.maximum(np.maximum(15 - dr, dr - 15 - w), 0)
    rg = np.maximum(dg - 14.5, 0)
    return 9.0 * np.concatenate([rr, rg])
lo = np.array([-3000, -200, 40, -0.4, 0.15, 500, 5.0])
hi = np.array([50, 200, 3000, 0.4, 1.3, 12000, 12.0])
best = None
for x0 in ([-80.0, 10.0, 150.0, 0.0, 0.6, 1270.0, 9.76], [-250.0, 10.0, 280.0, 0.0, 0.75, 3000.0, 9.76], [-500.0, 0.0, 500.0, 0.0, 0.75, 6000.0, 9.76]):
    sol = least_squares(resid, x0, bounds=(lo, hi), loss='soft_l1', f_scale=3.0, x_scale=[50, 20, 50, 0.05, 0.1, 300, 1.0])
    print('try', x0[5], 'cost', round(float(sol.cost), 1), 'nfev', sol.nfev)
    if best is None or sol.cost < best.cost:
        best = sol
c = best.x
print('Xc %.1f Yc %.1f h %.1f psi %.4f p %.4f f %.0f w %.2f' % (c[0], c[1], c[2], c[3], c[4], c[5], c[6]))
r = resid(c)
print('cost', float(best.cost), 'rms', float(np.sqrt(np.mean(r ** 2))))
def stadium(R, S=52.8, n_arc=400, n_str=400):
    t = np.linspace(-S / 2, S / 2, n_str)
    p1 = np.stack([np.full_like(t, R), t], 1)
    p2 = np.stack([np.full_like(t, -R), t[::-1]], 1)
    a = np.linspace(0, np.pi, n_arc)
    p3 = np.stack([R * np.cos(a), S / 2 + R * np.sin(a)], 1)
    p4 = np.stack([-R * np.cos(a), -S / 2 - R * np.sin(a)], 1)
    P = np.concatenate([p1, p3, p2, p4])
    return np.concatenate([P, np.zeros((len(P), 1))], 1)
def project(P, cam):
    C, fw, r, u = basis(cam)
    d = P - C[None, :]
    xc = d @ r; yc = d @ u; zc = d @ fw
    return np.stack([960 + cam[5] * xc / zc, 540 - cam[5] * yc / zc], 1)
dbg = img.copy()
for R in (15.0, 15.0 + c[6]):
    q = project(stadium(R), c)
    cv2.polylines(dbg, [q.astype(np.int32).reshape(-1, 1, 2)], True, (0, 255, 255), 1, cv2.LINE_AA)
def rect(X0, X1, Y0, Y1, col):
    P = np.array([[X0, Y0, 0], [X1, Y0, 0], [X1, Y1, 0], [X0, Y1, 0]], float)
    q = project(P, c)
    cv2.polylines(dbg, [q.astype(np.int32).reshape(-1, 1, 2)], True, col, 1, cv2.LINE_AA)
rect(-45, -30, -51, -21, (255, 255, 0))
rect(-45, -30, 1, 31, (255, 255, 0))
rect(-47, -27, -21, 0, (255, 255, 0))
rect(28, 41, -4, 8, (255, 255, 0))
rect(22.6, 28.2, -3, 8.2, (255, 255, 0))
rect(23.5, 41, 13, 52, (255, 255, 0))
cv2.imwrite('F:/codexworkspace/longhua_school/tmp/f277_fit.jpg', dbg, [cv2.IMWRITE_JPEG_QUALITY, 88])
np.save('F:/codexworkspace/longhua_school/tmp/f277_cam.npy', c)
