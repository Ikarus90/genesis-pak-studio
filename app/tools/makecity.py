#!/usr/bin/env python3
"""Cidade noturna em pixel art 16 bits (arranha-ceus de vidro azul-petroleo, silhuetas escuras). Original. 320x180."""
import random, sys
from PIL import Image, ImageDraw
W, H = 320, 180
rnd = random.Random(1992)
BAYER = [[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
def mix(a, b, f): return tuple(int(x + (y - x) * f) for x, y in zip(a, b))
def dith(y, x, f, steps=5):          # quantised, ordered-dither blend factor
    q = f * (steps - 1); i = int(q); fr = q - i
    return (i + (1 if fr > (BAYER[y & 3][x & 3] + .5) / 16 else 0)) / (steps - 1)
img = Image.new('RGB', (W, H)); d = ImageDraw.Draw(img)
HOR = 140
# --- sky
for y in range(H):
    f = min(1, y / HOR)
    for x in range(W):
        d.point((x, y), mix((4, 6, 26), (14, 52, 96), dith(y, x, f ** 1.3, 7)))
for _ in range(40): d.point((rnd.randrange(W), rnd.randrange(50)), (90, 120, 190))

def tower(x, top, w, base, glass_top, glass_bot, lit_ratio, warm_ratio, setback=True, dim=1.0):
    h = base - top
    for yy in range(top, base):
        f = (yy - top) / max(1, h)
        for xx in range(x, x + w):
            d.point((xx, yy), mix(glass_top, glass_bot, dith(yy, xx, min(1, f * 1.45), 7)))
    # lateral shading (right side darker) + lit left edge
    d.rectangle((x + w - max(3, w // 7), top, x + w - 1, base), fill=mix(glass_bot, (2, 6, 18), .55))
    d.line((x, top, x, base), fill=mix(glass_top, (200, 240, 255), .45))
    # mullions: vertical lines every 6 px
    for xx in range(x + 5, x + w - 2, 6): d.line((xx, top, xx, base), fill=mix(glass_bot, (2, 6, 18), .35))
    # window grid (1px windows on a 3x3 lattice)
    for yy in range(top + 6, base - 2, 3):
        f = (yy - top) / max(1, h)
        for xx in range(x + 2, x + w - 3, 3):
            r = rnd.random()
            if r < lit_ratio:
                warm = rnd.random() < warm_ratio * (1.2 - f)
                col = (250, 178, 96) if warm else (96, 190, 214)
                col = mix(col, (4, 10, 30), min(.55, f * .6) if not warm else f * .25)
                d.point((xx, yy), col)
                if warm and rnd.random() < .5: d.point((xx + 1, yy), mix(col, (4, 10, 30), .35))
            elif r < lit_ratio + .35:
                d.point((xx, yy), mix(glass_bot, (2, 6, 18), .5))
    # rooftop crown + setback block
    d.rectangle((x - 1, top - 2, x + w, top), fill=mix(glass_top, (210, 240, 255), .35))
    if setback:
        sw = w // 2; sx = x + (w - sw) // 2; sh = rnd.randint(8, 16)
        for yy in range(top - sh, top - 2):
            d.line((sx, yy, sx + sw, yy), fill=mix(glass_top, glass_bot, .25))
        d.line((sx, top - sh, sx + sw, top - sh), fill=(190, 230, 250))
        for xx in range(sx + 3, sx + sw - 2, 3): d.point((xx, top - sh + 3), (250, 178, 96))
        if rnd.random() < .7: d.line((sx + sw // 2, top - sh - 9, sx + sw // 2, top - sh), fill=(120, 170, 200)); d.point((sx + sw // 2, top - sh - 10), (255, 70, 70))

# --- far layer: pale, hazy towers
for x, w, top in ((-6, 36, 40), (120, 40, 34), (200, 34, 52), (262, 44, 30)):
    tower(x, top, w, HOR + 4, (24, 64, 108), (8, 22, 52), .18, .0, True)
for y in range(70, HOR):                                  # haze veil
    for x in range(W):
        f = (y - 70) / (HOR - 70)
        if BAYER[y & 3][x & 3] < f * 9:
            c = img.getpixel((x, y)); d.point((x, y), mix(c, (20, 70, 120), .35))
# --- main towers
specs = [(18, 28, 56, (34, 112, 146), (6, 22, 52)), (86, 14, 54, (40, 128, 160), (6, 24, 54)),
         (146, 46, 56, (30, 104, 138), (5, 20, 48)), (212, 36, 50, (36, 118, 152), (6, 24, 54)), (270, 24, 56, (32, 108, 142), (5, 20, 50))]
for x, top, w, gt, gb in specs: tower(x, top, w, HOR + 6, gt, gb, .5, .75)
# --- silhouettes (near buildings) with rim light and a few warm windows
def silhouette(x, w, top):
    d.rectangle((x, top, x + w, H), fill=(3, 5, 14))
    d.line((x, top, x + w, top), fill=(30, 110, 140)); d.line((x, top, x, top + 6), fill=(20, 80, 110))
    for xx in range(x + 2, x + w - 2, 5):                           # teal drips along the top edge
        if rnd.random() < .6: d.line((xx, top + 1, xx, top + rnd.randint(2, 7)), fill=(18, 70, 100))
    for yy in range(top + 8, HOR + 30, 4):
        for xx in range(x + 3, x + w - 3, 4):
            if rnd.random() < .42:
                c = rnd.choice([(255, 196, 120), (255, 214, 150), (240, 150, 80)]); d.point((xx, yy), c); d.point((xx + 1, yy), mix(c, (3, 5, 14), .5))
    k = rnd.random()
    if k < .4: d.rectangle((x + 4, top - 4, x + 10, top), fill=(6, 12, 26))             # AC box
    elif k < .7: d.line((x + w - 6, top - 12, x + w - 6, top), fill=(20, 50, 80)); d.point((x + w - 6, top - 13), (255, 60, 60))
x = -4
for w, top in ((34, 112), (30, 124), (40, 108), (26, 120), (36, 114), (30, 126), (42, 110), (28, 118), (34, 122), (38, 112), (26, 124)):
    silhouette(x, w, top); x += w + rnd.randint(-2, 2)
# --- elevated road + neon strips + lamps at the bottom
d.rectangle((0, 160, W, H), fill=(2, 4, 12))
d.line((0, 160, W, 160), fill=(20, 60, 96))
for x in range(0, W, 3): d.point((x, 168), (214, 40, 40)) if (x // 3) % 4 else None
for x in range(2, W, 16): d.line((x, 172, x + 9, 172), fill=(230, 54, 44)); d.line((x + 4, 175, x + 12, 175), fill=(120, 24, 40))
for lx, col in ((30, (255, 200, 110)), (100, (255, 214, 150)), (170, (250, 170, 90)), (244, (255, 214, 150)), (300, (255, 200, 110))):
    for r, a in ((9, .12), (6, .22), (4, .38)):
        for yy in range(-r, r + 1):
            for xx in range(-r, r + 1):
                if xx * xx + yy * yy <= r * r and (xx + yy) % 2 == 0:
                    px, py = lx + xx, 158 + yy
                    if 0 <= px < W and 0 <= py < H: d.point((px, py), mix(img.getpixel((px, py)), col, a))
    d.rectangle((lx - 1, 157, lx + 1, 159), fill=col)
scale = int(sys.argv[2]) if len(sys.argv) > 2 else 4
img.resize((W * scale, H * scale), Image.NEAREST).save(sys.argv[1] if len(sys.argv) > 1 else 'cidade_preview.png')
img.save('cidade-320x180.png')
