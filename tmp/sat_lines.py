import cv2, numpy as np, os
P0 = r'F:\codexworkspace\longhua_school\assets\refs\SAT-01.png'
im = cv2.imread(P0, cv2.IMREAD_COLOR).astype(np.float32)
lum = im.mean(axis=2)

def prof(name, arr, off, axis):
    # arr: 1D profile; find local maxima
    s = arr.copy()
    k = 9
    sm = np.convolve(s, np.ones(3) / 3, mode='same')
    bg = np.convolve(s, np.ones(k) / k, mode='same')
    d = sm - bg
    pk = [i for i in range(2, len(s) - 2) if d[i] > 0 and d[i] >= d[i - 1] and d[i] >= d[i + 1] and d[i] > 0.35 * d.max()]
    print(name, 'peaks at', [int(off + i) for i in pk])
    print('   vals', ' '.join('%d:%.0f' % (off + i, s[i]) for i in range(0, len(s), 2)))

# top straight: average over x, profile along y
for x0, x1 in ((540, 700), (440, 520)):
    p = lum[200:272, x0:x1].mean(axis=1)
    prof('top x%d-%d' % (x0, x1), p, 200, 'y')
for x0, x1 in ((540, 700), (440, 520)):
    p = lum[440:525, x0:x1].mean(axis=1)
    prof('bot x%d-%d' % (x0, x1), p, 440, 'y')
# apex: profile along x at y band
p = lum[345:365, 360:440].mean(axis=0)
prof('apex y345-365', p, 360, 'x')
# arc: radial profile from the centre (533,358) at angle 180 deg
cx, cy = 533.0, 358.0
for ang in (180, 150, 210):
    a = np.deg2rad(ang)
    rr = np.arange(95, 175, 0.5)
    xs = cx + rr * np.cos(a); ys = cy + rr * np.sin(a)
    v = cv2.remap(lum, xs.astype(np.float32).reshape(1, -1), ys.astype(np.float32).reshape(1, -1), cv2.INTER_LINEAR)[0]
    print('radial ang', ang, ' '.join('%.1f:%.0f' % (r, v[i]) for i, r in enumerate(rr) if i % 2 == 0))
