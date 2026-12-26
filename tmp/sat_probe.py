# tmp/sat_probe.py — 沿地面剖面线对卫星图取样，输出颜色分段（原生分辨率，双线性）
import sys, cv2, numpy as np
H7 = [-0.018638264298306183, 0.1809919984143918, -52.216084900673366,
      0.17282008690670062, 0.023472373403358837, -125.37288910153137, 0.00022512745916679813]
SRC = r'F:/codexworkspace/longhua_school/assets/refs/SAT-01.png'
IMG = cv2.imread(SRC, cv2.IMREAD_COLOR)
Hm = np.array([[H7[0], H7[1], H7[2]], [H7[3], H7[4], H7[5]], [H7[6], 0, 1]], np.float64)
Hinv = np.linalg.inv(Hm)

def sample(X, Y):
    X = np.asarray(X, np.float64); Y = np.asarray(Y, np.float64)
    den = Hinv[2, 0] * X + Hinv[2, 1] * Y + Hinv[2, 2]
    px = ((Hinv[0, 0] * X + Hinv[0, 1] * Y + Hinv[0, 2]) / den).astype(np.float32)
    py = ((Hinv[1, 0] * X + Hinv[1, 1] * Y + Hinv[1, 2]) / den).astype(np.float32)
    if X.ndim == 2:
        return cv2.remap(IMG, px, py, cv2.INTER_LINEAR)
    return cv2.remap(IMG, px.reshape(-1, 1), py.reshape(-1, 1), cv2.INTER_LINEAR).reshape(-1, 3)

def cls(bgr):
    hsv = cv2.cvtColor(np.uint8([[bgr]]), cv2.COLOR_BGR2HSV)[0, 0]
    h, s, v = int(hsv[0]), int(hsv[1]), int(hsv[2])
    if v < 70: return 'K'
    if s < 50 and v > 170: return 'W'
    if s < 50: return 'Y'
    if 35 <= h <= 85: return 'G'
    if 85 < h <= 130: return 'B'
    if h <= 10 or h >= 168: return 'R'
    if 10 < h < 35: return 'O'
    return '?'

def probe(name, p0, p1, step=0.1):
    p0 = np.array(p0, float); p1 = np.array(p1, float)
    L = float(np.linalg.norm(p1 - p0)); n = int(L / step) + 1
    t = np.linspace(0, 1, n)
    pts = p0[None, :] + (p1 - p0)[None, :] * t[:, None]
    c = sample(pts[:, 0], pts[:, 1])
    lab = [cls(x) for x in c]
    runs = []; s = 0
    for i in range(1, n + 1):
        if i == n or lab[i] != lab[s]:
            a = pts[s]; b = pts[i - 1]
            runs.append('%s[%.1f,%.1f]-(%.1f,%.1f) %.1fm' % (lab[s], a[0], a[1], b[0], b[1], (i - s) * step))
            s = i
    print('PROBE', name, 'len %.1f' % L)
    print('   ' + ' | '.join(runs))

if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    P = {
     'field_X_at_Y0.75':  ((-23, 0.75), (23, 0.75)),
     'field_Y_at_X1.25':  ((1.25, -50), (1.25, 50)),
     'ct1_X_at_Y-35.5':   ((-56, -35.5), (-24, -35.5)),
     'ct1_Y_at_X-37.5':   ((-37.5, -56), (-37.5, -16)),
     'ct2_X_at_Y16':      ((-50, 16), (-24, 16)),
     'ct2_Y_at_X-37.5':   ((-37.5, -4), (-37.5, 36)),
     'ctA_X_at_Y46':      ((-50, 46), (-24, 46)),
     'ctA_Y_at_X-37.5':   ((-37.5, 26), (-37.5, 66)),
     'blue_X_at_Y-104':   ((-40, -104), (-4, -104)),
     'blue_Y_at_X-22':    ((-22, -122), (-22, -86)),
    }
    for k, (a, b) in P.items():
        if which == 'all' or which in k:
            probe(k, a, b)

# ---- 追加：白线峰值检测 + 点位判读 ----
from scipy import ndimage as _ndi

def peaks(name, p0, p1, step=0.05, win=31, thr=7):
    p0 = np.array(p0, float); p1 = np.array(p1, float)
    L = float(np.linalg.norm(p1 - p0)); n = int(L / step) + 1
    t = np.linspace(0, 1, n)
    pts = p0[None, :] + (p1 - p0)[None, :] * t[:, None]
    c = sample(pts[:, 0], pts[:, 1]).astype(np.float32)
    v = c.max(axis=1)
    hp = v - _ndi.median_filter(v, size=win, mode='nearest')
    out = []; i = 0
    while i < n:
        if hp[i] > thr:
            j = i
            while j < n and hp[j] > thr: j += 1
            k = i + int(np.argmax(hp[i:j]))
            out.append('(%.1f,%.1f)+%d' % (pts[k, 0], pts[k, 1], round(float(hp[k]))))
            i = j
        else:
            i += 1
    print('PEAKS', name, ' '.join(out) if out else '(none)')

def points(name, pts):
    c = sample([p[0] for p in pts], [p[1] for p in pts])
    print('POINTS', name)
    for p, b in zip(pts, c):
        print('   (%.1f,%.1f) %s rgb=(%d,%d,%d)' % (p[0], p[1], cls(b), b[2], b[1], b[0]))

if __name__ == '__main__' and sys.argv[1] == 'map':
    ascii_map(-55, 135, -122, 116, 2.5)
elif __name__ == '__main__' and sys.argv[1] == 'peaks':
    peaks('field_Y_at_X-5 (N end)', (-5, -30), (-5, -12))
    peaks('field_X_at_Y-22 (N penalty)', (-15, -22), (15, -22))
    peaks('field_Y_at_X-0.25 (N goal)', (-0.25, -30), (-0.25, -23))
    peaks('field_X_at_Y-25.5 (goal area)', (-9, -25.5), (9, -25.5))
    peaks('field_Y_at_X-0.25 (center)', (-0.25, -8), (-0.25, 8))
    peaks('field_X_at_Y0.0 (center circle)', (-8, 0.0), (8, 0.0))
    peaks('field_Y_at_X5 (S end)', (5, 12), (5, 30))
    peaks('ct1_Y_at_X-35.7 (court center)', (-35.7, -53), (-35.7, -20))
    peaks('ct1_X_at_Y-36.65', (-46, -36.65), (-26, -36.65))
elif __name__ == '__main__' and sys.argv[1] == 'points':
    points('plaza/grove/roads', [(-25, -90), (-25, -50), (15, -90), (15, -50), (0, -90), (0, -48), (-10, -80), (10, -60), (0, -66),
            (30, 20), (55, 20), (0, 96), (30, 92), (60, 90), (-40, 65), (-40, 80), (-30, -94), (0, -88.7), (50, -78.7),
            (30, 40), (60, 40), (85, 50), (95, -40), (95, 0), (-40, -15), (-26, -10), (-26, 20), (-10, -44), (0, -44),
            (50, 90), (50, 100), (105, 0), (110, -30), (-20, -70), (10, -52), (-45, -36.65), (-47, -36.65), (-50, -36.65), (-53, -50)])
