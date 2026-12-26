import cv2, numpy as np, os, json
from scipy.optimize import least_squares

P0 = r'F:\codexworkspace\longhua_school\assets\refs\SAT-01.png'
OUT = r'F:\codexworkspace\longhua_school\tmp'
im = cv2.imread(P0, cv2.IMREAD_COLOR)
h, w = im.shape[:2]
a = im.astype(np.int32); B, G, R = a[..., 0], a[..., 1], a[..., 2]

green = ((G - R > 8) & (G - B > 8)).astype(np.uint8)
n, lab, st, cen = cv2.connectedComponentsWithStats(green, 8)
i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
gm = (lab == i).astype(np.uint8) * 255
gm = cv2.morphologyEx(gm, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
gm = cv2.morphologyEx(gm, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
cnts, _ = cv2.findContours(gm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
c = max(cnts, key=cv2.contourArea)[:, 0, :].astype(np.float64)
P = c[c[:, 0] < 750]
print('contour pts', len(c), 'used', len(P), 'x', P[:, 0].min(), P[:, 0].max(), 'y', P[:, 1].min(), P[:, 1].max())

Rm, S = 15.0, 52.8

def sdist(q):
    x, y = q[:, 0], q[:, 1]
    ax = np.abs(y) - S / 2
    return np.where(ax <= 0, np.abs(x) - Rm, np.hypot(x, ax) - Rm)

def q_of(P, prm):
    cx, cy, mxx, mxy, myx, myy = prm
    dx, dy = P[:, 0] - cx, P[:, 1] - cy
    return np.stack([mxx * dx + mxy * dy, myx * dx + myy * dy], 1)

def res(prm):
    return sdist(q_of(P, prm))

p0 = np.array([701.5, 356.5, 0.0, 1 / 6.8, 1 / 6.8, 0.0])
sol = least_squares(res, p0, loss='soft_l1', f_scale=0.4)
prm = sol.x
r = res(prm)
print('prm', np.round(prm, 6))
print('rms m %.3f  max m %.3f' % (np.sqrt(np.mean(r ** 2)), np.abs(r).max()))
M = np.array([[prm[2], prm[3]], [prm[4], prm[5]]])
A = np.linalg.inv(M)
print('A (m->px)', np.round(A, 4))
print('scale px/m along image x %.3f  along image y %.3f' % (np.hypot(A[0, 0], A[1, 0]), np.hypot(A[0, 1], A[1, 1])))
print('det A %.3f  (%.3f px/m isotropic)' % (np.linalg.det(A), np.sqrt(abs(np.linalg.det(A)))))
# residual trend along the long axis
q = q_of(P, prm)
for lo, hi in ((-45, -35), (-35, -20), (-20, 0), (0, 10)):
    m = (q[:, 1] >= lo) & (q[:, 1] < hi)
    if m.sum():
        print('  Y[%d,%d) n=%d mean %.3f sd %.3f' % (lo, hi, m.sum(), r[m].mean(), r[m].std()))

json.dump({'cx': float(prm[0]), 'cy': float(prm[1]), 'M': M.tolist(), 'A': A.tolist(), 'R': Rm, 'S': S,
           'rms_m': float(np.sqrt(np.mean(r ** 2)))}, open(os.path.join(OUT, 'sat_affine.json'), 'w'), indent=1)

# overlay
def m2p(X, Y):
    return np.array([prm[0], prm[1]]) + A @ np.array([X, Y])

def stadium(R, n=200):
    t = np.linspace(-np.pi / 2, np.pi / 2, n)
    top = np.stack([R * np.cos(t), S / 2 + R * np.sin(t)], 1)
    bot = np.stack([-R * np.cos(t), -S / 2 - R * np.sin(t)], 1)
    return np.concatenate([top, bot, top[:1]])

ov = im.copy()
for Rk, col, th in ((Rm, (0, 255, 255), 2), (Rm + 6 * 1.22, (255, 255, 0), 2)):
    pts = np.array([m2p(*p) for p in stadium(Rk)])
    cv2.polylines(ov, [np.round(pts).astype(np.int32)], True, col, th, cv2.LINE_AA)
for k in range(1, 6):
    pts = np.array([m2p(*p) for p in stadium(Rm + k * 1.22)])
    cv2.polylines(ov, [np.round(pts).astype(np.int32)], True, (255, 255, 255), 1, cv2.LINE_AA)
for X in range(-60, 110, 10):
    p1, p2 = m2p(X, -110), m2p(X, 115)
    cv2.line(ov, tuple(np.round(p1).astype(int)), tuple(np.round(p2).astype(int)), (0, 200, 0), 1, cv2.LINE_AA)
for Y in range(-110, 120, 10):
    p1, p2 = m2p(-60, Y), m2p(108, Y)
    cv2.line(ov, tuple(np.round(p1).astype(int)), tuple(np.round(p2).astype(int)), (0, 200, 0), 1, cv2.LINE_AA)
    p = m2p(-58, Y)
    cv2.putText(ov, '%d' % Y, (int(p[0]) + 2, int(p[1]) - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 2)
    cv2.putText(ov, '%d' % Y, (int(p[0]) + 2, int(p[1]) - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
for X in range(-60, 110, 10):
    p = m2p(X, -106)
    cv2.putText(ov, '%d' % X, (int(p[0]) + 2, int(p[1]) - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 2)
    cv2.putText(ov, '%d' % X, (int(p[0]) + 2, int(p[1]) - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
cv2.imwrite(os.path.join(OUT, 'sat_overlay.jpg'), ov, [cv2.IMWRITE_JPEG_QUALITY, 88])
