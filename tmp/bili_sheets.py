import cv2, json, os
from PIL import Image, ImageDraw, ImageFont
src = r"F:\codexworkspace\longhua_school\tmp\bili_video.mp4"
cap = cv2.VideoCapture(src)
fps = cap.get(cv2.CAP_PROP_FPS)
n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
dur = n / fps if fps else 0
info = {"fps": fps, "frames": n, "w": w, "h": h, "duration": round(dur, 1)}
try:
    font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
except Exception:
    font = ImageFont.load_default()
step = 5.0
times = []
t = 1.0
while t < dur:
    times.append(t)
    t += step
cols, tw, th = 5, 384, 216
per = 20
sheets = []
for si in range(0, len(times), per):
    chunk = times[si:si + per]
    rows = (len(chunk) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 24)), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for i, tt in enumerate(chunk):
        cap.set(cv2.CAP_PROP_POS_MSEC, tt * 1000.0)
        ok, fr = cap.read()
        if not ok:
            continue
        im = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
        im.thumbnail((tw - 4, th - 4))
        x = (i % cols) * tw + (tw - im.width) // 2
        y = (i // cols) * (th + 24) + (th - im.height) // 2
        sheet.paste(im, (x, y))
        d.text(((i % cols) * tw + 6, (i // cols) * (th + 24) + th + 2), "%ds" % int(tt), fill=(255, 235, 120), font=font)
    out = r"F:\codexworkspace\longhua_school\tmp\bili_sheet_%d.jpg" % (si // per + 1)
    sheet.save(out, quality=85)
    sheets.append(out)
info["sheets"] = sheets
info["samples"] = len(times)
print("BILI " + json.dumps(info, ensure_ascii=False))
