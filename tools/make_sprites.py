"""Cut round seed images from the candlenut photo (run once by the developer).

Usage (from the game folder):
    python tools/make_sprites.py assets/candlenut_photo.jpg assets
To use your own photo, replace assets/candlenut_photo.jpg and adjust the
seed centres and radii below (pixels in the photo)."""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops
src, out_dir = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
SIZE = 128                                   # saved size; the game scales it down
seeds = {"candlenut_p1.png": (617, 628, 205 * 0.9),   # middle seed: warm brown
         "candlenut_p2.png": (1028, 650, 212 * 0.84)}  # right seed: grey-white speckled
for name, (x, y, r) in seeds.items():
    crop = im.crop((int(x - r), int(y - r), int(x + r), int(y + r))).resize((SIZE, SIZE), Image.LANCZOS)
    # round, soft-edged mask (drawn 4x larger, then reduced, for smooth edges)
    big = Image.new("L", (SIZE * 4, SIZE * 4), 0)
    ImageDraw.Draw(big).ellipse((4, 4, SIZE * 4 - 5, SIZE * 4 - 5), fill=255)
    mask = big.resize((SIZE, SIZE), Image.LANCZOS)
    # darker towards the rim so it reads as a ball, lit slightly from the top-left
    shade = Image.new("L", (SIZE, SIZE), 0)
    d = ImageDraw.Draw(shade)
    for i in range(SIZE // 2, 0, -1):
        t = i / (SIZE / 2)                   # 1 at the rim, 0 at the centre
        v = int(255 * (1 - 0.45 * t ** 2.2))
        cx, cy = SIZE / 2 - 8 * (1 - t), SIZE / 2 - 8 * (1 - t)
        d.ellipse((cx - i, cy - i, cx + i, cy + i), fill=v)
    shade = shade.filter(ImageFilter.GaussianBlur(3))
    lit = ImageChops.multiply(crop, Image.merge("RGB", (shade, shade, shade)))
    sprite = lit.convert("RGBA")
    sprite.putalpha(mask)
    sprite.save(f"{out_dir}/{name}")
    print("saved", name)
