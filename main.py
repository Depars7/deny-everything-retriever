"""Draw the entry picture to entry.png in the output directory.

Editorial cartoon, pure Python standard library only: a golden
retriever sits proudly in the middle of a sofa cushion that has
exploded, white fluff everywhere, wearing the calm of a dog certain
nothing happened. One teacup sits upright and unspilled on the arm:
the denial is total.

No third-party imports (the grading sandbox is a plain Python), no
input, no randomness, no network. Shapes are rasterised by hand on a
2x supersampled canvas, box-downsampled for smooth edges, and the
PNG is encoded manually with zlib/struct. Running this twice
produces byte-identical output.
"""

import binascii
import math
import os
import struct
import zlib

W = H = 1024          # gate size
S = 2                 # supersampling factor
CW, CH = W * S, H * S

BG = (233, 177, 62)        # mustard wall
WALL_LINE = (219, 160, 48)
FLOOR = (199, 141, 47)
RUG = (178, 86, 58)
RUG_LINE = (150, 68, 44)
SOFA = (30, 96, 108)       # deep teal
SOFA_DARK = (21, 70, 81)
SOFA_LIGHT = (47, 123, 137)
HOLE = (16, 48, 56)
DOG = (233, 191, 110)      # golden coat
DOG_DARK = (198, 145, 70)
DOG_DEEP = (171, 118, 52)
DOG_LIGHT = (248, 224, 175)
FLUFF = (255, 253, 246)
FLUFF_SH = (233, 226, 208)
INK = (28, 25, 23)
PINK = (226, 128, 118)
CREAM = (252, 240, 214)


class Canvas:
    """A tiny RGB rasteriser: spans, ellipses, polygons, thick lines.

    All public coordinates are in final-image pixels; they are scaled
    by S internally.
    """

    def __init__(self):
        self.buf = bytearray(bytes(BG) * (CW * CH))

    def _span(self, y, x0, x1, col):
        if y < 0 or y >= CH:
            return
        x0 = max(0, int(x0))
        x1 = min(CW - 1, int(x1))
        if x1 < x0:
            return
        start = (y * CW + x0) * 3
        self.buf[start:start + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, col):
        for y in range(int(y0 * S), int(y1 * S) + 1):
            self._span(y, x0 * S, x1 * S, col)

    def ellipse(self, cx, cy, rx, ry, col):
        for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
            t = (yy / S - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self._span(yy, (cx - dx) * S, (cx + dx) * S, col)

    def circle(self, cx, cy, r, col):
        self.ellipse(cx, cy, r, r, col)

    def poly(self, pts, col):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
            y = yy / S
            nodes = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self._span(yy, nodes[i] * S, nodes[i + 1] * S, col)

    def rrect(self, x0, y0, x1, y1, r, col):
        self.rect(x0 + r, y0, x1 - r, y1, col)
        self.rect(x0, y0 + r, x1, y1 - r, col)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, col)

    def line(self, pts, width, col, closed=False):
        seq = list(pts) + ([pts[0]] if closed else [])
        r = width / 2
        for i in range(len(seq) - 1):
            x0, y0 = seq[i]
            x1, y1 = seq[i + 1]
            steps = max(1, int(math.hypot(x1 - x0, y1 - y0) / max(1.0, r * 0.5)))
            for k in range(steps + 1):
                self.circle(x0 + (x1 - x0) * k / steps,
                            y0 + (y1 - y0) * k / steps, r, col)

    def arc(self, cx, cy, rx, ry, a0, a1, width, col):
        pts = []
        steps = max(8, int(abs(a1 - a0) / 4))
        for k in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * k / steps)
            pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
        self.line(pts, width, col)

    # -- outlined variants -------------------------------------------
    def ellipse_o(self, cx, cy, rx, ry, col, w=5):
        self.ellipse(cx, cy, rx, ry, INK)
        self.ellipse(cx, cy, rx - w, ry - w, col)

    def rrect_o(self, x0, y0, x1, y1, r, col, w=5):
        self.rrect(x0, y0, x1, y1, r, INK)
        self.rrect(x0 + w, y0 + w, x1 - w, y1 - w, max(1, r - w), col)

    def poly_o(self, pts, col, w=5):
        self.poly(pts, col)
        self.line(pts, w, INK, closed=True)


