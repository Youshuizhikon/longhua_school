import sys, cv2, numpy as np
src = sys.argv[1]
x0, y0, x1, y1 = [int(v) for v in sys.argv[2:6]]
zoom = float(sys.argv[6]); out = sys.argv[7]
step = int(sys.argv[8]) if len(sys.argv) > 8 else 50
lift = float(sys.argv[9]) if len(sys.argv) > 9 else 0.0
img = cv2.imread(src, cv2.IMREAD_COLOR)
crop = img[y0:y1, x0:x1]
if lift > 0:
    f = np.power(crop.astype(np.float32) / 255.0, lift)
    u8 = np.clip(f * 255, 0, 255).astype(np.uint8)
    lab = cv2.cvtColor(u8, cv2.COLOR_BGR2LAB)
    lab[:, :, 0] = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8)).apply(lab[:, :, 0])
    crop = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
im = cv2.resize(crop, None, fx=zoom, fy=zoom, interpolation=cv2.INTER_CUBIC)
if step > 0:
    for gx in range((x0 // step + 1) * step, x1, step):
        px = int((gx - x0) * zoom)
        cv2.line(im, (px, 0), (px, im.shape[0] - 1), (0, 255, 255), 1)
        cv2.putText(im, str(gx), (px + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
    for gy in range((y0 // step + 1) * step, y1, step):
        py = int((gy - y0) * zoom)
        cv2.line(im, (0, py), (im.shape[1] - 1, py), (0, 255, 255), 1)
        cv2.putText(im, str(gy), (2, py - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
cv2.imwrite(out, im, [cv2.IMWRITE_JPEG_QUALITY, 90])
print('out', im.shape)
