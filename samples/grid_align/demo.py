"""Draws random boards, gives the aligner a selection that is off by up to
8 px in position and size, and checks it recovers the exact grid.
Run:  python demo.py      (needs numpy and Pillow)"""
import random
import time

from PIL import Image, ImageDraw

from grid_align import refine_region

PALETTES = [((240, 217, 181), (181, 136, 99)), ((238, 238, 210), (118, 150, 86)),
            ((222, 227, 230), (140, 162, 173)), ((232, 235, 239), (125, 135, 150))]


def board_image(x, y, size, light, dark, w=900, h=760):
    img = Image.new("RGB", (w, h), (38, 36, 33))
    d = ImageDraw.Draw(img)
    q = size / 8
    for r in range(8):
        for c in range(8):
            x0, y0 = round(x + c * q), round(y + r * q)
            x1, y1 = round(x + (c + 1) * q), round(y + (r + 1) * q)
            d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=light if (r + c) % 2 == 0 else dark)
            if random.random() < 0.4:                     # a "piece" in some squares
                m = q * 0.25
                d.ellipse([x0 + m, y0 + m, x1 - m, y1 - m],
                          fill=random.choice([(250, 250, 250), (20, 20, 20)]))
    return img


random.seed(7)
worst, total, n = 0, 0.0, 40
for _ in range(n):
    size = random.randint(320, 640)
    x, y = random.randint(20, 900 - size - 20), random.randint(20, 760 - size - 20)
    img = board_image(x, y, size, *random.choice(PALETTES))
    guess = (x + random.randint(-8, 8), y + random.randint(-8, 8), size + random.randint(-8, 8))
    t = time.perf_counter()
    got = refine_region(img, guess, search=10)
    total += time.perf_counter() - t
    worst = max(worst, max(abs(a - b) for a, b in zip(got, (x, y, size))))

print(f"{n} boards, worst error after alignment: {worst}px, {total / n * 1000:.0f} ms each")
assert worst <= 1
