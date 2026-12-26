from PIL import Image
im = Image.open(r"C:/Users/USER\.minimax\v2\assets\2026\12\18\22-29-53-874-asset_20261218-222953-874_45a989eb1c6a_87758b9d-browser-screenshot.png").convert("RGB")
print("SIZE", im.size)
c = im.crop((330, 250, 1230, 830))
c = c.resize((int(c.width * 1.4), int(c.height * 1.4)), Image.LANCZOS)
c.save(r"F:\codexworkspace\longhua_school\tmp\gmaps_z18_clean_crop.jpg", quality=92)
print("CROP", c.size)
