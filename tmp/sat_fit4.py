import cv2, numpy as np, os, json
from scipy.optimize import least_squares

P0 = r'F:\codexworkspace\longhua_school\assets\refs\SAT-01.png'
OUT = r'F:\codexworkspace\longhua_school\tmp'
im = cv2.imread(P0, cv2.IMREAD_COLOR)
f = im.astype(np.float32)
B, G, R = f[..., 0], f[..., 1], f[..., 2]
tp = (2 * G - R - B) / (2 * G + R + B + 1)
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
            return a + i + (mid - seg[i]) / (seg[i + 1] - seg[i])
    return None

top, bot, arc = [], [], []
for x in range(540, 749):
    r_ = cross(tpx[:, x], 251 + 0.0847 * (x - 540))
    if r_: top.append((x, r_))
    r_ = cross(tpx[:, x], 437 + 0.1232 * (x - 540))
    if r_: bot.append((x, r_))
for y in range(285, 416):
    xe = 520 - 108 * np.sqrt(max(0.0, 1 - ((y - 344.5) / 95.5) ** 2))
    r_ = cross(tpy[y, :], xe)
    if r_: arc.append((r_, y))
top, bot, arc = map(np.array, (top, bot, arc))
P = np.concatenate([top, bot, arc])
nT, nB = len(top), len(bot)
print('points top %d bot %d arc %d' % (len(top), len(bot), len(arc)))

Rm, S = 15.0, 52.8

def sdist(q):
    x, y = q[:, 0], q[:, 1]
    ax = np.abs(y) - S / 2
    return np.where(ax <= 0, np.abs(x) - Rm, np.hypot(x, ax) - Rm)

def q_h7(P, hh):
    x, y = P[:, 0], P[:, 1]
    den = hh[6] * x + 1.0
    return np.stack([(hh[0] * x + hh[1] * y + hh[2]) / den, (hh[3] * x + hh[4] * y + hh[5]) / den], 1)

# initial guess: similarity, 6.8 px/m, tilt 6 deg, centre (697, 360)
th = np.deg2rad(6.0)
s = 6.6
M0 = np.array([[-np.sin(th) / s, np.cos(th) / s], [np.cos(th) / s, np.sin(th) / s]])
c0 = np.array([697.0, 360.0])
h0 = np.array([M0[0, 0], M0[0, 1], -(M0[0, 0] * c0[0] + M0[0, 1] * c0[1]), M0[1, 0], M0[1, 1], -(M0[1, 0] * c0[0] + M0[1, 1] * c0[1]), 0.0])
sol = least_squares(lambda hh: sdist(q_h7(P, hh)), h0, x_scale=[1e-2, 1e-2, 1e1, 1e-2, 1e-2, 1e1, 1e-5])
hh = sol.x
rh = sdist(q_h7(P, hh))
print('H7 rms %.3f m max %.3f m  h31 %.4e' % (np.sqrt(np.mean(rh ** 2)), np.abs(rh).max(), hh[6]))
for nm, sl in (('top', slice(0, nT)), ('bot', slice(nT, nT + nB)), ('arc', slice(nT + nB, None))):
    print('   %s mean %.3f sd %.3f' % (nm, rh[sl].mean(), rh[sl].std()))

Hm = np.array([[hh[0], hh[1], hh[2]], [hh[3], hh[4], hh[5]], [hh[6], 0.0, 1.0]])
Hi = np.linalg.inv(Hm)

def m2p(X, Y):
    v = Hi @ np.array([X, Y, 1.0])
    return v[:2] / v[2]

def hscale(x, y, e=1.0):
    q0 = q_h7(np.array([[x, y]]), hh)[0]
    qx = q_h7(np.array([[x + e, y]]), hh)[0]
    qy = q_h7(np.array([[x, y + e]]), hh)[0]
    return 1.0 / np.hypot(*(qx - q0)), 1.0 / np.hypot(*(qy - q0))

print('local scale (px/m) along image x / along image y:')
for (x, y) in ((100, 350), (420, 350), (500, 350), (700, 360), (900, 370), (1000, 400), (1200, 450), (1400, 500), (490, 110), (700, 100), (700, 900), (300, 800)):
    sx, sy = hscale(x, y)
    print('  (%4d,%4d): %.3f / %.3f   ratio %.3f' % (x, y, sx, sy, sx / sy))

