from PIL import Image
im = Image.open(r"C:/Users/USER\.minimax\v2\assets\2026\12\18\22-26-29-319-asset_20261218-222629-319_08a5368a5848_450bb517-browser-screenshot.png").convert("RGB")
a = im.crop((780, 200, 1240, 500)); a = a.resize((a.width * 2, a.height * 2), Image.LANCZOS); a.save(r"F:\codexworkspace\longhua_school\tmp\gm_north.jpg", quality=92)
b = im.crop((700, 440, 1160, 700)); b = b.resize((b.width * 2, b.height * 2), Image.LANCZOS); b.save(r"F:\codexworkspace\longhua_school\tmp\gm_south.jpg", quality=92)
print("OK", a.size, b.size)
