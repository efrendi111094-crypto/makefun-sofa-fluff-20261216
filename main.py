"""Sofa Fluff Denial: one 1024x1024 editorial-cartoon PNG.

A golden retriever sits proudly, halo tilted, one paw raised in oath,
in the middle of an exploded teal sofa: torn cushions, popping springs,
stuffing clouds in the air and a speech bubble insisting it never
touched a thing. Drawn with a small scanline rasterizer (flat shapes,
thick ink outlines) and a hand-built stroke font, then encoded as PNG
with zlib. Standard library only, fully deterministic.
"""

import binascii
import math
import os
import struct
import zlib

W = H = 1024
INK = (58, 36, 24)
rows = [bytearray(W * 3) for _ in range(H)]


def span(y, x0, x1, color):
    if 0 <= y < H:
        x0 = max(0, int(x0))
        x1 = min(W - 1, int(x1))
        if x1 >= x0:
            rows[y][x0 * 3:(x1 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, color):
    for y in range(int(y0), int(y1) + 1):
        span(y, x0, x1, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if -1 <= t <= 1:
            dx = rx * math.sqrt(1 - t * t)
            span(y, cx - dx, cx + dx, color)


def polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], color)


def line(x1, y1, x2, y2, width, color):
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(1, int(dist / max(2.0, width * 0.35)))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                width / 2, width / 2, color)


def polyline(points, width, color, close=False):
    pts = list(points) + ([points[0]] if close else [])
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], width, color)


def rounded(x0, y0, x1, y1, r, color):
    rect(x0 + r, y0, x1 - r, y1, color)
    rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                    (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, color)


def blob(cx, cy, rx, ry, color, outline=INK, ow=8, wobble=0.12, phase=0.0):
    pts = []
    for i in range(28):
        a = 2 * math.pi * i / 28
        f = 1 + wobble * math.sin(3 * a + phase)
        pts.append((cx + rx * f * math.cos(a), cy + ry * f * math.sin(a)))
    if outline:
        polyline(pts, ow, outline, close=True)
    polygon(pts, color)


def fluff(cx, cy, r, seed=0):
    """A scalloped ball of cushion stuffing."""
    bumps = []
    for i in range(7):
        a = 2 * math.pi * i / 7 + seed
        bumps.append((cx + r * 0.62 * math.cos(a), cy + r * 0.62 * math.sin(a)))
    for bx, by in bumps:
        ellipse(bx, by, r * 0.52, r * 0.52, (176, 190, 205))
    ellipse(cx, cy, r * 0.95, r * 0.95, (176, 190, 205))
    for bx, by in bumps:
        ellipse(bx, by, r * 0.42, r * 0.42, (255, 252, 244))
    ellipse(cx, cy - r * 0.08, r * 0.85, r * 0.8, (255, 252, 244))
    ellipse(cx - r * 0.25, cy + r * 0.3, r * 0.3, r * 0.18, (232, 238, 245))


# --- tiny stroke font (grid 4 wide, 6 tall) -------------------------------
_O = [(2 + 1.9 * math.cos(a), 3 + 3 * math.sin(a))
      for a in [2 * math.pi * i / 20 for i in range(21)]]
