#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

A prim orange cat sits with folded paws, closed eyes and a halo, beside a
tipped paint can. A trail of blue pawprints leads from the puddle straight
to the cat -- whose one front paw is still blue. Pure stdlib PNG writer,
rendered at 2x and box-downsampled for clean edges.
"""
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S
buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    row = bytes(c) * (x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + max(0, x0)) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = int(rx * math.sqrt(1 - t * t))
        rect(int(cx - dx), y, int(cx + dx) + 1, y + 1, c)


def ring(cx, cy, rx, ry, thick, c):
    for y in range(int(cy - ry - thick), int(cy + ry + thick) + 1):
        for x in range(int(cx - rx - thick), int(cx + rx + thick) + 1):
            d = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
            if abs(d - 1.0) * min(rx, ry) <= thick / 2:
                px(x, y, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if y1 == y2:
                continue
            if min(y1, y2) <= y < max(y1, y2):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, c)


def line(x1, y1, x2, y2, thick, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, thick / 2, thick / 2, c)


def arc(cx, cy, r, a0, a1, thick, c):
    steps = 90
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], thick, c)
        prev = p


def pawprint(cx, cy, scale, angle, c):
    """One paw: big pad + four toes, rotated by angle (radians)."""
    ca, sa = math.cos(angle), math.sin(angle)

    def rot(dx, dy):
        return cx + (dx * ca - dy * sa) * scale, cy + (dx * sa + dy * ca) * scale

    x, y = rot(0, 10)
    ellipse(x, y, 24 * scale, 19 * scale, c)
    for dx, dy in ((-30, -14), (-10, -24), (10, -24), (30, -14)):
        x, y = rot(dx, dy)
        ellipse(x, y, 9.5 * scale, 13 * scale, c)


def sc(v):
    return v * S


# ---- palette -------------------------------------------------------------
WALL = (247, 232, 205)
FLOOR = (64, 145, 140)
RUG = (238, 201, 160)
CAT = (242, 140, 40)
CAT_DARK = (205, 105, 25)
CREAM = (255, 243, 222)
PINK = (245, 150, 160)
INK = (58, 42, 32)
BLUE = (28, 96, 214)
BLUE_D = (18, 66, 160)
GOLD = (250, 195, 60)
SILVER = (196, 202, 210)
SILVER_D = (140, 148, 158)

# ---- room ----------------------------------------------------------------
rect(0, 0, W, sc(724), WALL)
rect(0, sc(724), W, H, FLOOR)
rect(0, sc(716), W, sc(730), (222, 196, 160))          # skirting
ellipse(sc(512), sc(880), sc(470), sc(118), RUG)       # rug
ellipse(sc(512), sc(880), sc(420), sc(96), (244, 214, 180))

# crooked picture frame on the wall -- knocked askew, nobody knows how
poly([(sc(700), sc(150)), (sc(918), sc(196)), (sc(892), sc(398)),
      (sc(674), sc(352))], (146, 96, 58))
poly([(sc(716), sc(176)), (sc(892), sc(214)), (sc(870), sc(372)),
      (sc(692), sc(334))], (214, 236, 242))
ellipse(sc(782), sc(272), sc(58), sc(30), (90, 160, 200))   # painted fish
poly([(sc(836), sc(272)), (sc(876), sc(238)), (sc(872), sc(306))],
     (90, 160, 200))
ellipse(sc(748), sc(264), sc(7), sc(7), INK)

# ---- spilled paint + tipped can (right) ----------------------------------
ellipse(sc(778), sc(838), sc(158), sc(46), BLUE)       # puddle
ellipse(sc(716), sc(824), sc(96), sc(32), BLUE)
ellipse(sc(838), sc(856), sc(92), sc(30), BLUE_D)
for dx, dy, r in ((920, 806, 11), (948, 852, 8), (884, 896, 10)):
    ellipse(sc(dx), sc(dy), sc(r), sc(r * 0.55), BLUE)

# can lying on its side, mouth toward the puddle
poly([(sc(820), sc(724)), (sc(952), sc(676)), (sc(990), sc(786)),
      (sc(858), sc(834))], SILVER)
poly([(sc(852), sc(714)), (sc(922), sc(690)), (sc(952), sc(782)),
      (sc(882), sc(808))], CREAM)                      # label
poly([(sc(852), sc(714)), (sc(922), sc(690)), (sc(934), sc(730)),
      (sc(864), sc(754))], BLUE)                       # label stripe
ellipse(sc(838), sc(779), sc(32), sc(52), SILVER_D)    # open rim
ellipse(sc(838), sc(779), sc(21), sc(41), BLUE_D)      # paint inside
line(sc(852), sc(806), sc(792), sc(836), sc(16), BLUE)  # drip to puddle

# ---- pawprint trail: puddle -> cat, in front where it cannot hide --------
trail = [(608, 848, -0.55), (532, 884, -0.3)]
for x, y, a in trail:
    pawprint(sc(x), sc(y), S * 1.35, a, BLUE)

# ---- the cat (centre-left), sitting primly -------------------------------
# tail curling round the front, tip dipped in blue
arc(sc(398), sc(800), sc(196), math.radians(30), math.radians(158),
    sc(46), CAT)
for a in (30, 62, 88, 114, 140):                       # tail stripes
    r = math.radians(a)
    x = 398 + 196 * math.cos(r)
    y = 800 + 196 * math.sin(r)
    line(sc(x - 14 * math.cos(r)), sc(y - 14 * math.sin(r)),
         sc(x + 14 * math.cos(r)), sc(y + 14 * math.sin(r)), sc(13), CAT_DARK)

ellipse(sc(392), sc(668), sc(168), sc(196), CAT)       # body
ellipse(sc(392), sc(716), sc(104), sc(138), CREAM)     # chest/belly
for sgn in (-1, 1):                                    # flank stripes
    for dy in (600, 656, 712):
        line(sc(392 + sgn * 128), sc(dy), sc(392 + sgn * 162), sc(dy + 22),
             sc(15), CAT_DARK)

# front legs straight down, paws folded together -- one paw is BLUE
ellipse(sc(338), sc(806), sc(42), sc(96), CAT)
ellipse(sc(446), sc(806), sc(42), sc(96), CAT)
ellipse(sc(338), sc(884), sc(50), sc(30), CREAM)       # clean paw
ellipse(sc(446), sc(884), sc(50), sc(30), BLUE)        # the giveaway paw
for dx in (-18, 0, 18):
    line(sc(338 + dx), sc(866), sc(338 + dx), sc(892), sc(6), INK)
    line(sc(446 + dx), sc(866), sc(446 + dx), sc(892), sc(6), BLUE_D)

# ears
poly([(sc(268), sc(372)), (sc(286), sc(212)), (sc(392), sc(310))], CAT)
poly([(sc(516), sc(372)), (sc(498), sc(212)), (sc(392), sc(310))], CAT)
poly([(sc(292), sc(340)), (sc(302), sc(252)), (sc(362), sc(312))], PINK)
poly([(sc(492), sc(340)), (sc(482), sc(252)), (sc(422), sc(312))], PINK)

# head
ellipse(sc(392), sc(400), sc(158), sc(140), CAT)
ellipse(sc(392), sc(452), sc(96), sc(66), CREAM)       # muzzle
for dx in (-52, 0, 52):                                # forehead stripes
    line(sc(392 + dx), sc(282), sc(392 + dx), sc(322), sc(14), CAT_DARK)

# halo: not a thought in the world
ring(sc(392), sc(178), sc(92), sc(24), sc(11), GOLD)

# face: eyes shut in perfect serenity, tiny smug smile
arc(sc(322), sc(398), sc(34), math.radians(18), math.radians(162),
    sc(11), INK)
arc(sc(462), sc(398), sc(34), math.radians(18), math.radians(162),
    sc(11), INK)
poly([(sc(376), sc(446)), (sc(408), sc(446)), (sc(392), sc(464))], PINK)
arc(sc(374), sc(462), sc(20), math.radians(8), math.radians(150),
    sc(8), INK)
arc(sc(410), sc(462), sc(20), math.radians(30), math.radians(172),
    sc(8), INK)
ellipse(sc(288), sc(452), sc(30), sc(17), PINK)        # blush
ellipse(sc(496), sc(452), sc(30), sc(17), PINK)
for sgn in (-1, 1):                                    # whiskers
    for dy, tilt in ((-14, -10), (2, 0), (18, 12)):
        line(sc(392 + sgn * 78), sc(448 + dy),
             sc(392 + sgn * 196), sc(448 + dy + tilt), sc(6), INK)

# one blue splodge on the cheek, for anyone still doubting
ellipse(sc(500), sc(352), sc(17), sc(13), BLUE)
ellipse(sc(522), sc(372), sc(9), sc(7), BLUE)

# ---- downsample 2x and write PNG -----------------------------------------
ow = oh = 1024
raw = bytearray()
for y in range(oh):
    raw.append(0)
    r0 = (2 * y) * W * 3
    r1 = (2 * y + 1) * W * 3
    for x in range(ow):
        i0 = r0 + 6 * x
        i1 = r1 + 6 * x
        for ch in range(3):
            raw.append((buf[i0 + ch] + buf[i0 + 3 + ch] +
                        buf[i1 + ch] + buf[i1 + 3 + ch] + 2) // 4)


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


png = (b"\x89PNG\r\n\x1a\n" +
       chunk(b"IHDR", struct.pack(">IIBBBBB", ow, oh, 8, 2, 0, 0, 0)) +
       chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
       chunk(b"IEND", b""))
os.makedirs("/output", exist_ok=True)
with open("/output/entry.png", "wb") as f:
    f.write(png)
print("wrote /output/entry.png", len(png), "bytes")
