import os, json
from PIL import Image, ImageDraw, ImageFont
src = r"F:\codexworkspace\longhua_school\tmp\sznews_stage"
out = r"F:\codexworkspace\longhua_school\tmp\sznews_stage_sheet.jpg"
files = sorted(f for f in os.listdir(src) if f.lower().endswith((".jpg", ".jpeg", ".png")))
cols, tw, th = 6, 300, 210
rows = (len(files) + cols - 1) // cols
sheet = Image.new("RGB", (cols * tw, rows * (th + 24)), (28, 28, 28))
d = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 17)
except Exception:
    font = ImageFont.load_default()
info = []
for i, f in enumerate(files):
    w = h = 0
    try:
        im = Image.open(os.path.join(src, f)).convert("RGB")
        w, h = im.size
        im.thumbnail((tw - 8, th - 8))
        x = (i % cols) * tw + (tw - im.width) // 2
        y = (i // cols) * (th + 24) + (th - im.height) // 2
        sheet.paste(im, (x, y))
    except Exception as e:
        pass
    d.text(((i % cols) * tw + 6, (i // cols) * (th + 24) + th + 2), "%02d  %dx%d" % (i + 1, w, h), fill=(255, 235, 120), font=font)
    info.append("%02d %s %dx%d" % (i + 1, f, w, h))
sheet.save(out, quality=84)
print("SHEET " + json.dumps({"out": out, "size": list(sheet.size), "n": len(files), "files": info}, ensure_ascii=False))
