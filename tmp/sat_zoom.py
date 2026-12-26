import cv2, numpy as np, os, sys
P0 = r'F:\codexworkspace\longhua_school\assets\refs\SAT-01.png'
OUT = r'F:\codexworkspace\longhua_school\tmp'
im = cv2.imread(P0, cv2.IMREAD_COLOR)
h, w = im.shape[:2]

def zoom(x0, y0, x1, y1, z, name, step=20):
    c = im[y0:y1, x0:x1]
    c = cv2.resize(c, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC)
    for x in range(x0 - x0 % step + step, x1, step):
        X = int((x - x0) * z)
        cv2.line(c, (X, 0), (X, c.shape[0] - 1), (0, 255, 255), 1)
        cv2.putText(c, str(x), (X + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 2)
        cv2.putText(c, str(x), (X + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
    for y in range(y0 - y0 % step + step, y1, step):
        Y = int((y - y0) * z)
        cv2.line(c, (0, Y), (c.shape[1] - 1, Y), (0, 255, 255), 1)
        cv2.putText(c, str(y), (2, Y - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 2)
        cv2.putText(c, str(y), (2, Y - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
    cv2.imwrite(os.path.join(OUT, name), c, [cv2.IMWRITE_JPEG_QUALITY, 90])

args = sys.argv[1:]
zoom(int(args[0]), int(args[1]), int(args[2]), int(args[3]), float(args[4]), args[5], int(args[6]) if len(args) > 6 else 20)
print('ok', args)
