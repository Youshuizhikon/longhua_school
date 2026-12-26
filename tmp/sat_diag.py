import cv2, numpy as np, os
from scipy.optimize import least_squares
P0 = r'F:\codexworkspace\longhua_school\assets\refs\SAT-01.png'
im = cv2.imread(P0, cv2.IMREAD_COLOR)
a = im.astype(np.int32); B, G, R = a[..., 0], a[..., 1], a[..., 2]
green = ((G - R > 8) & (G - B > 8)).astype(np.uint8)
n, lab, st, cen = cv2.connectedComponentsWithStats(green, 8)
i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
gm = (lab == i).astype(np.uint8) * 255
gm = cv2.morphologyEx(gm, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
gm = cv2.morphologyEx(gm, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
cnts, _ = cv2.findContours(gm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
c = max(cnts, key=cv2.contourArea)[:, 0, :].astype(np.float64)

Rm, S = 15.0, 52.8
def sdist(q):
    x, y = q[:, 0], q[:, 1]
    ax = np.abs(y) - S / 2
    return np.where(ax <= 0, np.abs(x) - Rm, np.hypot(x, ax) - Rm)
def q_of(P, prm):
    cx, cy, mxx, mxy, myx, myy = prm
    dx, dy = P[:, 0] - cx, P[:, 1] - cy
    return np.stack([mxx * dx + mxy * dy, myx * dx + myy * dy], 1)
P = c[c[:, 0] < 750]
p0 = np.array([701.5, 356.5, 0.0, 1 / 6.8, 1 / 6.8, 0.0])
r0 = sdist(q_of(P, p0))
print('init rms %.3f m  max %.3f m' % (np.sqrt(np.mean(r0 ** 2)), np.abs(r0).max()))

# straights
top = c[(c[:, 0] > 540) & (c[:, 0] < 745) & (c[:, 1] < 300)]
bot = c[(c[:, 0] > 540) & (c[:, 0] < 745) & (c[:, 1] > 420)]
for nm, pts in (('top', top), ('bot', bot)):
    k, b = np.polyfit(pts[:, 0], pts[:, 1], 1)
    res = pts[:, 1] - (k * pts[:, 0] + b)
    print(nm, 'n', len(pts), 'slope %.5f (%.2f deg)' % (k, np.rad2deg(np.arctan(k))), 'y(600)=%.2f' % (k * 600 + b), 'sd %.2f px' % res.std())

# arc ellipse fit (x < 515)
arc = c[c[:, 0] < 515]
print('arc pts', len(arc), 'x', arc[:, 0].min(), arc[:, 0].max(), 'y', arc[:, 1].min(), arc[:, 1].max())
def ell(p):
    cx, cy, a_, b_, th = p
    ct, sn = np.cos(th), np.sin(th)
    u = (arc[:, 0] - cx) * ct + (arc[:, 1] - cy) * sn
    v = -(arc[:, 0] - cx) * sn + (arc[:, 1] - cy) * ct
    return np.hypot(u / a_, v / b_) - 1.0
s = least_squares(ell, [522.0, 358.0, 102.0, 102.5, 0.0])
print('ellipse centre (%.2f, %.2f) a %.2f b %.2f th %.2f deg  rms %.4f' % (s.x[0], s.x[1], s.x[2], s.x[3], np.rad2deg(s.x[4]), np.sqrt(np.mean(s.fun ** 2))))
# apex / junction by rows
for y in (252, 255, 260, 280, 300, 320, 340, 356, 358, 360, 380, 400, 420, 440, 455, 460, 462):
    row = c[(np.abs(c[:, 1] - y) < 0.6) & (c[:, 0] < 600)]
    if len(row):
        print('  y=%d  x=%s' % (y, sorted(set(int(v) for v in row[:, 0]))[:6]))
