from PIL import Image
im = Image.open(r"C:/Users/USER\.minimax\v2\assets\2026\12\18\22-31-51-605-asset_20261218-223151-605_f30f7eaf566b_bff85110-browser-screenshot.png").convert("RGB")
c = im.crop((330, 150, 1230, 780))
c = c.resize((int(c.width * 1.4), int(c.height * 1.4)), Image.LANCZOS)
c.save(r"F:\codexworkspace\longhua_school\tmp\gm_campus_z18.jpg", quality=92)
print("CROP", c.size)
