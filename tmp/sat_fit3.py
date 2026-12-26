import cv2, numpy as np, os, json
from scipy.optimize import least_squares

P0 = r'F:\codexworkspace\longhua_school\assets\refs\SAT-01.png'
OUT = r'F:\codexworkspace\longhua_school\tmp'
im = cv2.imread(P0, cv2.IMREAD_COLOR)
h, w = im.shape[:2]
f = im.astype(np.float32)
B, G, R = f[..., 0], f[..., 1], f[..., 2]
tp = (2 * G - R - B) / (2 * G + R + B + 1)
# smooth along x for column scans, along y for row scans
tpx = cv2.blur(tp, (13, 1))
tpy = cv2.blur(tp, (1, 13))

def cross(profile, s_e, half=8, far=22):
    s_e = int(round(s_e))
    n = len(profile)
    lo = np.median(profile[max(0, s_e - far):max(1, s_e - half)])
    hi = np.median(profile[min(n - 1, s_e + half):min(n, s_e + far)])
    mid = 0.5 * (lo + hi)
    a, b = max(0, s_e - half), min(n - 1, s_e + half)
    seg = profile[a:b + 1]
    for i in range(len(seg) - 1):
        if (seg[i] - mid) * (seg[i + 1] - mid) <= 0 and seg[i] != seg[i + 1]:
            return a + i + (mid - seg[i]) / (seg[i + 1] - seg[i]), lo, hi
    return None

top, bot, arc = [], [], []
for x in range(525, 749):
    r_ = cross(tpx[:, x], 251 + 0.083 * (x - 540))
    if r_: top.append((x, r_[0]))
    r_ = cross(tpx[:, x], 439 + 0.122 * (x - 540))
    if r_: bot.append((x, r_[0]))
for y in range(285, 416):
    xe = 520 - 108 * np.sqrt(max(0.0, 1 - ((y - 344.5) / 95.5) ** 2))
    r_ = cross(tpy[y, :], xe)
    if r_: arc.append((r_[0], y))
top, bot, arc = map(np.array, (top, bot, arc))
print('points top %d bot %d arc %d' % (len(top), len(bot), len(arc)))

def rline(pts, it=5):
    m = np.ones(len(pts), bool)
    for _ in range(it):
        k, b = np.polyfit(pts[m, 0], pts[m, 1], 1)
        r = pts[:, 1] - (k * pts[:, 0] + b)
        m = np.abs(r) < 2.5 * r[m].std()
    return k, b, m.sum(), r[m].std()

kt, bt, nt, sdt = rline(top)
kb, bb, nb, sdb = rline(bot)
print('top slope %.5f (%.2f deg) y(540)=%.2f y(720)=%.2f n=%d sd=%.2f' % (kt, np.rad2deg(np.arctan(kt)), kt * 540 + bt, kt * 720 + bt, nt, sdt))
print('bot slope %.5f (%.2f deg) y(540)=%.2f y(720)=%.2f n=%d sd=%.2f' % (kb, np.rad2deg(np.arctan(kb)), kb * 540 + bb, kb * 720 + bb, nb, sdb))
for x in (540, 600, 660, 720):
    print('  separation at x=%d: %.2f px' % (x, (kb * x + bb) - (kt * x + bt)))

th = 0.5 * (np.arctan(kt) + np.arctan(kb))
d = np.array([np.cos(th), np.sin(th)])
nrm = np.array([-np.sin(th), np.cos(th)])
sep = (np.array([0.0, (kb - kt) * 600 + bb - bt])) @ nrm
s_perp = sep / 30.0
apex = arc[np.argmin(arc @ d)]
print('axis tilt %.2f deg  separation %.2f px -> %.3f px/m  apex (%.1f, %.1f)' % (np.rad2deg(th), sep, s_perp, apex[0], apex[1]))

Rm, S = 15.0, 52.8

