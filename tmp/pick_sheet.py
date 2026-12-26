"""pick_sheet.py — 候选选帧的联系表（带帧号标注）
用法: python pick_sheet.py <out_prefix> <cols> <idx> <idx> ...
"""
import cv2, numpy as np, sys, os

root = r"F:\codexworkspace\longhua_school"
V = os.path.join(root, "tmp", "vid1080")
out = sys.argv[1]
cols = int(sys.argv[2])
idx = [int(v) for v in sys.argv[3:]]
tw, th = 480, 270
rows = (len(idx) + cols - 1) // cols
sheet = np.zeros((rows * th, cols * tw, 3), np.uint8)
for n, i in enumerate(idx):
    im = cv2.imread(os.path.join(V, f"f_{i:03d}.jpg"))
    im = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
    r, c = divmod(n, cols)
    cv2.rectangle(im, (0, 0), (150, 26), (0, 0, 0), -1)
    cv2.putText(im, f"f_{i:03d} {i}s", (4, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2, cv2.LINE_AA)
    sheet[r * th:(r + 1) * th, c * tw:(c + 1) * tw] = im
p = f"{out}.jpg"
cv2.imwrite(p, sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])
print("OK", p, sheet.shape)
