import cv2, numpy as np, os, sys
OUT = r'F:\codexworkspace\longhua_school\tmp'
im = cv2.imread(os.path.join(OUT, 'ortho_clean.png'))
SPP, X0, Y0 = 6.0, -62.0, -114.0
args = sys.argv[1:]
u0, v0, u1, v1, z, name = int(args[0]), int(args[1]), int(args[2]), int(args[3]), float(args[4]), args[5]
c = im[v0:v1, u0:u1]
c = cv2.resize(c, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC)
for Y in range(int(np.ceil((u0 / SPP + Y0) / 10) * 10), int(u1 / SPP + Y0) + 1, 10):
    X_ = int(round(((Y - Y0) * SPP - u0) * z))
    cv2.line(c, (X_, 0), (X_, c.shape[0] - 1), (0, 255, 255), 1)
    cv2.putText(c, 'Y%+d' % Y, (X_ + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 2)
    cv2.putText(c, 'Y%+d' % Y, (X_ + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
for X in range(int(np.ceil((v0 / SPP + X0) / 10) * 10), int(v1 / SPP + X0) + 1, 10):
    Y_ = int(round(((X - X0) * SPP - v0) * z))
    cv2.line(c, (0, Y_), (c.shape[1] - 1, Y_), (0, 255, 255), 1)
    cv2.putText(c, 'X%+d' % X, (2, Y_ - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 2)
    cv2.putText(c, 'X%+d' % X, (2, Y_ - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
cv2.imwrite(os.path.join(OUT, name), c, [cv2.IMWRITE_JPEG_QUALITY, 90])
print('ok', name, c.shape)
