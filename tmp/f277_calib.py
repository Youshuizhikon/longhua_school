import cv2, numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
src = 'F:/codexworkspace/longhua_school/assets/refs/VID1080_277s.jpg'
img = cv2.imread(src)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
H, S, V = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
red = (((H <= 12) | (H >= 168)) & (S >= 80) & (V >= 70)).astype(np.uint8)
green = ((H >= 35) & (H <= 90) & (S >= 50) & (V >= 50)).astype(np.uint8)
red = cv2.morphologyEx(red, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
green = cv2.morphologyEx(green, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
n, lab, stats, _ = cv2.connectedComponentsWithStats(green, 8)
infield = np.zeros_like(green)
for i in range(1, n):
    x, y, w, h, a = stats[i]
    if a > 2000 and x > 690 and x + w < 1470 and y > 430 and y + h < 710:
        infield[lab == i] = 1
print('infield px', int(infield.sum()))
red_d = cv2.dilate(red, np.ones((7, 7), np.uint8))
ys, xs = np.nonzero(infield & red_d)
pin = np.stack([xs, ys], 1).astype(np.float64)
print('inner pts', len(pin))
red_b = cv2.dilate(red, np.ones((9, 9), np.uint8))
n, lab, stats, _ = cv2.connectedComponentsWithStats(red_b, 8)
best = None
for i in range(1, n):
    x, y, w, h, a = stats[i]
    if w > 700 and h > 150 and (best is None or a > stats[best, cv2.CC_STAT_AREA]):
        best = i
print('track comp', best, stats[best])
track = (lab == best).astype(np.uint8)
track = cv2.morphologyEx(track, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
cs, _ = cv2.findContours(track, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
c = max(cs, key=len)[:, 0, :].astype(np.float64)
pout = c[(c[:, 0] < 690) | (c[:, 0] > 1510)]
print('outer pts', len(pout))
def stadium(R, S=52.8, n_arc=400, n_str=400):
    t = np.linspace(-S / 2, S / 2, n_str)
    p1 = np.stack([np.full_like(t, R), t], 1)
    p2 = np.stack([np.full_like(t, -R), t[::-1]], 1)
    a = np.linspace(-np.pi / 2, np.pi / 2, n_arc)
    p3 = np.stack([R * np.cos(a), S / 2 + R * np.sin(a)], 1)
    p4 = np.stack([-R * np.cos(a), -S / 2 - R * np.sin(a)], 1)
    P = np.concatenate([p1, p3, p2, p4])
    return np.concatenate([P, np.zeros((len(P), 1))], 1)
def project(P, cam):
    Xc, Yc, h, psi, p, f = cam[:6]
    C = np.array([Xc, Yc, h])
    fw = np.array([np.cos(psi) * np.cos(p), np.sin(psi) * np.cos(p), -np.sin(p)])
    r = np.array([np.sin(psi), -np.cos(psi), 0.0])
    u = np.array([np.cos(psi) * np.sin(p), np.sin(psi) * np.sin(p), np.cos(p)])
    d = P - C
    xc = d @ r; yc = d @ u; zc = d @ fw
    return np.stack([960 + f * xc / zc, 540 - f * yc / zc], 1)
def resid(cam):
    qi = project(stadium(15.0), cam)
    qo = project(stadium(15.0 + cam[6]), cam)
    return np.concatenate([cKDTree(qi).query(pin)[0], cKDTree(qo).query(pout)[0]])
x0 = np.array([-80.0, 10.0, 150.0, 0.0, 0.6, 1270.0, 9.76])
lo = np.array([-500, -150, 40, -0.4, 0.15, 500, 5.0])
hi = np.array([50, 150, 800, 0.4, 1.3, 4000, 12.0])
sol = least_squares(resid, x0, bounds=(lo, hi), loss='soft_l1', f_scale=2.0, x_scale=[50, 20, 50, 0.05, 0.1, 300, 1.0])
print('cam', sol.x)
r = resid(sol.x)
print('rms px', float(np.sqrt(np.mean(r ** 2))), 'median', float(np.median(r)), 'nfev', sol.nfev)
dbg = img.copy()
for q in (project(stadium(15.0), sol.x), project(stadium(15.0 + sol.x[6]), sol.x)):
    cv2.polylines(dbg, [q.astype(np.int32).reshape(-1, 1, 2)], True, (0, 255, 255), 1, cv2.LINE_AA)
for q in pin:
    cv2.circle(dbg, (int(q[0]), int(q[1])), 1, (255, 0, 255), -1)
for q in pout:
    cv2.circle(dbg, (int(q[0]), int(q[1])), 1, (255, 255, 0), -1)
cv2.imwrite('F:/codexworkspace/longhua_school/tmp/f277_fit.jpg', dbg, [cv2.IMWRITE_JPEG_QUALITY, 88])
np.save('F:/codexworkspace/longhua_school/tmp/f277_cam.npy', sol.x)
