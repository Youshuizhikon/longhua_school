# -*- coding: utf-8 -*-
"""BLUE_CT 判读：地面坐标 0.25 m 网格采样原生卫星图，输出
   1) 蓝面逐行左右边界（1 m 步长）
   2) 蓝面内白线得分（V - 大核中值）逐行/逐列均值与峰值
   3) 0.5 m/字符 的线型字符图
用法: python sat_blue3.py [X0 X1 Y0 Y1]
"""
import sys, json
import cv2
import numpy as np

ROOT = r'F:/codexworkspace/longhua_school'
img = cv2.imread(ROOT + '/assets/refs/SAT-01.png')
j = json.load(open(ROOT + '/tmp/sat_h7.json'))
h = j['h7'] if isinstance(j, dict) and 'h7' in j else (j if isinstance(j, list) else j['h'])
Hm = np.array([[h[0], h[1], h[2]], [h[3], h[4], h[5]], [h[6], 0.0, 1.0]], dtype=np.float64)
Hi = np.linalg.inv(Hm)


def g2p(X, Y):
    X = np.asarray(X, dtype=np.float64)
    Y = np.asarray(Y, dtype=np.float64)
    den = Hi[2, 0] * X + Hi[2, 1] * Y + Hi[2, 2]
    return (Hi[0, 0] * X + Hi[0, 1] * Y + Hi[0, 2]) / den, (Hi[1, 0] * X + Hi[1, 1] * Y + Hi[1, 2]) / den


def sample(XX, YY):
    mx, my = g2p(XX, YY)
    return cv2.remap(img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC,
                     borderMode=cv2.BORDER_REPLICATE)


def peaks(a, thr, min_gap=3):
    """a: 1-D 得分；返回 (idx, value) 列表，按局部极大且 >= thr"""
    out = []
    n = len(a)
    for i in range(1, n - 1):
        if a[i] >= thr and a[i] >= a[i - 1] and a[i] >= a[i + 1]:
            if out and i - out[-1][0] < min_gap:
                if a[i] > out[-1][1]:
                    out[-1] = (i, float(a[i]))
            else:
                out.append((i, float(a[i])))
    return out


def main():
    a = [float(v) for v in sys.argv[1:5]]
    X0, X1, Y0, Y1 = a if len(a) == 4 else (-42.0, -6.0, -122.0, -88.0)
    st = 0.25
    xs = np.arange(X0, X1 + 1e-6, st)
    ys = np.arange(Y0, Y1 + 1e-6, st)
    XX, YY = np.meshgrid(xs, ys, indexing='ij')       # 行=X, 列=Y
    bgr = sample(XX, YY)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    Hh, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    blue = (Hh >= 95) & (Hh <= 130) & (S >= 40) & (V >= 50)
    # 蓝面内的白线得分：V 减去 9 m 窗口中值
    k = int(round(9.0 / st)) | 1
    med = cv2.medianBlur(V.astype(np.uint8), 5).astype(np.float32)
    med = cv2.blur(med, (k, k))
    score = (V - med) * blue
    print('grid step %.2f m  rows(X)=%d cols(Y)=%d  blue frac=%.3f' % (st, len(xs), len(ys), blue.mean()))
    print('--- blue rows: X, Ymin, Ymax, width (1 m step) ---')
    for i in range(0, len(xs), 4):
        m = blue[i]
        if m.sum() < 3:
            print('X=%7.2f  (none)' % xs[i]); continue
        idx = np.where(m)[0]
        print('X=%7.2f  Y[%7.2f, %7.2f]  w=%5.2f  n=%d' % (xs[i], ys[idx[0]], ys[idx[-1]], ys[idx[-1]] - ys[idx[0]], m.sum()))
    print('--- blue cols: Y, Xmin, Xmax, height (1 m step) ---')
    for jx in range(0, len(ys), 4):
        m = blue[:, jx]
        if m.sum() < 3:
            print('Y=%7.2f  (none)' % ys[jx]); continue
        idx = np.where(m)[0]
        print('Y=%7.2f  X[%7.2f, %7.2f]  h=%5.2f  n=%d' % (ys[jx], xs[idx[0]], xs[idx[-1]], xs[idx[-1]] - xs[idx[0]], m.sum()))
    # 行列均值（只在蓝面内）
    cnt_r = blue.sum(axis=1).astype(np.float32)
    cnt_c = blue.sum(axis=0).astype(np.float32)
    rm = np.where(cnt_r > 8, score.sum(axis=1) / np.maximum(cnt_r, 1), 0)
    cm = np.where(cnt_c > 8, score.sum(axis=0) / np.maximum(cnt_c, 1), 0)
    print('--- row score (lines along Y, at const X) peaks ---')
    pr = peaks(rm, max(3.0, rm.max() * 0.45))
    print(' '.join('X=%.2f(%.1f)' % (xs[i], v) for i, v in pr))
    print('--- col score (lines along X, at const Y) peaks ---')
    pc = peaks(cm, max(3.0, cm.max() * 0.45))
    print(' '.join('Y=%.2f(%.1f)' % (ys[i], v) for i, v in pc))
    # 字符图：0.5 m/字符
    print('--- ascii line map (row=X from %.1f down, col=Y from %.1f right; step 0.5 m) ---' % (X0, Y0))
    hdr = '        ' + ''.join(('%d' % (abs(int(round(ys[c]))) // 10 % 10)) if c % 4 == 0 else ' ' for c in range(0, len(ys), 2))
    print(hdr)
    t1, t2 = max(8.0, float(score.max()) * 0.45), max(4.0, float(score.max()) * 0.25)
    for i in range(0, len(xs), 2):
        row = []
        for c in range(0, len(ys), 2):
            s = score[i:i + 2, c:c + 2].max()
            b = blue[i:i + 2, c:c + 2].any()
            if b:
                row.append('#' if s >= t1 else ('+' if s >= t2 else '.'))
            else:
                row.append(' ' if V[i:i + 2, c:c + 2].mean() < 90 else ',')
        print('X=%6.1f %s' % (xs[i], ''.join(row)))
    # 蓝面内的颜色统计（判断是哪种蓝）
    if blue.sum() > 0:
        hb = bgr[blue].reshape(-1, 3).mean(axis=0)
        print('blue mean BGR =', np.round(hb, 1), ' mean HSV =', np.round(hsv[blue].reshape(-1, 3).mean(axis=0), 1))


if __name__ == '__main__':
    main()
