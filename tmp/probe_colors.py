import cv2, numpy as np, json, os
ROOT = r'F:\codexworkspace\longhua_school'
im = cv2.imread(os.path.join(ROOT, 'assets', 'refs', 'SAT-01.png'))
h = json.load(open(os.path.join(ROOT, 'tmp', 'sat_h7.json')))['h7']
Hm = np.array([[h[0], h[1], h[2]], [h[3], h[4], h[5]], [h[6], 0.0, 1.0]])
Hi = np.linalg.inv(Hm)
def g2p(X, Y):
    den = Hi[2, 0] * X + Hi[2, 1] * Y + Hi[2, 2]
    return (Hi[0, 0] * X + Hi[0, 1] * Y + Hi[0, 2]) / den, (Hi[1, 0] * X + Hi[1, 1] * Y + Hi[1, 2]) / den
def p2g(x, y):
    den = h[6] * x + 1.0
    return (h[0] * x + h[1] * y + h[2]) / den, (h[3] * x + h[4] * y + h[5]) / den
pts = {
 'T1roof': (-32.0, 62.0), 'B1roof': (27.0, 52.0), 'B2roof': (46.6, 71.2), 'B3roof': (75.7, 75.0),
 'STRIP': (-24.4, 56.6), 'P2salmon': (47.5, 4.5), 'P1': (82.5, -19.0), 'P3': (63.0, 35.0),
 'W1': (102.0, -20.0), 'N1': (-32.0, -78.0), 'N2': (38.0, -86.0), 'CANOPY': (28.5, 2.0),
 'track': (-18.5, 0.0), 'infield': (0.0, 0.0), 'CT2': (-37.5, 16.0), 'CT1': (-37.5, -36.0),
 'WH': (-37.5, -10.5), 'roadS': (30.0, 95.0), 'roadE': (-40.5, 73.0), 'greenS': (10.0, 88.0),
 'gapB1B2': (30.0, 68.0), 'north': (-20.0, -100.0), 'west': (-50.0, 20.0),
}
print('size', im.shape)
for name, (X, Y) in pts.items():
    x, y = g2p(X, Y)
    xi, yi = int(round(x)), int(round(y))
    if 6 <= xi < im.shape[1] - 6 and 6 <= yi < im.shape[0] - 6:
        win = im[yi - 5:yi + 6, xi - 5:xi + 6].reshape(-1, 3).astype(np.float32)
        b, g, r = win.mean(0)
        hsv = cv2.cvtColor(np.uint8([[[b, g, r]]]), cv2.COLOR_BGR2HSV)[0, 0]
        print('%-9s X=%6.1f Y=%6.1f px=(%4d,%4d) RGB=(%3d,%3d,%3d) HSV=(%3d,%3d,%3d) sd=%4.1f' % (
            name, X, Y, xi, yi, r, g, b, hsv[0], hsv[1], hsv[2], win.std(0).mean()))
    else:
        print('%-9s outside px=(%.0f,%.0f)' % (name, x, y))
flat = im.reshape(-1, 3)
q = (flat // 32).astype(np.int32)
key = q[:, 0] * 64 + q[:, 1] * 8 + q[:, 2]
cnt = np.bincount(key, minlength=512)
ys, xs = np.mgrid[0:im.shape[0], 0:im.shape[1]]
xs = xs.ravel(); ys = ys.ravel()
print('--- top color bins (32-step) ---')
for k in np.argsort(-cnt)[:26]:
    m = key == k
    b, g, r = flat[m].mean(0)
    hsv = cv2.cvtColor(np.uint8([[[b, g, r]]]), cv2.COLOR_BGR2HSV)[0, 0]
    mx, my = xs[m].mean(), ys[m].mean()
    gx, gy = p2g(mx, my)
    print('n=%7d RGB=(%3d,%3d,%3d) HSV=(%3d,%3d,%3d) meanpx=(%4d,%4d) ground=(%6.1f,%6.1f)' % (
        cnt[k], r, g, b, hsv[0], hsv[1], hsv[2], mx, my, gx, gy))