def sdist(q):
    x, y = q[:, 0], q[:, 1]
    ax = np.abs(y) - S / 2
    return np.where(ax <= 0, np.abs(x) - Rm, np.hypot(x, ax) - Rm)

P = np.concatenate([top, bot, arc])
nT, nB = len(top), len(bot)

def q_aff(P, prm):
    cx, cy, mxx, mxy, myx, myy = prm
    dx, dy = P[:, 0] - cx, P[:, 1] - cy
    return np.stack([mxx * dx + mxy * dy, myx * dx + myy * dy], 1)

c0 = apex + (S / 2 + Rm) * s_perp * d
M0 = np.array([[nrm[0] / s_perp, nrm[1] / s_perp], [d[0] / s_perp, d[1] / s_perp]])
p0 = np.array([c0[0], c0[1], M0[0, 0], M0[0, 1], M0[1, 0], M0[1, 1]])
r0 = sdist(q_aff(P, p0))
print('affine init rms %.3f m max %.3f m' % (np.sqrt(np.mean(r0 ** 2)), np.abs(r0).max()))
sol = least_squares(lambda p: sdist(q_aff(P, p)), p0)
pa = sol.x
ra = sdist(q_aff(P, pa))
Ma = np.array([[pa[2], pa[3]], [pa[4], pa[5]]])
Aa = np.linalg.inv(Ma)
print('AFFINE rms %.3f m max %.3f m  centre (%.1f, %.1f)' % (np.sqrt(np.mean(ra ** 2)), np.abs(ra).max(), pa[0], pa[1]))
print('  |X axis| %.3f px/m  |Y axis| %.3f px/m  angle %.2f deg  Y dir %.2f deg  X dir %.2f deg from +y' % (
    np.hypot(*Aa[:, 0]), np.hypot(*Aa[:, 1]), np.rad2deg(np.arccos(Aa[:, 0] @ Aa[:, 1] / np.hypot(*Aa[:, 0]) / np.hypot(*Aa[:, 1]))),
    np.rad2deg(np.arctan2(Aa[1, 1], Aa[0, 1])), np.rad2deg(np.arctan2(-Aa[0, 0], Aa[1, 0]))))
for nm, sl in (('top', slice(0, nT)), ('bot', slice(nT, nT + nB)), ('arc', slice(nT + nB, None))):
    print('   %s mean %.3f sd %.3f' % (nm, ra[sl].mean(), ra[sl].std()))

# homography
def q_hom(P, hh):
    x, y = P[:, 0], P[:, 1]
    den = hh[6] * x + hh[7] * y + 1.0
    return np.stack([(hh[0] * x + hh[1] * y + hh[2]) / den, (hh[3] * x + hh[4] * y + hh[5]) / den], 1)

h0 = np.array([Ma[0, 0], Ma[0, 1], -(Ma[0, 0] * pa[0] + Ma[0, 1] * pa[1]),
               Ma[1, 0], Ma[1, 1], -(Ma[1, 0] * pa[0] + Ma[1, 1] * pa[1]), 0.0, 0.0])
solh = least_squares(lambda hh: sdist(q_hom(P, hh)), h0, x_scale=[1e-2, 1e-2, 1e1, 1e-2, 1e-2, 1e1, 1e-5, 1e-5])
hh = solh.x
rh = sdist(q_hom(P, hh))
print('HOMOG  rms %.3f m max %.3f m  h31 %.3e h32 %.3e' % (np.sqrt(np.mean(rh ** 2)), np.abs(rh).max(), hh[6], hh[7]))
for nm, sl in (('top', slice(0, nT)), ('bot', slice(nT, nT + nB)), ('arc', slice(nT + nB, None))):
    print('   %s mean %.3f sd %.3f' % (nm, rh[sl].mean(), rh[sl].std()))

