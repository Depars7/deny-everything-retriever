"""Draw the entry picture to entry.png in the output directory.

Editorial cartoon, flat vector shapes only (Pillow): a golden
retriever sits proudly in the middle of a sofa cushion that has
exploded, white fluff everywhere, wearing the calm of a dog certain
nothing happened. One teacup sits upright and unspilled on the arm:
the denial is total. No input, no randomness, no network: running
this twice produces byte-identical output.
"""

import math
import os

from PIL import Image, ImageDraw

# Square canvas, exactly the gate size.
W = H = 1024
BG = (227, 168, 43)        # mustard wall
FLOOR = (196, 138, 32)
SOFA = (31, 95, 107)       # deep teal
SOFA_DARK = (22, 70, 80)
SOFA_LIGHT = (46, 122, 136)
DOG = (232, 200, 138)      # cream gold
DOG_DARK = (201, 154, 85)
DOG_LIGHT = (246, 224, 178)
FLUFF = (255, 253, 246)
FLUFF_SH = (232, 226, 210)
INK = (26, 26, 26)
PINK = (232, 122, 122)


def cloud(d, cx, cy, r, fill=FLUFF, outline=INK, w=7):
    """One puff of cushion stuffing: overlapping ellipses."""
    for dx, dy, rr in ((-0.62, 0.18, 0.62), (0.0, -0.28, 0.78),
                       (0.62, 0.18, 0.62), (-0.3, 0.34, 0.55),
                       (0.32, 0.34, 0.55), (0.0, 0.1, 0.7)):
        x, y, s = cx + dx * r, cy + dy * r, rr * r
        d.ellipse([x - s, y - s * 0.82, x + s, y + s * 0.82],
                  fill=fill, outline=outline, width=w)
    d.ellipse([cx - r * 0.72, cy - r * 0.62, cx + r * 0.72, cy + r * 0.62],
              fill=fill)


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 800, W, H], fill=FLOOR)
    d.line([0, 800, W, 800], fill=INK, width=8)

    # --- sofa: back, arms, base -------------------------------------
    d.rounded_rectangle([92, 330, 932, 700], 46, fill=SOFA, outline=INK, width=10)
    d.rounded_rectangle([92, 330, 932, 430], 46, fill=SOFA_LIGHT)
    d.rounded_rectangle([60, 520, 210, 800], 42, fill=SOFA_DARK, outline=INK, width=10)
    d.rounded_rectangle([814, 520, 964, 800], 42, fill=SOFA_DARK, outline=INK, width=10)
    d.rounded_rectangle([150, 700, 874, 830], 30, fill=SOFA, outline=INK, width=10)
    for x in (210, 760):
        d.rectangle([x, 830, x + 54, 890], fill=INK)

    # side cushions (intact), centre cushion exploded
    d.rounded_rectangle([196, 560, 400, 730], 34, fill=SOFA_LIGHT, outline=INK, width=9)
    d.rounded_rectangle([624, 560, 828, 730], 34, fill=SOFA_LIGHT, outline=INK, width=9)

    # exploded centre cushion: two torn flaps with zigzag seams
    d.polygon([(400, 730), (400, 590), (470, 650), (512, 600), (512, 730)],
              fill=SOFA_LIGHT, outline=INK, width=9)
    d.polygon([(624, 730), (624, 590), (554, 650), (512, 600), (512, 730)],
              fill=SOFA_LIGHT, outline=INK, width=9)
    for x0, x1 in ((400, 512), (512, 624)):
        pts = []
        for i in range(7):
            pts.append((x0 + (x1 - x0) * i / 6, 606 + (26 if i % 2 else -6)))
        d.line(pts, fill=FLUFF, width=10)
        d.line(pts, fill=INK, width=3)

    # stuffing bursting from the seam, behind the dog
    cloud(d, 322, 560, 78)
    cloud(d, 706, 552, 84)
    cloud(d, 512, 470, 88)

    # --- the dog, sitting proudly in the wreckage --------------------
    # tail, still (not wagging: that is the joke)
    d.polygon([(640, 700), (790, 760), (800, 800), (650, 760)],
              fill=DOG_DARK, outline=INK, width=9)
    # haunches + chest: one proud triangle
    d.polygon([(512, 430), (660, 740), (364, 740)], fill=DOG, outline=INK, width=10)
    d.ellipse([364, 620, 660, 780], fill=DOG, outline=INK, width=10)
    d.ellipse([440, 500, 584, 740], fill=DOG_LIGHT)
    # front legs planted either side of the burst seam
    for x in (428, 556):
        d.rounded_rectangle([x, 640, x + 52, 800], 24, fill=DOG, outline=INK, width=9)
        d.ellipse([x - 8, 778, x + 68, 826], fill=DOG_LIGHT, outline=INK, width=8)
        for t in (-14, 8, 30):
            d.line([x + 30 + t, 800, x + 30 + t, 820], fill=INK, width=5)
    # torn cushion flaps splayed in front, zigzag seam up
    d.polygon([(352, 760), (420, 660), (478, 724), (512, 668), (512, 760)],
              fill=SOFA_LIGHT, outline=INK, width=9)
    d.polygon([(672, 760), (604, 660), (546, 724), (512, 668), (512, 760)],
              fill=SOFA_LIGHT, outline=INK, width=9)
    for x0, x1 in ((352, 512), (512, 672)):
        pts = [(x0 + (x1 - x0) * i / 6, 700 + (22 if i % 2 else -18)) for i in range(7)]
        d.line(pts, fill=FLUFF, width=9)
        d.line(pts, fill=INK, width=3)
    # ears
    d.polygon([(420, 300), (368, 470), (452, 500)], fill=DOG_DARK, outline=INK, width=9)
    d.polygon([(604, 300), (656, 470), (572, 500)], fill=DOG_DARK, outline=INK, width=9)
    # head, tilted a fraction, utterly unbothered
    d.ellipse([404, 210, 620, 470], fill=DOG, outline=INK, width=10)
    d.ellipse([452, 350, 572, 472], fill=DOG_LIGHT, outline=INK, width=8)
    # nose + one flat denying mouth line
    d.ellipse([482, 372, 542, 420], fill=INK)
    d.line([512, 420, 512, 442], fill=INK, width=7)
    d.line([472, 448, 552, 448], fill=INK, width=8)
    # half-closed eyes looking slightly away
    for x in (452, 540):
        d.arc([x, 300, x + 52, 340], 15, 165, fill=INK, width=9)
        d.ellipse([x + 30, 318, x + 44, 332], fill=INK)
    # raised brows: innocent
    d.arc([446, 272, 510, 306], 200, 320, fill=INK, width=7)
    d.arc([516, 272, 580, 306], 220, 340, fill=INK, width=7)

    # fluff stuck to the dog: head, ear, chest
    cloud(d, 512, 196, 58, w=6)
    cloud(d, 640, 430, 44, w=6)
    cloud(d, 430, 560, 40, w=6)

    # --- drifting fluff everywhere -----------------------------------
    for cx, cy, r in ((180, 250, 64), (850, 220, 74), (140, 470, 48),
                      (890, 450, 54), (250, 130, 42), (780, 110, 46),
                      (512, 90, 38)):
        cloud(d, cx, cy, r, w=6)
    for cx, cy, r in ((300, 880, 62), (720, 900, 70), (512, 930, 56),
                      (150, 920, 44), (880, 880, 48)):
        cloud(d, cx, cy, r, fill=FLUFF_SH, w=6)
    # small falling bits
    for cx, cy in ((360, 330), (680, 320), (240, 380), (800, 370),
                   (430, 150), (600, 140)):
        cloud(d, cx, cy, 22, w=5)

    # one teacup on the right arm, upright, unspilled
    d.rounded_rectangle([856, 470, 928, 522], 12, fill=FLUFF, outline=INK, width=8)
    d.arc([918, 478, 962, 516], 270, 90, fill=INK, width=8)
    d.line([846, 532, 938, 532], fill=INK, width=8)
    d.arc([876, 428, 896, 466], 270, 90, fill=INK, width=5)
    d.arc([900, 428, 920, 466], 270, 90, fill=INK, width=5)

    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    img.save(os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
