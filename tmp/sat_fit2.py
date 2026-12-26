import cv2, numpy as np, os, json
from scipy.optimize import least_squares

P0 = r'F:\codexworkspace\longhua_school\assets\refs\SAT-01.png'
OUT = r'F:\codexworkspace\longhua_school\tmp'
im = cv2.imread(P0, cv2.IMREAD_COLOR)
h, w = im.shape[:2]
f = im.astype(np.float32)
B, G, R = f[..., 0], f[..., 1], f[..., 2]
t = cv2.GaussianBlur(G - 0.5 * (R + B), (0, 0), 0.8)

def step_edge(prof, lo, hi, sign):
    n = len(prof)
    cs = np.concatenate([[0.0], np.cumsum(prof)])
    def mean(a, b):
        return (cs[b] - cs[a]) / max(1, b - a)
    s = np.arange(max(lo, 7), min(hi, n - 7))
    v = np.array([sign * (mean(k + 1, k + 7) - mean(k - 6, k)) for k in s])
    k = int(np.argmax(v))
    off = 0.0
    if 0 < k < len(s) - 1:
        den = v[k - 1] - 2 * v[k] + v[k + 1]
        if abs(den) > 1e-9:
            off = 0.5 * (v[k - 1] - v[k + 1]) / den
    return s[k] + off, v[k]

top = np.array([(x, step_edge(t[:, x], 232, 282, +1)[0]) for x in range(530, 746)])
bot = np.array([(x, step_edge(t[:, x], 440, 492, -1)[0]) for x in range(530, 746)])
arc = np.array([(step_edge(t[y, :], 400, 500, +1)[0], y) for y in range(270, 446)])

def rline(pts, it=4):
    m = np.ones(len(pts), bool)
    for _ in range(it):
        k, b = np.polyfit(pts[m, 0], pts[m, 1], 1)
        r = pts[:, 1] - (k * pts[:, 0] + b)
        sd = r[m].std()
        m = np.abs(r) < 2.5 * sd
    return k, b, m.sum(), sd

kt, bt, nt, sdt = rline(top)
kb, bb, nb, sdb = rline(bot)
print('top slope %.5f (%.2f deg) y(600)=%.2f n=%d sd=%.2f' % (kt, np.rad2deg(np.arctan(kt)), kt * 600 + bt, nt, sdt))
print('bot slope %.5f (%.2f deg) y(600)=%.2f n=%d sd=%.2f' % (kb, np.rad2deg(np.arctan(kb)), kb * 600 + bb, nb, sdb))

th = 0.5 * (np.arctan(kt) + np.arctan(kb))
d = np.array([np.cos(th), np.sin(th)])
nrm = np.array([-np.sin(th), np.cos(th)])
sep = abs(((600, kt * 600 + bt) - (600, kb * 600 + bb)) @ nrm)
s_perp = sep / 30.0
apex = arc[np.argmin(arc @ d)]
print('axis tilt %.2f deg  separation %.2f px -> %.3f px/m  apex %s' % (np.rad2deg(th), sep, s_perp, apex))

Rm, S = 15.0, 52.8
c0 = apex + (S / 2 + Rm) * s_perp * d
M0 = np.array([[nrm[0] / s_perp, nrm[1] / s_perp], [d[0] / s_perp, d[1] / s_perp]])
p0 = np.array([c0[0], c0[1], M0[0, 0], M0[0, 1], M0[1, 0], M0[1, 1]])

def sdist(q):
    x, y = q[:, 0], q[:, 1]
    ax = np.abs(y) - S / 2
    return np.where(ax <= 0, np.abs(x) - Rm, np.hypot(x, ax) - Rm)

def q_of(P, prm):
    cx, cy, mxx, mxy, myx, myy = prm
    dx, dy = P[:, 0] - cx, P[:, 1] - cy
    return np.stack([mxx * dx + mxy * dy, myx * dx + myy * dy], 1)

P = np.concatenate([top, bot, arc])
r0 = sdist(q_of(P, p0))
print('init rms %.3f m  max %.3f m  (n=%d)' % (np.sqrt(np.mean(r0 ** 2)), np.abs(r0).max(), len(P)))
sol = least_squares(lambda p: sdist(q_of(P, p)), p0, loss='linear')
prm = sol.x
r = sdist(q_of(P, prm))
print('fit  rms %.3f m  max %.3f m' % (np.sqrt(np.mean(r ** 2)), np.abs(r).max()))
M = np.array([[prm[2], prm[3]], [prm[4], prm[5]]])
A = np.linalg.inv(M)
print('centre px (%.2f, %.2f)' % (prm[0], prm[1]))
print('A (m->px)', np.round(A, 4))
ax = A[:, 0]; ay = A[:, 1]
print('|X axis| %.3f px/m   |Y axis| %.3f px/m   angle between %.2f deg' % (np.hypot(*ax), np.hypot(*ay), np.rad2deg(np.arccos(ax @ ay / np.hypot(*ax) / np.hypot(*ay)))))
print('Y axis direction in image: %.2f deg below +x' % np.rad2deg(np.arctan2(ay[1], ay[0])))
print('X axis direction in image: %.2f deg from +y (towards -x if negative)' % np.rad2deg(np.arctan2(-ax[0], ax[1])))
print('isotropic scale sqrt|det| %.3f px/m' % np.sqrt(abs(np.linalg.det(A))))
q = q_of(P, prm)
for nm, m in (('top', np.arange(len(P)) < len(top)), ('bot', (np.arange(len(P)) >= len(top)) & (np.arange(len(P)) < len(top) + len(bot))), ('arc', np.arange(len(P)) >= len(top) + len(bot))):
    print('  %s n=%d mean %.3f sd %.3f' % (nm, m.sum(), r[m].mean(), r[m].std()))
json.dump({'cx': float(prm[0]), 'cy': float(prm[1]), 'M': M.tolist(), 'A': A.tolist(), 'R': Rm, 'S': S,
           'rms_m': float(np.sqrt(np.mean(r ** 2)))}, open(os.path.join(OUT, 'sat_affine.json'), 'w'), indent=1)

def m2p(X, Y):
    return np.array([prm[0], prm[1]]) + A @ np.array([X, Y])

def stadium(R, n=240):
    tt = np.linspace(-np.pi / 2, np.pi / 2, n)
    tp = np.stack([R * np.cos(tt), S / 2 + R * np.sin(tt)], 1)
    bt_ = np.stack([-R * np.cos(tt), -S / 2 - R * np.sin(tt)], 1)
    return np.concatenate([tp, bt_, tp[:1]])

ov = im.copy()
for Rk, col, th_ in ((Rm, (0, 255, 255), 2), (Rm + 6 * 1.22, (255, 255, 0), 2)):
    pts = np.array([m2p(*p_) for p_ in stadium(Rk)])
    cv2.polylines(ov, [np.round(pts).astype(np.int32)], True, col, th_, cv2.LINE_AA)
for k in range(1, 6):
    pts = np.array([m2p(*p_) for p_ in stadium(Rm + k * 1.22)])
    cv2.polylines(ov, [np.round(pts).astype(np.int32)], True, (255, 255, 255), 1, cv2.LINE_AA)
for p_ in P:
    cv2.circle(ov, (int(round(p_[0])), int(round(p_[1]))), 1, (0, 0, 255), -1)
cv2.imwrite(os.path.join(OUT, 'sat_ov_track.jpg'), ov[180:540, 330:820], [cv2.IMWRITE_JPEG_QUALITY, 92])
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
