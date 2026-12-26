import sys, json
img = r"F:\codexworkspace\longhua_school\assets\refs\WEB_SZEB_11_4446458.jpg"
out = {"img": img}
try:
    import cv2
    out["cv2"] = cv2.__version__
    im = cv2.imread(img)
    out["shape"] = None if im is None else list(im.shape)
    det = cv2.QRCodeDetector()
    data, pts, _ = det.detectAndDecode(im)
    out["qr_data"] = data
    out["qr_pts"] = None if pts is None else pts.tolist()
    if not data:
        try:
            ok, decoded, pts2, _ = det.detectAndDecodeMulti(im)
            out["qr_multi"] = {"ok": bool(ok), "data": [d for d in (decoded or [])]}
        except Exception as e:
            out["qr_multi_err"] = str(e)
except Exception as e:
    out["cv2_err"] = repr(e)
print("PYOUT " + json.dumps(out, ensure_ascii=False))
