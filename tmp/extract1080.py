import cv2, os, glob, time
from PIL import Image, ImageDraw, ImageFont

root = r"F:\codexworkspace\longhua_school"
refs = os.path.join(root, "assets", "refs")
cands = [p for p in glob.glob(os.path.join(refs, "*.mp4")) if "360p" not in os.path.basename(p)]
assert cands, "no 1080p file"
src = cands[0]
print("SRC", os.path.basename(src), os.path.getsize(src), flush=True)

out = os.path.join(root, "tmp", "vid1080")
os.makedirs(out, exist_ok=True)
for f in glob.glob(os.path.join(out, "*.jpg")):
    os.remove(f)

cap = cv2.VideoCapture(src)
w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
step = max(1, int(round(fps)))
print("SPEC %dx%d fps=%.3f frames=%d dur=%.2f step=%d" % (w, h, fps, n, n / fps if fps else 0, step), flush=True)

t0 = time.time()
names = []
i = 0
while True:
    ok, fr = cap.read()
    if not ok:
        break
    if i % step == 0:
        sec = i // step
        name = "f_%03d.jpg" % sec
        cv2.imwrite(os.path.join(out, name), fr, [cv2.IMWRITE_JPEG_QUALITY, 92])
        names.append((name, sec))
    i += 1
cap.release()
print("EXTRACTED %d frames, decoded %d, %.1fs" % (len(names), i, time.time() - t0), flush=True)

try:
    font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 16)
except Exception:
    font = ImageFont.load_default()

cols, rows = 8, 6
tw, th, lab = 240, 135, 20
per = cols * rows
sheets = []
for si in range(0, len(names), per):
    chunk = names[si:si + per]
    rws = (len(chunk) + cols - 1) // cols
    sh = Image.new("RGB", (cols * tw, rws * (th + lab)), (20, 20, 20))
    d = ImageDraw.Draw(sh)
    for k, (name, sec) in enumerate(chunk):
        x0 = (k % cols) * tw; y0 = (k // cols) * (th + lab)
        im = Image.open(os.path.join(out, name)).convert("RGB")
        im.thumbnail((tw - 4, th - 4))
        sh.paste(im, (x0 + (tw - im.width) // 2, y0 + (th - im.height) // 2))
        d.text((x0 + 4, y0 + th + 1), "%ds" % sec, fill=(255, 235, 120), font=font)
    p = os.path.join(root, "tmp", "sheet1080_%d.jpg" % (si // per + 1))
    sh.save(p, quality=85)
    sheets.append(os.path.basename(p))
print("SHEETS", len(sheets), sheets, flush=True)
