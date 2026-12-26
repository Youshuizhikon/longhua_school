import cv2, numpy as np, os
P0 = r'F:\codexworkspace\longhua_school\assets\refs\SAT-01.png'
im = cv2.imread(P0, cv2.IMREAD_COLOR).astype(np.float32)
lum = im.mean(axis=2)
rows = np.arange(300, 400)
prof = np.zeros(1467)
for x in range(1467):
    ys = np.clip((rows + (x - 650) * 0.105).astype(int), 0, 1050)
    prof[x] = lum[ys, x].mean()
sm = np.convolve(prof, np.ones(5) / 5, mode='same')
print('stripe analysis (window centre -> dominant period px)')
for c in range(520, 880, 30):
    seg = sm[c - 45:c + 45]
    seg = seg - np.polyval(np.polyfit(np.arange(len(seg)), seg, 2), np.arange(len(seg)))
    sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
    fr = np.fft.rfftfreq(len(seg))
    m = (fr > 1 / 40) & (fr < 1 / 10)
    k = int(np.argmax(sp * m))
    if 0 < k < len(sp) - 1:
        a, b, d = np.log(sp[k - 1] + 1e-9), np.log(sp[k] + 1e-9), np.log(sp[k + 1] + 1e-9)
        den = a - 2 * b + d
        off = 0.5 * (a - d) / den if abs(den) > 1e-9 else 0.0
    else:
        off = 0.0
    per = 1.0 / ((k + off) / len(seg))
    print('  x=%d  period %.2f px  (contrast sd %.2f)' % (c, per, seg.std()))
print('lane lines, top straight: column window -> autocorrelation peak spacing')
for c in range(545, 745, 25):
    seg = lum[212:256, c - 20:c + 21].mean(axis=1)
    seg = seg - seg.mean()
    ac = np.correlate(seg, seg, 'full')[len(seg) - 1:]
    ac = ac / ac[0]
    k = 3 + int(np.argmax(ac[3:16]))
    print('  x=%d  spacing %d px  (ac %.2f)' % (c, k, ac[k]))
