import cv2, numpy as np, os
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

top = np.array([(x, cross(tpx[:, x], 251 + 0.0847 * (x - 540))) for x in range(525, 749)])
bot = np.array([(x, cross(tpx[:, x], 437 + 0.1232 * (x - 540))) for x in range(525, 749)])
for nm, pts in (('top', top), ('bot', bot)):
    print(nm)
    for lo, hi in ((525, 560), (560, 600), (600, 640), (640, 680), (680, 720), (720, 749)):
        m = (pts[:, 0] >= lo) & (pts[:, 0] < hi)
        k, b = np.polyfit(pts[m, 0], pts[m, 1], 1)
        r = pts[m, 1] - (k * pts[m, 0] + b)
        print('   x[%d,%d) n=%d slope %.4f (%.2f deg)  y(lo)=%.1f  sd %.2f' % (lo, hi, m.sum(), k, np.rad2deg(np.arctan(k)), k * lo + b, r.std()))
    # residual of the global fit in bins
    k, b = np.polyfit(pts[:, 0], pts[:, 1], 1)
    r = pts[:, 1] - (k * pts[:, 0] + b)
    print('   global slope %.4f; binned residuals:' % k, ' '.join('%d:%+.2f' % (lo, r[(pts[:, 0] >= lo) & (pts[:, 0] < lo + 20)].mean()) for lo in range(525, 749, 20)))

# enhanced crop of the second court (in shadow)
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32)
hsv[..., 2] = np.clip((hsv[..., 2] / 255.0) ** 0.42 * 255.0, 0, 255)
enh = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
c = enh[50:230, 660:1010]
c = cv2.resize(c, None, fx=2.6, fy=2.6, interpolation=cv2.INTER_CUBIC)
for x in range(680, 1010, 20):
    X = int((x - 660) * 2.6)
    cv2.line(c, (X, 0), (X, c.shape[0] - 1), (0, 255, 255), 1)
    cv2.putText(c, str(x), (X + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
for y in range(60, 230, 20):
    Y = int((y - 50) * 2.6)
    cv2.line(c, (0, Y), (c.shape[1] - 1, Y), (0, 255, 255), 1)
    cv2.putText(c, str(y), (2, Y - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
cv2.imwrite(os.path.join(OUT, 'sat_z_court2.jpg'), c, [cv2.IMWRITE_JPEG_QUALITY, 90])
