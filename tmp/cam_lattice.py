import cv2, numpy as np, json, os
ROOT = r'F:\codexworkspace\longhua_school'
h7 = json.load(open(os.path.join(ROOT, 'tmp', 'sat_h7.json')))['h7']
fit = json.load(open(os.path.join(ROOT, 'tmp', 'sat_fit.json')))
H7 = np.array([[h7[0], h7[1], h7[2]], [h7[3], h7[4], h7[5]], [h7[6], 0.0, 1.0]])
h8 = fit['homog']['h']
H8 = np.array([[h8[0], h8[1], h8[2]], [h8[3], h8[4], h8[5]], [h8[6], h8[7], 1.0]])

def decompose(H, cx, cy, name):
    G = np.linalg.inv(H)
    g1, g2, g3 = G[:, 0], G[:, 1], G[:, 2]
    def w(f):
        Ki = np.array([[1 / f, 0,0 - cx / f], [0, 1 / f, -cy / f], [0, 0, 1.0]])
        return Ki.T @ Ki
    fs = np.linspace(200, 8000, 7801)
    c12 = np.array([g1 @ w(f) @ g2 for f in fs])
    c11 = np.array([g1 @ w(f) @ g1 for f in fs])
    c22 = np.array([g2 @ w(f) @ g2 for f in fs])
    def roots(v):
        idx = np.where(np.sign(v[:-1]) * np.sign(v[1:]) <= 0)[0]
        out = []
        for i in idx:
            t = v[i] / (v[i] - v[i + 1])
            out.append(fs[i] + t * (fs[i + 1] - fs[i]))
        return out
    r12, rdd = roots(c12), roots(c11 - c22)
    print('== %s  pp=(%.0f,%.0f)' % (name, cx, cy))
    print('   f from orthogonality:', ['%.0f' % r for r in r12], '  f from equal-norm:', ['%.0f' % r for r in rdd])
    for f in r12 + rdd:
        K = np.array([[f, 0, cx], [0, f, cy], [0, 0, 1.0]])
        Ki = np.linalg.inv(K)
        a, b = Ki @ g1, Ki @ g2
        s1, s2 = np.linalg.norm(a), np.linalg.norm(b)
        r1, r2 = a / s1, b / s2
        r3 = np.cross(r1, r2)
        t = (Ki @ g3) / s1
        R = np.stack([r1, r2, r3], 1)
        C = -R.T @ t
        vn = K @ (-r3)
        vn = vn[:2] / vn[2]
        ang = np.degrees(np.arccos(np.clip(r1 @ r2, -1, 1)))
        print('   f=%6.0f  |r1|/|r2|=%.4f  angle(r1,r2)=%.2f deg  cam C=(X %.1f, Y %.1f, Z %.1f)  nadir img=(%.0f,%.0f)' % (f, s1 / s2, ang, C[0], C[1], C[2], vn[0], vn[1]))
    return

cx, cy = 1467 / 2.0, 1051 / 2.0
decompose(H7, cx, cy, 'H7 (h32=0)')
decompose(H8, cx, cy, 'H8 (full)')

# ground->image Jacobian at a few points for H7, and displacement field for a candidate camera
def img2ground(H, x, y):
    v = H @ np.array([x, y, 1.0]); return v[:2] / v[2]
def jac(H, x, y, e=1.0):
    p0 = img2ground(H, x, y); px = img2ground(H, x + e, y); py = img2ground(H, x, y + e)
    return np.array([[px[0] - p0[0], py[0] - p0[0]], [px[1] - p0[1], py[1] - p0[1]]])

# lattice analysis of the white-grid blocks
im = cv2.imread(os.path.join(ROOT, 'assets', 'refs', 'SAT-01.png')).astype(np.float32)
lum = im.mean(2)
def lattice(x0, y0, x1, y1, name):
    c = lum[y0:y1, x0:x1]
    m = cv2.blur(c, (31, 31)); s = np.sqrt(cv2.blur((c - m) ** 2, (31, 31)) + 1.0)
    n = np.clip((c - m) / s, -2.5, 2.5)
    win = np.outer(np.hanning(n.shape[0]), np.hanning(n.shape[1]))
    F = np.fft.fft2(n * win)
    A = np.fft.fftshift(np.fft.ifft2(np.abs(F) ** 2).real)
    A /= A.max()
    cy_, cx_ = A.shape[0] // 2, A.shape[1] // 2
    A2 = A.copy(); A2[cy_ - 4:cy_ + 5, cx_ - 4:cx_ + 5] = 0
    pk = []
    for _ in range(12):
        iy, ix = np.unravel_index(np.argmax(A2), A2.shape)
        if A2[iy, ix] < 0.06: break
        pk.append((ix - cx_, iy - cy_, A2[iy, ix]))
        yy, xx = np.ogrid[:A2.shape[0], :A2.shape[1]]
        A2[(xx - ix) ** 2 + (yy - iy) ** 2 < 36] = 0
    print('== lattice %s  crop x[%d,%d] y[%d,%d]' % (name, x0, x1, y0, y1))
    J = jac(H7, 0.5 * (x0 + x1), 0.5 * (y0 + y1))
    Ji = np.linalg.inv(J)
    for (dx, dy, v) in pk[:8]:
        g = J @ np.array([dx, dy], float)
        print('   peak img (%+4d,%+4d) corr %.2f  -> ground vec (%.2f, %.2f) m  |.|=%.2f m  dir %.1f deg' % (dx, dy, v, g[0], g[1], np.hypot(*g), np.degrees(np.arctan2(g[1], g[0]))))
    # angle between the two strongest non-collinear peaks
    if len(pk) >= 2:
        a = np.array(pk[0][:2], float)
        for (dx, dy, v) in pk[1:]:
            b = np.array([dx, dy], float)
            if abs(a @ b) / (np.linalg.norm(a) * np.linalg.norm(b)) < 0.8:
                ga, gb = J @ a, J @ b
                ang = np.degrees(np.arccos(abs(ga @ gb) / (np.linalg.norm(ga) * np.linalg.norm(gb))))
                print('   two primitive vectors: img %s and %s -> ground angle %.1f deg' % (a, b, ang))
                break
lattice(1140, 100, 1310, 270, 'block1 upper')
lattice(1090, 600, 1200, 900, 'block2')
lattice(640, 540, 730, 700, 'podium roof')