def cloud(c, cx, cy, r, fill=FLUFF, w=4):
    """One puff of cushion stuffing: overlapping lobes, ink outline."""
    lobes = ((-0.62, 0.16, 0.60), (0.0, -0.30, 0.78), (0.62, 0.16, 0.60),
             (-0.32, 0.34, 0.54), (0.32, 0.34, 0.54), (0.0, 0.08, 0.72))
    for dx, dy, rr in lobes:
        c.ellipse(cx + dx * r, cy + dy * r, rr * r, rr * r * 0.84, INK)
    for dx, dy, rr in lobes:
        c.ellipse(cx + dx * r, cy + dy * r,
                  rr * r - w, rr * r * 0.84 - w, fill)
    c.ellipse(cx, cy + r * 0.05, r * 0.78, r * 0.55, fill)
    # a soft inner curl so it reads as stuffing, not a speech bubble
    c.arc(cx + r * 0.28, cy + r * 0.18, r * 0.30, r * 0.22,
          -30, 150, max(2.5, w * 0.55), FLUFF_SH)


def paw_print(c, cx, cy, s, col):
    c.ellipse(cx, cy + s * 0.35, s * 0.55, s * 0.42, col)
    for dx, dy in ((-0.62, -0.25), (-0.22, -0.55), (0.22, -0.55), (0.62, -0.25)):
        c.ellipse(cx + dx * s, cy + dy * s, s * 0.20, s * 0.28, col)


