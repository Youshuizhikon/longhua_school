"""reg_aerial.py — 把其它航拍帧配准到 f_103（近正射俯拍）的像素坐标系
用法: python reg_aerial.py f_029 f_013 ...
输出: tmp/H_<name>.npy（单应矩阵：其它帧 -> f_103）、tmp/reg_<name>.jpg（叠加检查图）
"""
import cv2, numpy as np, sys, os

root = r"F:\codexworkspace\longhua_school"
V = os.path.join(root, "tmp", "vid1080")
ref = cv2.imread(os.path.join(V, "f_103.jpg"))
sift = cv2.SIFT_create(nfeatures=30000)
k1, d1 = sift.detectAndCompute(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), None)
bf = cv2.BFMatcher(cv2.NORM_L2)
print("REF f_103 kp", len(k1))
for name in sys.argv[1:]:
    img = cv2.imread(os.path.join(V, name + ".jpg"))
    k2, d2 = sift.detectAndCompute(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), None)
    m = bf.knnMatch(d2, d1, k=2)
    good = [a for a, b in m if a.distance < 0.75 * b.distance]
    src = np.float32([k2[g.queryIdx].pt for g in good])
    dst = np.float32([k1[g.trainIdx].pt for g in good])
    H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 4.0, maxIters=20000, confidence=0.999)
    inl = int(mask.sum())
    pr = cv2.perspectiveTransform(src.reshape(-1, 1, 2), H).reshape(-1, 2)
    err = np.linalg.norm(pr - dst, axis=1)[mask.ravel() == 1]
    print(f"{name} kp {len(k2)} good {len(good)} inliers {inl} err mean {err.mean():.2f} max {err.max():.2f}")
    np.save(os.path.join(root, "tmp", f"H_{name}.npy"), H)
    wp = cv2.warpPerspective(img, H, (ref.shape[1], ref.shape[0]), flags=cv2.INTER_LINEAR)
    mk = cv2.warpPerspective(np.full(img.shape[:2], 255, np.uint8), H, (ref.shape[1], ref.shape[0]))
    ov = ref.copy()
    a = (mk > 0)
    ov[a] = (0.5 * ref[a] + 0.5 * wp[a]).astype(np.uint8)
    cv2.imwrite(os.path.join(root, "tmp", f"reg_{name}.jpg"), ov, [cv2.IMWRITE_JPEG_QUALITY, 88])
