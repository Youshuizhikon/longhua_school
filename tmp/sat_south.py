# tmp/sat_south.py — 南端地面分类字符图（独立脚本，1.5 m 网格）
import sys, cv2, numpy as np
sys.path.insert(0, r'F:/codexworkspace/longhua_school/tmp')
from sat_probe import sample, H7, IMG

def amap(X0, X1, Y0, Y1, step=1.5, vmin=70):
    xs = np.arange(X0, X1 + 1e-6, step); ys = np.arange(Y0, Y1 + 1e-6, step)
    XX, YY = np.meshgrid(xs, ys, indexing='ij')
    hsv = cv2.cvtColor(sample(XX, YY), cv2.COLOR_BGR2HSV)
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
    Hi = np.linalg.inv(np.array([[H7[0], H7[1], H7[2]], [H7[3], H7[4], H7[5]], [H7[6], 0, 1]], np.float64))
    den = Hi[2, 0] * XX + Hi[2, 1] * YY + Hi[2, 2]
    px = (Hi[0, 0] * XX + Hi[0, 1] * YY + Hi[0, 2]) / den
    py = (Hi[1, 0] * XX + Hi[1, 1] * YY + Hi[1, 2]) / den
    lab[(px < 0) | (px > IMG.shape[1] - 1) | (py < 0) | (py > IMG.shape[0] - 1)] = '.'
    print('MAP step %.1f rows=X %.0f..%.0f, cols=Y %.0f..%.0f (W浅 Y灰 G绿 B蓝 R红 O棕 K暗 ?粉 .图外)' % (step, X0, X1, Y0, Y1))
    print('        ' + ''.join(('|' if abs(y % 10) < 1e-6 else ' ') for y in ys))
    print('        ' + ''.join((str(int(abs(y)) // 10 % 10) if abs(y % 10) < 1e-6 else ' ') for y in ys))
    for i, x in enumerate(xs):
        print('X %5.1f ' % x + ''.join(lab[i]))

if __name__ == '__main__':
    amap(-15, 112, 52, 116, 1.5)