def draw(c):
    # --- room ---------------------------------------------------------
    c.rect(0, 812, W, H, FLOOR)
    for x in range(90, W, 150):                      # wall panel seams
        c.line([(x, 0), (x, 812)], 3, WALL_LINE)
    c.line([(0, 812), (W, 812)], 6, INK)
    c.ellipse_o(512, 918, 448, 96, RUG, 5)           # rug
    c.ellipse(512, 918, 392, 74, RUG)
    c.arc(512, 918, 392, 74, 0, 360, 4, RUG_LINE)
    c.arc(512, 918, 300, 52, 0, 360, 4, RUG_LINE)

    # crooked picture frames: the blast tilted them, nothing to see here
    frame = [(96, 96), (252, 76), (268, 208), (112, 228)]
    c.poly_o(frame, CREAM, 7)
    inner = [(116, 112), (240, 96), (252, 196), (128, 212)]
    c.poly(inner, (250, 246, 230))
    c.line([(150, 168), (218, 140)], 20, DOG_DARK)   # a bone, askew
    for bx, by in ((142, 156), (146, 180), (222, 128), (226, 152)):
        c.circle(bx, by, 15, DOG_DARK)
    frame2 = [(772, 84), (918, 104), (902, 232), (756, 212)]
    c.poly_o(frame2, CREAM, 7)
    paw_print(c, 838, 156, 34, DOG_DARK)

    # --- sofa ----------------------------------------------------------
    c.rrect_o(108, 348, 916, 694, 52, SOFA, 6)
    c.rrect(126, 366, 898, 452, 40, SOFA_LIGHT)      # top rail highlight
    for bx in (250, 392, 632, 774):                  # tufting buttons
        for by in (492, 566):
            c.circle(bx, by, 7, SOFA_DARK)
    c.rrect_o(140, 688, 884, 848, 30, SOFA, 6)       # base
    for x in (212, 758):                             # legs
        c.rect(x, 848, x + 54, 902, INK)
    c.rrect_o(62, 522, 228, 820, 44, SOFA_DARK, 6)   # arms
    c.rrect_o(796, 522, 962, 820, 44, SOFA_DARK, 6)
    c.rrect(82, 542, 208, 612, 34, SOFA)
    c.rrect(816, 542, 942, 612, 34, SOFA)
    c.line([(145, 640), (145, 786)], 4, SOFA)        # arm piping
    c.line([(879, 640), (879, 786)], 4, SOFA)

    # side cushions: immaculate. Centre cushion: gone.
    c.rrect_o(206, 572, 398, 736, 34, SOFA_LIGHT, 5)
    c.rrect_o(626, 572, 818, 736, 34, SOFA_LIGHT, 5)
    c.line([(226, 600), (378, 600)], 4, SOFA)
    c.line([(646, 600), (798, 600)], 4, SOFA)
    hole = [(398, 736), (402, 596), (452, 648), (512, 596),
            (572, 648), (622, 596), (626, 736)]
    c.poly_o(hole, HOLE, 5)

    # stuffing erupting from the seam, behind the dog
    cloud(c, 330, 566, 92)
    cloud(c, 698, 558, 96)
    cloud(c, 512, 498, 104)
    cloud(c, 420, 540, 66)
    cloud(c, 608, 536, 70)

    # motion arcs where the cushion gave up
    c.arc(512, 560, 252, 150, 205, 250, 5, INK)
    c.arc(512, 560, 252, 150, 290, 335, 5, INK)

    # --- the dog, enthroned in the wreckage ---------------------------
    tail = [(620, 700), (716, 724), (800, 764), (812, 798),
            (742, 800), (648, 782), (606, 742)]
    c.poly_o(tail, DOG_DARK, 5)
    c.line([(660, 738), (768, 782)], 5, DOG_DEEP)
    c.ellipse_o(512, 700, 196, 124, DOG, 6)          # haunches
    chest = [(438, 468), (586, 468), (646, 620), (664, 748),
             (360, 748), (378, 620)]
    c.poly_o(chest, DOG, 6)
    c.ellipse(512, 636, 92, 122, DOG_LIGHT)          # proud chest

    # torn flaps splayed low in front, zigzag seam facing the jury
    flap_l = [(318, 776), (372, 694), (424, 742), (468, 706),
              (512, 748), (512, 776)]
    flap_r = [(706, 776), (652, 694), (600, 742), (556, 706),
              (512, 748), (512, 776)]
    c.poly_o(flap_l, SOFA_LIGHT, 5)
    c.poly_o(flap_r, SOFA_LIGHT, 5)
    for pts in (flap_l[1:5], flap_r[1:5]):
        c.line(pts, 9, FLUFF)
        c.line(pts, 3, INK)
    c.line([(380, 762), (428, 726)], 4, SOFA)        # fabric folds
    c.line([(644, 762), (596, 726)], 4, SOFA)

    for x in (418, 544):                             # front legs, planted
        c.rrect_o(x, 662, x + 62, 812, 28, DOG, 5)
        c.ellipse_o(x + 31, 812, 48, 27, DOG_LIGHT, 5)
        for t in (-18, 0, 18):
            c.line([(x + 31 + t, 800), (x + 31 + t, 827)], 4, INK)

    # ears: long, golden, unbothered
    ear_l = [(440, 272), (348, 316), (330, 470), (368, 556),
             (448, 540), (470, 420)]
    ear_r = [(584, 272), (676, 316), (694, 470), (656, 556),
             (576, 540), (554, 420)]
    c.poly_o(ear_l, DOG_DARK, 5)
    c.poly_o(ear_r, DOG_DARK, 5)
    c.line([(392, 356), (380, 512)], 6, DOG_DEEP)
    c.line([(632, 356), (644, 512)], 6, DOG_DEEP)
    c.line([(424, 340), (414, 500)], 4, DOG_DEEP)
    c.line([(600, 340), (610, 500)], 4, DOG_DEEP)

    # head, chin up
    c.ellipse_o(512, 362, 142, 132, DOG, 6)
    c.ellipse(452, 420, 52, 62, DOG)                 # cheeks
    c.ellipse(572, 420, 52, 62, DOG)
    c.ellipse_o(512, 436, 84, 64, DOG_LIGHT, 5)      # muzzle
    c.ellipse_o(512, 410, 36, 26, INK, 3)            # nose
    c.ellipse(498, 400, 11, 7, (120, 116, 110))
    c.line([(512, 436), (512, 458)], 6, INK)
    c.arc(486, 446, 27, 18, 15, 150, 6, INK)          # smug little mouth
    c.arc(538, 446, 27, 18, 30, 165, 6, INK)
    # a red collar and tag: a good dog, obviously, ask anyone
    c.arc(512, 482, 84, 48, 22, 158, 15, (190, 58, 48))
    c.circle(512, 532, 16, (240, 196, 64))
    c.line([(512, 540), (512, 540)], 5, INK)
    paw_print(c, 512, 532, 9, DOG_DEEP)

    # eyes half open and calm, glancing sideways at nobody in particular
    for cx in (458, 566):
        c.ellipse_o(cx, 352, 29, 16, FLUFF, 4)
        c.circle(cx - 12, 354, 8, INK)               # pupils: hard left
        c.circle(cx - 15, 351, 2, FLUFF)
        c.line([(cx - 30, 342), (cx + 30, 340)], 8, INK)  # flat heavy lids
    c.arc(458, 312, 34, 14, 205, 330, 6, INK)        # raised brows
    c.arc(566, 312, 34, 14, 210, 335, 6, INK)
    c.arc(512, 268, 44, 16, 210, 330, 5, DOG_DARK)   # forehead wrinkle

    # fluff worn as a hat; one puff on the nose, unacknowledged
    cloud(c, 506, 222, 66, w=4)
    cloud(c, 636, 452, 42, w=4)
    cloud(c, 392, 566, 40, w=4)
    cloud(c, 550, 396, 21, w=3)

    # --- fluff in the air, fluff on the floor --------------------------
    for cx, cy, r in ((176, 300, 58), (856, 292, 66), (300, 150, 40),
                      (716, 138, 44), (512, 92, 36), (128, 452, 42)):
        cloud(c, cx, cy, r, w=4)
    for cx, cy in ((356, 330), (676, 322), (238, 404), (800, 392),
                   (428, 150), (604, 146)):
        cloud(c, cx, cy, 21, w=3)
    for cx, cy, r in ((286, 884, 64), (730, 892, 72), (512, 946, 58),
                      (138, 918, 46), (892, 884, 50)):
        cloud(c, cx, cy, r, fill=FLUFF_SH, w=4)
    paw_print(c, 402, 908, 22, RUG_LINE)             # prints leaving the scene
    paw_print(c, 620, 928, 22, RUG_LINE)

    # one teacup on the right arm: upright, unspilled, still steaming
    for sx in (878, 904):                            # wavy steam
        steam = [(sx + 8 * math.sin(i * 1.4), 462 - i * 9) for i in range(5)]
        c.line(steam, 5, FLUFF_SH)
    c.rrect_o(846, 472, 928, 522, 12, FLUFF, 5)
    c.arc(924, 484, 24, 18, -70, 90, 7, INK)
    c.line([(836, 534), (940, 534)], 7, INK)
    c.line([(852, 488), (922, 488)], 5, PINK)


def downsample(buf):
    """Box-downsample the 2x canvas to the final 1024x1024 RGB bytes."""
    out = bytearray(W * H * 3)
    row = CW * 3
    for y in range(H):
        top = (2 * y) * row
        bot = top + row
        dst = y * W * 3
        for x in range(W):
            i = top + x * 6
            j = bot + x * 6
            o = dst + x * 3
            out[o] = (buf[i] + buf[i + 3] + buf[j] + buf[j + 3] + 2) >> 2
            out[o + 1] = (buf[i + 1] + buf[i + 4] + buf[j + 1] + buf[j + 4] + 2) >> 2
            out[o + 2] = (buf[i + 2] + buf[i + 5] + buf[j + 2] + buf[j + 5] + 2) >> 2
    return bytes(out)


def png_bytes(rgb):
    """Encode 1024x1024 RGB bytes as a PNG, by hand."""
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)                                # filter: none
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    os.umask(0o022)
    canvas = Canvas()
    draw(canvas)
    data = png_bytes(downsample(canvas.buf))
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
