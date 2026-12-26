import cv2, numpy as np

img = cv2.imread(r"F:\codexworkspace\longhua_school\tmp\vid1080\f_103.jpg")
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

def clean_largest(mask, k=21, min_area=60000):
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((k, k), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask)
    if n <= 1:
        return None
    i = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    if stats[i, cv2.CC_STAT_AREA] < min_area:
        return None
    return (lab == i).astype(np.uint8)

def extremes(m, name):
    ys, xs = np.nonzero(m)
    top = ys.min(); bot = ys.max(); lef = xs.min(); rig = xs.max()
    def near(vals, ref, tol):
        sel = np.abs(vals - ref) <= tol
        return float(vals[sel].mean()) if sel.any() else float(ref)
    print("%s bbox x %d..%d y %d..%d area %d" % (name, lef, rig, top, bot, len(xs)))
    print("%s  top (%.1f,%d)  bottom (%.1f,%d)  left (%d,%.1f)  right (%d,%.1f)" % (
        name, near(xs, 0, 0) if False else float(xs[ys <= top + 4].mean()), top,
        float(xs[ys >= bot - 4].mean()), bot,
        lef, float(ys[xs <= lef + 4].mean()),
        rig, float(ys[xs >= rig - 4].mean())))
    return lef, rig, top, bot

grass = cv2.inRange(hsv, (33, 70, 115), (47, 165, 205))
m = clean_largest(grass, 25)
ext = extremes(m, "INFIELD_B") if m is not None else None

red = cv2.inRange(hsv, (0, 60, 90), (12, 255, 255)) | cv2.inRange(hsv, (170, 60, 90), (180, 255, 255))
if m is not None:
    dil = cv2.dilate(m, np.ones((191, 191), np.uint8))
    band = cv2.morphologyEx(red & dil, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    # 只保留与内场膨胀后直接相邻的最大红色连通块
    n, lab, stats, _ = cv2.connectedComponentsWithStats(band)
    i = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    b = (lab == i).astype(np.uint8)
    extremes(b, "TRACK_B_RED")
    for yy in (300, 400, 500, 600, 700, 800):
        row = np.nonzero(b[yy])[0]
        if len(row):
            print("TRACK row y=%d x %d..%d (width %d)" % (yy, row.min(), row.max(), row.max() - row.min()))