FONT = {
    "A": [[(0, 6), (2, 0), (4, 6)], [(0.9, 4), (3.1, 4)]],
    "B": [[(0, 0), (0, 6)], [(0, 0), (2.6, 0), (3.7, 1.3), (2.6, 2.9), (0, 2.9)],
          [(0, 2.9), (3, 2.9), (4, 4.4), (3, 6), (0, 6)]],
    "C": [[(4, 1.2), (2.6, 0), (1, 0.6), (0, 2), (0, 4), (1, 5.4), (2.6, 6), (4, 4.8)]],
    "D": [[(0, 0), (0, 6)], [(0, 0), (2.4, 0), (4, 1.8), (4, 4.2), (2.4, 6), (0, 6)]],
    "E": [[(4, 0), (0, 0), (0, 6), (4, 6)], [(0, 3), (3, 3)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    "I": [[(2, 0), (2, 6)], [(0.7, 0), (3.3, 0)], [(0.7, 6), (3.3, 6)]],
    "L": [[(0, 0), (0, 6), (4, 6)]],
    "M": [[(0, 6), (0, 0), (2, 3.2), (4, 0), (4, 6)]],
    "N": [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    "O": [_O],
    "R": [[(0, 6), (0, 0), (2.8, 0), (4, 1.4), (2.8, 3), (0, 3)], [(2.2, 3), (4, 6)]],
    "T": [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    "U": [[(0, 0), (0, 4.6), (1.2, 6), (2.8, 6), (4, 4.6), (4, 0)]],
    "V": [[(0, 0), (2, 6), (4, 0)]],
    "X": [[(0, 0), (4, 6)], [(4, 0), (0, 6)]],
    "Y": [[(0, 0), (2, 2.8), (4, 0)], [(2, 2.8), (2, 6)]],
    "?": [[(0.7, 1.5), (1.6, 0), (3.1, 0.2), (3.9, 1.7), (2, 3.5), (2, 4.5)]],
    "!": [[(2, 0), (2, 4.2)]],
    ".": [],
}


def text(s, cx, cy, scale, color, width=None, angle=0.0):
    width = width or max(3.0, scale * 1.15)
    total = len(s) * 5.3 * scale - 1.3 * scale
    ca, sa = math.cos(angle), math.sin(angle)
    for i, ch in enumerate(s):
        ox = -total / 2 + i * 5.3 * scale
        def place(px, py):
            lx, ly = ox + px * scale, (py - 3) * scale
            return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)
        for stroke in FONT.get(ch, []):
            polyline([place(px, py) for px, py in stroke], width, color)
        if ch in "?!.":
            dx, dy = place(2, 5.8)
            ellipse(dx, dy, width * 0.62, width * 0.62, color)


def spring(x, y, length, angle):
    pts = []
    for i in range(25):
        t = i / 24
        off = 16 * math.sin(t * math.pi * 8)
        pts.append((x + length * t * math.cos(angle) - off * math.sin(angle),
                    y + length * t * math.sin(angle) + off * math.cos(angle)))
    polyline(pts, 7, (120, 130, 145))


def draw():
    # Room: warm wall, floor, rug.
    for y in range(0, 800):
        t = y / 800
        span(y, 0, W - 1, (252 - int(28 * t), 228 - int(34 * t), 196 - int(30 * t)))
    rect(0, 792, W - 1, H - 1, (176, 116, 72))
    for i, y in enumerate(range(812, 1024, 42)):
        rect(0, y, W - 1, y + 5, (146, 92, 54))
    for x in range(60, 1024, 170):
        line(x, 800, x - 90, 1024, 5, (156, 100, 60))
    ellipse(512, 918, 452, 96, INK)
    ellipse(512, 914, 444, 90, (216, 84, 74))
    ellipse(512, 914, 360, 68, (232, 122, 96))
    ellipse(512, 914, 268, 48, (244, 172, 120))

    # Window with curtains, top left.
    rounded(52, 58, 306, 318, 18, INK)
    rounded(64, 70, 294, 306, 14, (168, 216, 240))
    ellipse(238, 128, 34, 34, (255, 205, 80))
    blob(130, 140, 52, 24, (255, 255, 255), outline=None, wobble=0.25)
    blob(215, 215, 62, 26, (255, 255, 255), outline=None, wobble=0.25)
    rect(172, 70, 186, 306, (120, 84, 52))
    rect(64, 180, 294, 194, (120, 84, 52))
    polygon([(52, 52), (118, 52), (96, 330), (52, 330)], (216, 84, 74))
    polygon([(306, 52), (240, 52), (262, 330), (306, 330)], (216, 84, 74))
    polyline([(52, 52), (118, 52), (96, 330), (52, 330)], 7, INK, close=True)
    polyline([(306, 52), (240, 52), (262, 330), (306, 330)], 7, INK, close=True)

    for x in (78, 96, 262, 282):
        line(x, 60, x - 6, 322, 6, (176, 58, 52))
    # Crooked picture of a bone, centre top.
    frame = [(336, 78), (472, 60), (486, 176), (350, 196)]
    polygon(frame, (120, 84, 52))
    polyline(frame, 8, INK, close=True)
    inner = [(356, 94), (456, 80), (466, 162), (366, 178)]
    polygon(inner, (255, 244, 214))
    line(382, 146, 438, 110, 17, (255, 255, 255))
    for bx, by in ((374, 136), (382, 154), (444, 100), (452, 120)):
        ellipse(bx, by, 15, 15, (255, 255, 255))

    # --- The exploded sofa ---------------------------------------------
    TEAL, TEAL_L, TEAL_D = (24, 128, 132), (44, 158, 160), (16, 96, 102)
    rounded(128, 348, 896, 668, 46, INK)
    rounded(138, 358, 886, 658, 40, TEAL)
    # Back cushions; the left one is ripped open.
    for x0 in (168, 402, 636):
        rounded(x0, 386, x0 + 218, 612, 34, INK)
        rounded(x0 + 9, 395, x0 + 209, 603, 28, TEAL_L)
    hole = [(205, 430), (300, 405), (362, 455), (330, 540), (250, 575),
            (196, 520), (228, 478)]
    polygon(hole, (10, 52, 58))
    polyline(hole, 7, INK, close=True)
    spring(285, 480, 150, -0.9)
    spring(250, 530, 130, -2.2)
    # Right cushion slumped sideways, seam split.
    slump = [(652, 430), (838, 392), (868, 560), (690, 606)]
    polygon(slump, TEAL_L)
    polyline(slump, 8, INK, close=True)
    polyline([(700, 470), (760, 500), (820, 462)], 6, TEAL_D)
    rip = [(726, 438), (792, 428), (818, 478), (762, 512), (716, 486)]
    polygon(rip, (10, 52, 58))
    polyline(rip, 6, INK, close=True)
    # Seat, arms, base, legs.
    rounded(150, 606, 874, 716, 30, INK)
    rounded(160, 615, 864, 707, 26, TEAL_L)
    polyline([(402, 620), (402, 700)], 6, TEAL_D)
    polyline([(636, 620), (636, 700)], 6, TEAL_D)
    for x0 in (84, 800):
        rounded(x0, 512, x0 + 140, 806, 44, INK)
        rounded(x0 + 10, 522, x0 + 130, 796, 38, TEAL)
        ellipse(x0 + 70, 560, 52, 30, TEAL_L)
    rounded(140, 700, 884, 812, 26, INK)
    rounded(150, 709, 874, 803, 22, TEAL_D)
    for x in (190, 790):
        polygon([(x, 806), (x + 44, 806), (x + 36, 856), (x + 8, 856)], (90, 58, 36))
    # White paw prints marching across the right arm: evidence.
    for px, py in ((838, 640), (878, 700), (842, 756)):
        ellipse(px, py, 15, 12, (255, 252, 244))
        for dx in (-16, 0, 16):
            ellipse(px + dx, py - 17, 6, 8, (255, 252, 244))

    # Stuffing burst behind the dog + springs.
    for cx, cy, r in ((300, 430, 66), (716, 420, 60), (512, 372, 54),
                      (392, 392, 44), (636, 388, 46)):
        fluff(cx, cy, r, seed=cx * 0.01)
    spring(640, 520, 170, -0.45)

    # --- The totally innocent retriever --------------------------------
    GOLD, GOLD_D, CREAM = (232, 168, 76), (196, 124, 44), (255, 232, 190)
    # Wagging tail with motion arcs.
    polyline([(660, 846), (792, 828), (866, 736), (884, 652)], 62, INK)
    polyline([(660, 846), (792, 828), (866, 736), (884, 652)], 47, GOLD)
    polyline([(830, 788), (874, 706), (884, 656)], 15, CREAM)
    for r in (58, 92):
        arc = [(884 + r * math.cos(a), 646 + r * math.sin(a))
               for a in [(-2.4 + 0.16 * i) for i in range(9)]]
        polyline(arc, 8, (150, 104, 60))
    # Body and haunches.
    ellipse(512, 772, 216, 198, INK)
    ellipse(512, 766, 206, 190, GOLD)
    for cx in (348, 676):
        ellipse(cx, 872, 112, 82, INK)
        ellipse(cx, 866, 103, 75, GOLD)
    ellipse(512, 792, 128, 152, CREAM)
    chest = [(452, 668), (486, 716), (512, 678), (540, 718), (574, 668),
             (566, 760), (512, 806), (458, 760)]
    polygon(chest, (255, 244, 214))
    polyline([(470, 730), (512, 772), (554, 730)], 5, (238, 214, 168))
    collar = [(420 + 8 * i, 632 + 26 * math.sin(math.pi * i / 23)) for i in range(24)]
    polyline(collar, 22, (196, 48, 52))
    ellipse(512, 676, 17, 17, (255, 208, 76))
    ellipse(512, 676, 17, 17, (255, 208, 76))
    # Standing front leg (right) and paw.
    line(650, 742, 656, 874, 76, INK)
    line(650, 742, 656, 874, 62, GOLD)
    ellipse(658, 886, 54, 34, INK)
    ellipse(658, 882, 47, 29, CREAM)
    for dx in (-20, 0, 20):
        line(658 + dx, 862, 658 + dx, 886, 5, GOLD_D)
    # Raised oath paw (left).
    polyline([(396, 728), (316, 664), (292, 552)], 78, INK)
    polyline([(396, 728), (316, 664), (292, 552)], 62, GOLD)
    ellipse(290, 524, 50, 58, INK)
    ellipse(290, 520, 43, 51, CREAM)
    ellipse(290, 536, 21, 17, (232, 140, 140))
    for dx, dy in ((-27, 492), (-9, 480), (10, 480), (28, 493)):
        ellipse(290 + dx, dy, 10, 13, (232, 140, 140))
    # Ears, then head.
    blob(372, 512, 62, 128, GOLD_D, ow=9, wobble=0.08, phase=1.2)
    blob(652, 512, 62, 128, GOLD_D, ow=9, wobble=0.08, phase=2.6)
    ellipse(512, 478, 172, 158, INK)
    ellipse(512, 472, 163, 150, GOLD)
    ellipse(512, 420, 120, 84, (244, 190, 104))
    # Muzzle, nose, whistling innocent mouth, musical note.
    ellipse(512, 556, 100, 66, INK)
    ellipse(512, 552, 93, 60, CREAM)
    ellipse(512, 526, 40, 28, INK)
    ellipse(497, 517, 13, 8, (255, 255, 255))
    ellipse(512, 586, 17, 20, INK)
    ellipse(512, 586, 10, 13, (120, 60, 50))
    line(706, 624, 706, 562, 7, (90, 70, 140))
    ellipse(692, 630, 15, 11, (90, 70, 140))
    polygon([(706, 562), (738, 572), (738, 598), (706, 586)], (90, 70, 140))
    # Side-glance eyes toward the torn cushion, raised brows, blush.
    for cx in (444, 580):
        ellipse(cx, 466, 27, 32, (255, 255, 255))
        ellipse(cx - 11, 470, 15, 19, INK)
        ellipse(cx - 16, 462, 5, 6, (255, 255, 255))
    polyline([(410, 420), (446, 404), (478, 398)], 11, GOLD_D)
    polyline([(546, 398), (578, 404), (614, 420)], 11, GOLD_D)
    ellipse(404, 540, 30, 17, (248, 170, 150))
    ellipse(620, 540, 30, 17, (248, 170, 150))
    # Tilted halo.
    halo = [(512 + 118 * math.cos(a) * math.cos(-0.14)
             - 30 * math.sin(a) * math.sin(-0.14),
             292 + 118 * math.cos(a) * math.sin(-0.14)
             + 30 * math.sin(a) * math.cos(-0.14))
            for a in [2 * math.pi * i / 40 for i in range(41)]]
    polyline(halo, 17, (214, 154, 32))
    polyline(halo, 10, (255, 208, 76))

    # Fluff evidence: on the head, nose, ear, raised paw.
    fluff(600, 352, 40, seed=1.3)
    fluff(430, 344, 30, seed=2.1)
    fluff(556, 512, 22, seed=0.4)
    fluff(640, 640, 34, seed=1.8)
    # Red dashed circle around the head fluff + arrow to the torn cushion.
    for i in range(28):
        if i % 2 == 0:
            a1, a2 = 2 * math.pi * i / 28, 2 * math.pi * (i + 1) / 28
            line(600 + 62 * math.cos(a1), 352 + 62 * math.sin(a1),
                 600 + 62 * math.cos(a2), 352 + 62 * math.sin(a2),
                 7, (214, 48, 44))
    polyline([(352, 420), (300, 452)], 9, (214, 48, 44))
    polygon([(282, 462), (318, 442), (306, 478)], (214, 48, 44))

    # Fallen torn cushion, foreground left, tagged as evidence.
    cush = [(84, 842), (300, 806), (344, 916), (128, 962)]
    polygon(cush, TEAL)
    polyline(cush, 9, INK, close=True)
    tear = [(168, 862), (238, 850), (262, 892), (204, 918), (160, 898)]
    polygon(tear, (10, 52, 58))
    fluff(212, 884, 46, seed=0.9)
    spring(240, 884, 90, 0.5)
    rounded(96, 948, 318, 1002, 10, INK)
    rounded(102, 954, 312, 996, 8, (255, 244, 200))
    text("EXHIBIT A", 207, 975, 4.1, (160, 40, 36), width=6)

    # Airborne fluff everywhere (deterministic scatter).
    seed = 1234567
    for _ in range(34):
        seed = (seed * 1103515245 + 12345) % (1 << 31)
        cx = 50 + seed % 924
        seed = (seed * 1103515245 + 12345) % (1 << 31)
        cy = 300 + seed % 620
        seed = (seed * 1103515245 + 12345) % (1 << 31)
        r = 13 + seed % 26
        if math.hypot(cx - 512, cy - 560) > 240:
            fluff(cx, cy, r, seed=cx * 0.02)
    # Fluff pile burying the paws.
    for cx, cy, r in ((392, 934, 58), (512, 952, 66), (636, 936, 56),
                      (452, 968, 52), (576, 970, 50), (362, 970, 38),
                      (716, 962, 44)):
        fluff(cx, cy, r, seed=cx * 0.013)

    # Speech bubble: the denial itself.
    rounded(596, 44, 992, 238, 52, INK)
    rounded(606, 54, 982, 228, 46, (255, 255, 255))
    polygon([(650, 226), (606, 330), (716, 232)], (255, 255, 255))
    polyline([(650, 226), (606, 330)], 8, INK)
    polyline([(606, 330), (716, 232)], 8, INK)
    text("ME? I NEVER", 794, 108, 6.3, (30, 44, 84), width=9)
    text("TOUCHED IT!", 794, 178, 6.3, (214, 48, 44), width=9)

    # Rubber stamp verdict, bottom right.
    ang = -0.16
    ca, sa = math.cos(ang), math.sin(ang)
    corners = []
    for lx, ly in ((-228, -40), (228, -40), (228, 40), (-228, 40)):
        corners.append((758 + lx * ca - ly * sa, 952 + lx * sa + ly * ca))
    polygon(corners, (255, 240, 218))
    polyline(corners, 9, (214, 48, 44), close=True)
    text("TOTALLY INNOCENT", 758, 952, 5.0, (214, 48, 44), width=7.5, angle=ang)


def png_bytes():
    raw = b"".join(b"\x00" + bytes(row) for row in rows)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes()
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
        with open(path, "wb") as fh:
            fh.write(data)
    except OSError:
        with open("entry.png", "wb") as fh:
            fh.write(data)


if __name__ == "__main__":
    main()