print('track centre px', np.round(m2p(0, 0), 1), ' left apex', np.round(m2p(0, -S / 2 - Rm), 1), ' right apex', np.round(m2p(0, S / 2 + Rm), 1))
print('track centre px', np.round(m2p(0, 0), 1), ' left apex', np.round(m2p(0, -S / 2 - Rm), 1), ' right apex', np.round(m2p(0, S / 2 + Rm), 1))
for nm, pt in (('pitch centre circle', (684.5, 359.3)), ('pitch left goal line', (507.3, 352.0)), ('pitch right goal line', (869.0, 372.0)),
               ('court TL', (395, 65)), ('court TR', (585, 68)), ('court BL', (396, 150)), ('court BR', (586, 155))):
    q = q_h7(np.array([pt], float), hh)[0]
    print('  %-22s px %s -> metric X %.2f  Y %.2f' % (nm, pt, q[0], q[1]))
qc = q_h7(np.array([[395, 65], [585, 68], [586, 155], [396, 150]], float), hh)
print('court length %.2f m  width %.2f m' % (np.hypot(*(qc[1] - qc[0])), np.hypot(*(qc[3] - qc[0]))))
json.dump({'h7': hh.tolist(), 'rms': float(np.sqrt(np.mean(rh ** 2))), 'R': Rm, 'S': S}, open(os.path.join(OUT, 'sat_h7.json'), 'w'), indent=1)

def stadium(R, n=240):
    tt = np.linspace(-np.pi / 2, np.pi / 2, n)
    tp_ = np.stack([R * np.cos(tt), S / 2 + R * np.sin(tt)], 1)
    bt_ = np.stack([-R * np.cos(tt), -S / 2 - R * np.sin(tt)], 1)
    return np.concatenate([tp_, bt_, tp_[:1]])

ov = im.copy()
for p_ in P:
    cv2.circle(ov, (int(round(p_[0])), int(round(p_[1]))), 1, (0, 0, 255), -1)
for Rk, col, th_ in ((Rm, (0, 255, 255), 2), (Rm + 6 * 1.22, (255, 255, 0), 2)):
    pts = np.array([m2p(*p_) for p_ in stadium(Rk)])
    cv2.polylines(ov, [np.round(pts).astype(np.int32)], True, col, th_, cv2.LINE_AA)
for k in range(1, 6):
    pts = np.array([m2p(*p_) for p_ in stadium(Rm + k * 1.22)])
    cv2.polylines(ov, [np.round(pts).astype(np.int32)], True, (255, 255, 255), 1, cv2.LINE_AA)
for X in range(-60, 110, 10):
    p1, p2 = m2p(X, -112), m2p(X, 118)
    cv2.line(ov, tuple(np.round(p1).astype(int)), tuple(np.round(p2).astype(int)), (0, 200, 0), 1, cv2.LINE_AA)
for Y in range(-110, 120, 10):
    p1, p2 = m2p(-60, Y), m2p(108, Y)
    cv2.line(ov, tuple(np.round(p1).astype(int)), tuple(np.round(p2).astype(int)), (0, 200, 0), 1, cv2.LINE_AA)
    p = m2p(-58, Y)
    cv2.putText(ov, '%d' % Y, (int(p[0]) + 2, int(p[1]) - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 2)
    cv2.putText(ov, '%d' % Y, (int(p[0]) + 2, int(p[1]) - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
for X in range(-60, 110, 10):
    p = m2p(X, -108)
    cv2.putText(ov, '%d' % X, (int(p[0]) + 2, int(p[1]) - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 2)
    cv2.putText(ov, '%d' % X, (int(p[0]) + 2, int(p[1]) - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
cv2.imwrite(os.path.join(OUT, 'sat_overlay.jpg'), ov, [cv2.IMWRITE_JPEG_QUALITY, 88])
cv2.imwrite(os.path.join(OUT, 'sat_ov_h7.jpg'), ov[180:560, 330:1120], [cv2.IMWRITE_JPEG_QUALITY, 92])
