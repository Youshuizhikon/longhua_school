import os
from PIL import Image
src = r"C:/Users/USER\.minimax\v2\assets\2026\12\18\22-26-29-319-asset_20261218-222629-319_08a5368a5848_450bb517-browser-screenshot.png"
im = Image.open(src).convert("RGB")
print("SIZE", im.size)
crop = im.crop((420, 180, 1565, 900))
crop = crop.resize((crop.width * 1, crop.height * 1), Image.LANCZOS)
out = r"F:\codexworkspace\longhua_school\tmp\gmaps_z18_crop.jpg"
crop.save(out, quality=92)
print("CROP", out, crop.size)
