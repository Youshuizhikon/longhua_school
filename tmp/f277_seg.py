import cv2, numpy as np
src = 'F:/codexworkspace/longhua_school/assets/refs/VID1080_277s.jpg'
out = 'F:/codexworkspace/longhua_school/tmp/f277_seg.jpg'
img = cv2.imread(src)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
H, S, V = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
red = (((H <= 12) | (H >= 168)) & (S >= 80) & (V >= 70)).astype(np.uint8)
green = ((H >= 35) & (H <= 90) & (S >= 50) & (V >= 50)).astype(np.uint8)
red = cv2.morphologyEx(red, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
green = cv2.morphologyEx(green, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
n, lab, stats, cent = cv2.connectedComponentsWithStats(red, 8)
lr = lab[680, 700]
print('red comp', lr, 'area', stats[lr, cv2.CC_STAT_AREA], 'bbox', stats[lr, :4])
track = (lab == lr).astype(np.uint8)
ng, labg, statsg, centg = cv2.connectedComponentsWithStats(green, 8)
lg = labg[600, 1000]
print('green comp', lg, 'area', statsg[lg, cv2.CC_STAT_AREA], 'bbox', statsg[lg, :4])
infield = (labg == lg).astype(np.uint8)
dbg = img.copy()
cs, _ = cv2.findContours(track, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
cv2.drawContours(dbg, cs, -1, (255, 255, 0), 1)
cs2, _ = cv2.findContours(infield, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
cv2.drawContours(dbg, cs2, -1, (255, 0, 255), 1)
for x in range(0, 1920, 100):
    cv2.line(dbg, (x, 0), (x, 1079), (0, 255, 255), 1)
    cv2.putText(dbg, str(x), (x + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
for y in range(0, 1080, 100):
    cv2.line(dbg, (0, y), (1919, y), (0, 255, 255), 1)
    cv2.putText(dbg, str(y), (2, y - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
cv2.imwrite(out, dbg, [cv2.IMWRITE_JPEG_QUALITY, 88])
np.save('F:/codexworkspace/longhua_school/tmp/f277_track.npy', track)
np.save('F:/codexworkspace/longhua_school/tmp/f277_infield.npy', infield)
print('saved')
