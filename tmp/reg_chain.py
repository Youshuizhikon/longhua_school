"""reg_chain.py — 链式配准：相邻帧/相近视角帧之间的地面单应，累乘到 f_103 坐标系
用法: python reg_chain.py "a>b" "b>c" ...   （a>b 表示 a 的像素坐标映射到 b 的像素坐标）
输出: tmp/Hc_<a>_<b>.npy；打印内点数与重投影误差
"""
import cv2, numpy as np, sys, os

root = r"F:\codexworkspace\longhua_school"
V = os.path.join(root, "tmp", "vid1080")
sift = cv2.SIFT_create(nfeatures=30000)
bf = cv2.BFMatcher(cv2.NORM_L2)
cache = {}


def feats(name):
    if name not in cache:
        img = cv2.imread(os.path.join(V, name + ".jpg"))
        cache[name] = sift.detectAndCompute(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), None)
    return cache[name]


for edge in sys.argv[1:]:
    a, b = edge.split(">")
    ka, da = feats(a)
    kb, db = feats(b)
    m = bf.knnMatch(da, db, k=2)
    good = [x for x, y in m if x.distance < 0.75 * y.distance]
    src = np.float32([ka[g.queryIdx].pt for g in good])
    dst = np.float32([kb[g.trainIdx].pt for g in good])
    H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 3.0, maxIters=20000, confidence=0.999)
    if H is None:
        print(edge, "FAILED")
        continue
    inl = int(mask.sum())
    pr = cv2.perspectiveTransform(src.reshape(-1, 1, 2), H).reshape(-1, 2)
    err = np.linalg.norm(pr - dst, axis=1)[mask.ravel() == 1]
    # 内点在两幅图中的分布范围，用来判断约束是否充分
    s_in = src[mask.ravel() == 1]
    d_in = dst[mask.ravel() == 1]
    print(f"{edge}: good {len(good)} inliers {inl} err {err.mean():.2f} src[{s_in.min(axis=0).astype(int)}..{s_in.max(axis=0).astype(int)}] dst[{d_in.min(axis=0).astype(int)}..{d_in.max(axis=0).astype(int)}]")
    np.save(os.path.join(root, "tmp", f"Hc_{a}_{b}.npy"), H)
