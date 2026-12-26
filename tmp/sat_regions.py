# tmp/sat_regions.py — 在地面坐标网格上对卫星图做颜色分类 + 连通域统计（量测用）
import sys, cv2, numpy as np
from scipy import ndimage
sys.path.insert(0, r'F:/codexworkspace/longhua_school/tmp')
from sat_probe import sample

def regions(name, X0, X1, Y0, Y1, step=0.25, vmin=70, min_area=1.0, show='WBRGO?K'):
    xs = np.arange(X0, X1 + 1e-6, step); ys = np.arange(Y0, Y1 + 1e-6, step)
    XX, YY = np.meshgrid(xs, ys, indexing='ij')
    c = sample(XX, YY)
    hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)
    h = hsv[..., 0].astype(int); s = hsv[..., 1].astype(int); v = hsv[..., 2].astype(int)
    ok = v >= vmin; sat = ok & (s >= 50)
    lab = np.full(h.shape, '?', dtype='<U1')
    lab[ok & (s < 50) & (v > 170)] = 'W'
    lab[ok & (s < 50) & (v <= 170)] = 'Y'
    lab[sat & (h >= 35) & (h <= 85)] = 'G'
    lab[sat & (h > 85) & (h <= 130)] = 'B'
    lab[sat & ((h <= 10) | (h >= 168))] = 'R'
    lab[sat & (h > 10) & (h < 35)] = 'O'
    lab[~ok] = 'K'
    print('REGION', name, 'X[%.1f,%.1f] Y[%.1f,%.1f]' % (X0, X1, Y0, Y1))
    for ch in show:
        m = (lab == ch)
        if m.sum() * step * step < min_area: continue
        l, n = ndimage.label(m)
        comps = []
        for i in range(1, n + 1):
            idx = np.argwhere(l == i)
            ar = len(idx) * step * step
            if ar < min_area: continue
            comps.append((ar, xs[idx[:, 0].min()], xs[idx[:, 0].max()], ys[idx[:, 1].min()], ys[idx[:, 1].max()]))
        comps.sort(reverse=True)
        print('  %s total %.0f m2: ' % (ch, m.sum() * step * step) + '; '.join('[%.1f,%.1f]x[%.1f,%.1f] %.0fm2' % (a, b, c_, d, ar) for ar, a, b, c_, d in comps[:14]))

if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('all', 'ct1'): regions('CT-1', -56, -24, -58, -16)
    if w in ('all', 'ct23'): regions('CT-2+CT-A (shadow)', -56, -24, -6, 66, vmin=30)
    if w in ('all', 'blue'): regions('BLUE', -40, -4, -122, -86)
    if w in ('all', 'field'): regions('FIELD lines', -16, 16, -30, 30, min_area=0.5, show='WY')