# local scale of the homography at a few image points (px per metre, along image x and y)
def hscale(x, y, e=1.0):
    q0 = q_hom(np.array([[x, y]]), hh)[0]
    qx = q_hom(np.array([[x + e, y]]), hh)[0]
    qy = q_hom(np.array([[x, y + e]]), hh)[0]
    return 1.0 / np.hypot(*(qx - q0)), 1.0 / np.hypot(*(qy - q0))
for (x, y) in ((420, 350), (700, 360), (1000, 400), (1400, 500), (700, 100), (700, 900), (100, 300)):
    sx, sy = hscale(x, y)
    print('  local scale at (%4d,%4d): %.3f px/m along x, %.3f along y' % (x, y, sx, sy))

# court check (teal court corners, approx)
crn = np.array([[395, 65], [585, 68], [586, 155], [396, 150]], float)
qc = q_hom(crn, hh)
print('court under H: length %.2f m  width %.2f m' % (np.hypot(*(qc[1] - qc[0])), np.hypot(*(qc[3] - qc[0]))))
qc = q_aff(crn, pa)
print('court under affine: length %.2f m  width %.2f m' % (np.hypot(*(qc[1] - qc[0])), np.hypot(*(qc[3] - qc[0]))))

json.dump({'affine': {'c': pa[:2].tolist(), 'M': Ma.tolist(), 'A': Aa.tolist(), 'rms': float(np.sqrt(np.mean(ra ** 2)))},
           'homog': {'h': hh.tolist(), 'rms': float(np.sqrt(np.mean(rh ** 2)))}, 'R': Rm, 'S': S},
          open(os.path.join(OUT, 'sat_fit.json'), 'w'), indent=1)

# overlays
def m2p_aff(X, Y):
    return np.array([pa[0], pa[1]]) + Aa @ np.array([X, Y])

def stadium(R, n=240):
    tt = np.linspace(-np.pi / 2, np.pi / 2, n)
    tp_ = np.stack([R * np.cos(tt), S / 2 + R * np.sin(tt)], 1)
    bt_ = np.stack([-R * np.cos(tt), -S / 2 - R * np.sin(tt)], 1)
    return np.concatenate([tp_, bt_, tp_[:1]])

def draw(ov, m2p, col_in, col_out):
    for Rk, col, th_ in ((Rm, col_in, 2), (Rm + 6 * 1.22, col_out, 2)):
        pts = np.array([m2p(*p_) for p_ in stadium(Rk)])
        cv2.polylines(ov, [np.round(pts).astype(np.int32)], True, col, th_, cv2.LINE_AA)
    for k in range(1, 6):
        pts = np.array([m2p(*p_) for p_ in stadium(Rm + k * 1.22)])
        cv2.polylines(ov, [np.round(pts).astype(np.int32)], True, (255, 255, 255), 1, cv2.LINE_AA)

ov = im.copy()
for p_ in P:
    cv2.circle(ov, (int(round(p_[0])), int(round(p_[1]))), 1, (0, 0, 255), -1)
draw(ov, m2p_aff, (0, 255, 255), (255, 255, 0))

def m2p_hom(X, Y):
    Hm = np.array([[hh[0], hh[1], hh[2]], [hh[3], hh[4], hh[5]], [hh[6], hh[7], 1.0]])
    v = np.linalg.inv(Hm) @ np.array([X, Y, 1.0])
    return v[:2] / v[2]

ov2 = im.copy()
for p_ in P:
    cv2.circle(ov2, (int(round(p_[0])), int(round(p_[1]))), 1, (0, 0, 255), -1)
draw(ov2, m2p_hom, (0, 255, 255), (255, 255, 0))
cv2.imwrite(os.path.join(OUT, 'sat_ov_aff.jpg'), ov[180:560, 330:1120], [cv2.IMWRITE_JPEG_QUALITY, 92])
cv2.imwrite(os.path.join(OUT, 'sat_ov_hom.jpg'), ov2[180:560, 330:1120], [cv2.IMWRITE_JPEG_QUALITY, 92])
