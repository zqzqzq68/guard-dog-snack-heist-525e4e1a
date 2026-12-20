#!/usr/bin/env python3
"""Wordless sight gag: a proud guard dog waiters snacks to a raccoon.

Pure standard library. Draws a 1024x1024 cartoon with scanline fills,
then writes a PNG to /output/entry.png (or ./entry.png locally).
No text, letters, labels or speech bubbles appear anywhere in the art.
"""

import math
import os
import struct
import zlib

W = H = 1024
INK = (43, 32, 38)
CREAM = (255, 243, 214)
WALL = (178, 222, 210)
WALL_D = (143, 199, 188)
FLOOR = (232, 184, 128)
WOOD = (176, 106, 62)
WOOD_D = (139, 76, 43)
CABINET = (74, 133, 150)
CABINET_D = (54, 104, 122)
DOG = (240, 178, 84)
DOG_D = (205, 132, 52)
DOG_L = (255, 220, 158)
PINK = (244, 114, 140)
RED = (214, 64, 64)
NAVY = (38, 58, 102)
GOLD = (255, 201, 60)
GREY = (128, 134, 150)
GREY_D = (82, 88, 106)
GREY_L = (205, 210, 220)
WHITE = (255, 255, 255)
COOKIE = (196, 126, 66)
CHOC = (92, 52, 34)
GREEN = (92, 184, 110)
PURPLE = (150, 104, 196)

canvas = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        canvas[i:i + 3] = bytes(color)


def span(y, x0, x1, color):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(math.ceil(x0)))
    x1 = min(W - 1, int(math.floor(x1)))
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    canvas[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, color):
    for y in range(int(y0), int(y1) + 1):
        span(y, x0, x1, color)


def ellipse(cx, cy, rx, ry, color, rot=0.0):
    ca, sa = math.cos(rot), math.sin(rot)
    ext = math.sqrt((rx * ca) ** 2 + (ry * sa) ** 2) + 2
    exty = math.sqrt((rx * sa) ** 2 + (ry * ca) ** 2) + 2
    for y in range(int(cy - exty), int(cy + exty) + 1):
        if y < 0 or y >= H:
            continue
        dy = y - cy
        # solve quadratic for x extent of rotated ellipse on this row
        a = (ca / rx) ** 2 + (sa / ry) ** 2
        b = 2 * dy * ca * sa * (1 / rx ** 2 - 1 / ry ** 2)
        c = dy * dy * ((sa / rx) ** 2 + (ca / ry) ** 2) - 1
        disc = b * b - 4 * a * c
        if disc < 0:
            continue
        root = math.sqrt(disc)
        span(y, cx + (-b - root) / (2 * a), cx + (-b + root) / (2 * a), color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, nodes[i], nodes[i + 1], color)


def capsule(x0, y0, x1, y1, r, color):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) / 3))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, color)


def arc(cx, cy, r, a0, a1, width, color):
    steps = max(8, int(abs(a1 - a0) * r / 3))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), width / 2, color)


def outlined_ellipse(cx, cy, rx, ry, color, rot=0.0, line=7):
    ellipse(cx, cy, rx + line, ry + line, INK, rot)
    ellipse(cx, cy, rx, ry, color, rot)


def outlined_polygon(points, color, line=7):
    # stroke each edge thickly first, then fill: gives a cartoon outline
    n = len(points)
    for i in range(n):
        x0, y0 = points[i]
        x1, y1 = points[(i + 1) % n]
        capsule(x0, y0, x1, y1, line / 2 + 1, INK)
    polygon(points, color)


def star(cx, cy, r, color, rot=-math.pi / 2):
    pts = []
    for i in range(10):
        rad = r if i % 2 == 0 else r * 0.45
        a = rot + i * math.pi / 5
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    outlined_polygon(pts, color, 5)


def heart(cx, cy, s, color):
    circle(cx - s * 0.45, cy - s * 0.25, s * 0.52, INK)
    circle(cx + s * 0.45, cy - s * 0.25, s * 0.52, INK)
    polygon([(cx - s * 0.95, cy - s * 0.1), (cx + s * 0.95, cy - s * 0.1),
             (cx, cy + s * 1.05)], INK)
    circle(cx - s * 0.45, cy - s * 0.25, s * 0.42, color)
    circle(cx + s * 0.45, cy - s * 0.25, s * 0.42, color)
    polygon([(cx - s * 0.8, cy - s * 0.08), (cx + s * 0.8, cy - s * 0.08),
             (cx, cy + s * 0.85)], color)


def cookie(cx, cy, r):
    outlined_ellipse(cx, cy, r, r * 0.92, COOKIE, line=5)
    for dx, dy in [(-0.4, -0.25), (0.25, -0.45), (0.45, 0.2),
                   (-0.15, 0.35), (0.05, -0.02)]:
        circle(cx + dx * r, cy + dy * r, max(3, r * 0.13), CHOC)


def sparkle(cx, cy, s, color=GOLD):
    polygon([(cx, cy - s), (cx + s * 0.22, cy - s * 0.22),
             (cx + s, cy), (cx + s * 0.22, cy + s * 0.22),
             (cx, cy + s), (cx - s * 0.22, cy + s * 0.22),
             (cx - s, cy), (cx - s * 0.22, cy - s * 0.22)], color)


def kitchen():
    rect(0, 0, W - 1, 800, WALL)
    rect(0, 800, W - 1, H - 1, FLOOR)
    for x in range(0, W, 128):  # floor boards
        capsule(x, 1024, x + 90, 800, 2, (206, 154, 102))
    # wall tiles, faint
    for y in range(70, 560, 86):
        rect(0, y, W - 1, y + 3, WALL_D)
    # window with moon: it is night, the guard should be guarding
    outlined_polygon([(742, 56), (968, 56), (968, 300), (742, 300)],
                     (38, 62, 96), 9)
    capsule(855, 60, 855, 296, 6, INK)
    capsule(746, 178, 964, 178, 6, INK)
    circle(905, 118, 34, (255, 238, 170))
    circle(890, 106, 30, (38, 62, 96))
    for sx, sy in [(782, 96), (812, 140), (770, 232), (928, 240), (806, 262)]:
        sparkle(sx, sy, 11, (255, 240, 180))
    # shelf with plain snack jars (coloured dots only, never lettering)
    rect(48, 118, 430, 136, WOOD_D)
    for jx, col in [(96, RED), (176, GREEN), (256, PURPLE), (336, GOLD)]:
        outlined_polygon([(jx - 30, 118), (jx - 30, 52), (jx + 30, 52),
                          (jx + 30, 118)], (235, 248, 250), 5)
        rect(jx - 32, 40, jx + 32, 54, col)
        circle(jx - 10, 92, 12, col)
        circle(jx + 13, 80, 10, col)
    # counter the raccoon is raiding
    rect(500, 612, 1023, 648, WOOD)
    rect(500, 612, 1023, 624, (206, 138, 84))
    rect(524, 648, 1023, 918, CABINET)
    for dx in (560, 716, 872):
        outlined_polygon([(dx, 682), (dx + 122, 682), (dx + 122, 872),
                          (dx, 872)], CABINET_D, 5)
        circle(dx + 100, 778, 9, GOLD)
    rect(500, 612, 512, 918, WOOD_D)


def snacks_on_counter():
    # tipped-over empty cookie jar, lid off, crumbs everywhere
    outlined_ellipse(586, 566, 58, 46, (220, 240, 244), rot=0.5, line=6)
    ellipse(560, 540, 30, 22, (170, 205, 214), rot=0.5)
    outlined_ellipse(664, 596, 30, 12, RED, rot=-0.3, line=5)
    for cx, cy, r in [(640, 600, 17), (700, 606, 14), (958, 600, 16),
                      (908, 608, 12)]:
        cookie(cx, cy, r)
    # cake under a dome, untouched: the thief has priorities
    outlined_ellipse(972, 540, 52, 62, (235, 248, 250), line=5)
    polygon([(932, 596), (1012, 596), (1000, 548), (944, 548)], PINK)
    circle(972, 540, 13, RED)
    # cheese wedge and a donut by the sack
    outlined_polygon([(884, 606), (946, 606), (946, 562)], GOLD, 5)
    circle(928, 590, 8, (230, 170, 40))
    circle(908, 598, 6, (230, 170, 40))


def raccoon():
    # striped tail curling round the sack, very pleased with itself
    for i, (tx, ty) in enumerate([(918, 560), (952, 522), (962, 472),
                                  (946, 424), (912, 396)]):
        circle(tx, ty, 34 - i * 2, GREY_D if i % 2 else GREY)
    circle(912, 396, 24, GREY_L)
    # overflowing loot sack
    outlined_ellipse(884, 540, 72, 76, (112, 82, 58), line=7)
    outlined_polygon([(838, 486), (930, 486), (906, 442), (862, 442)],
                     (88, 62, 42), 6)
    cookie(862, 446, 24)
    cookie(904, 438, 21)
    outlined_ellipse(884, 424, 17, 26, PINK, rot=0.4, line=4)  # donut
    circle(884, 424, 8, CREAM)
    # body sitting on the counter
    outlined_ellipse(786, 520, 86, 92, GREY, line=7)
    ellipse(786, 548, 54, 62, GREY_L)
    # feet dangling smugly over the counter edge
    outlined_ellipse(724, 622, 34, 20, GREY_D, rot=0.3, line=5)
    outlined_ellipse(812, 630, 34, 20, GREY_D, rot=-0.2, line=5)
    # one paw hauling the sack shut, the other reaching for the tray
    capsule(842, 500, 884, 470, 20, INK)
    capsule(842, 500, 884, 470, 14, GREY)
    circle(888, 466, 17, GREY_D)
    capsule(724, 486, 656, 452, 19, INK)
    capsule(724, 486, 656, 452, 13, GREY)
    circle(650, 450, 16, GREY_D)
    # head with mask, stuffed cheeks, eyes shut in bliss
    outlined_polygon([(716, 330), (742, 268), (776, 318)], GREY_D, 6)
    outlined_polygon([(856, 330), (830, 268), (796, 318)], GREY_D, 6)
    polygon([(730, 318), (744, 288), (760, 316)], PINK)
    polygon([(842, 318), (828, 288), (812, 316)], PINK)
    outlined_ellipse(786, 384, 88, 76, GREY, line=7)
    ellipse(786, 420, 56, 40, GREY_L)
    # bulging cheeks full of stolen cookies
    outlined_ellipse(712, 438, 30, 26, GREY_L, line=5)
    outlined_ellipse(860, 438, 30, 26, GREY_L, line=5)
    cookie(700, 466, 15)
    # bandit mask
    ellipse(786, 366, 84, 34, GREY_D)
    arc(748, 362, 17, math.pi * 0.15, math.pi * 0.85, 8, WHITE)
    arc(824, 362, 17, math.pi * 0.15, math.pi * 0.85, 8, WHITE)
    # smug grin, crumb on chin, nose up
    outlined_ellipse(786, 404, 17, 12, INK, line=2)
    arc(786, 410, 34, math.pi * 0.12, math.pi * 0.88, 8, INK)
    circle(812, 452, 6, COOKIE)
    circle(762, 458, 5, COOKIE)
    sparkle(700, 300, 16)
    sparkle(884, 318, 13)


def dog():
    # wagging tail: one fat curve, ghosted, plus motion arcs
    for tx, ty, col in [(110, 612, (232, 164, 92)), (92, 690, DOG_D)]:
        capsule(240, 770, 150, 742, 30, INK)
        capsule(150, 742, tx, ty, 30, INK)
        capsule(240, 770, 150, 742, 22, col)
        capsule(150, 742, tx, ty, 22, col)
    arc(168, 692, 118, math.pi * 0.92, math.pi * 1.42, 9, INK)
    arc(168, 692, 152, math.pi * 0.96, math.pi * 1.38, 9, INK)
    # hind legs and big feet: standing up like a waiter
    capsule(300, 800, 282, 928, 52, INK)
    capsule(300, 800, 282, 928, 43, DOG)
    capsule(452, 800, 478, 928, 52, INK)
    capsule(452, 800, 478, 928, 43, DOG)
    outlined_ellipse(272, 950, 78, 34, DOG_L, line=7)
    outlined_ellipse(500, 950, 78, 34, DOG_L, line=7)
    for tx in (232, 272, 312, 460, 500, 540):
        capsule(tx, 930, tx, 958, 5, INK)
    # round proud belly
    outlined_ellipse(382, 682, 196, 228, DOG, line=8)
    ellipse(382, 724, 128, 162, DOG_L)
    # red collar and a big shiny guard badge he is showing off
    arc(382, 548, 118, math.pi * 0.08, math.pi * 0.92, 34, INK)
    arc(382, 548, 118, math.pi * 0.08, math.pi * 0.92, 24, RED)
    star(382, 690, 46, GOLD)
    # left paw: enthusiastic thumbs-up to the viewer
    capsule(224, 640, 150, 540, 46, INK)
    capsule(224, 640, 150, 540, 37, DOG)
    outlined_ellipse(142, 516, 44, 50, DOG_L, line=7)
    for fx, fy in [(112, 446), (144, 432), (176, 446)]:  # waving toes
        capsule(142, 486, fx, fy, 17, INK)
        capsule(142, 486, fx, fy, 11, DOG_L)
    ellipse(142, 522, 20, 15, PINK)  # paw pad
    # right arm stretched out, balancing the serving tray
    capsule(540, 620, 648, 528, 46, INK)
    capsule(540, 620, 648, 528, 37, DOG)
    outlined_ellipse(652, 516, 42, 30, DOG_L, line=6)
    # silver tray piled with cookies, presented to the thief
    outlined_ellipse(668, 472, 128, 26, GREY_L, line=6)
    ellipse(668, 464, 112, 18, WHITE)
    cookie(596, 438, 34)
    cookie(656, 424, 38)
    cookie(720, 438, 34)
    cookie(628, 398, 30)
    cookie(692, 396, 30)
    # floppy ears flying with excitement
    outlined_ellipse(196, 330, 62, 128, DOG_D, rot=0.35, line=8)
    outlined_ellipse(568, 330, 62, 128, DOG_D, rot=-0.35, line=8)
    ellipse(206, 348, 34, 88, (232, 164, 92), rot=0.35)
    ellipse(558, 348, 34, 88, (232, 164, 92), rot=-0.35)
    # huge dopey head
    outlined_ellipse(382, 356, 196, 182, DOG, line=8)
    ellipse(382, 292, 120, 74, (248, 198, 110))
    # guard cap, worn at a jaunty angle, star badge, no lettering
    outlined_ellipse(382, 196, 158, 76, NAVY, rot=-0.07, line=8)
    outlined_ellipse(382, 238, 196, 34, (28, 42, 78), rot=-0.07, line=7)
    star(382, 188, 34, GOLD)
    # eyes: wide, sparkling, looking at the viewer for approval
    for ex in (306, 458):
        outlined_ellipse(ex, 330, 40, 48, WHITE, line=6)
        circle(ex + 8, 338, 19, INK)
        circle(ex + 15, 330, 7, WHITE)
    arc(306, 268, 42, math.pi * 1.15, math.pi * 1.75, 11, INK)
    arc(458, 268, 42, math.pi * 1.25, math.pi * 1.85, 11, INK)
    # muzzle, nose, enormous grin, tongue lolling
    outlined_ellipse(382, 448, 118, 82, DOG_L, line=7)
    outlined_ellipse(382, 402, 42, 30, INK, line=3)
    ellipse(368, 392, 14, 8, (110, 96, 104))
    polygon([(292, 452), (472, 452), (446, 526), (382, 544), (318, 526)],
            INK)
    polygon([(306, 460), (458, 460), (440, 516), (382, 530), (324, 516)],
            (122, 44, 52))
    rect(312, 458, 452, 484, WHITE)  # big goofy front teeth
    for tx in (348, 384, 420):
        capsule(tx, 460, tx, 482, 3, INK)
    capsule(312, 484, 452, 484, 3, INK)
    outlined_ellipse(404, 528, 40, 52, PINK, rot=0.25, line=6)
    capsule(404, 492, 412, 552, 5, (205, 80, 108))
    # rosy cheeks of pure pride
    ellipse(238, 430, 34, 22, (248, 160, 140))
    ellipse(526, 430, 34, 22, (248, 160, 140))
    heart(150, 300, 30, PINK)
    heart(622, 268, 24, RED)
    heart(560, 180, 18, PINK)
    sparkle(120, 420, 18)
    sparkle(646, 356, 15)


def foreground():
    # the thief's paw, drawn last, snatching a cookie off the tray
    capsule(724, 486, 692, 428, 20, INK)
    capsule(724, 486, 692, 428, 13, GREY)
    circle(690, 424, 18, GREY_D)
    for fx, fy in [(672, 406), (692, 400), (710, 410)]:
        capsule(690, 420, fx, fy, 7, GREY_D)
    # cookie trail across the floor: evidence, ignored by the guard
    for cx, cy, r in [(612, 966, 22), (700, 932, 18), (788, 972, 24),
                      (884, 940, 18), (656, 884, 14)]:
        cookie(cx, cy, r)
    # his empty food bowl, pushed aside for the guest of honour
    outlined_polygon([(96, 972), (252, 972), (228, 1012), (120, 1012)],
                     RED, 6)
    ellipse(174, 972, 78, 14, (240, 120, 110))


def write_png(path):
    raw = b"".join(b"\x00" + bytes(canvas[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    kitchen()
    snacks_on_counter()
    raccoon()
    dog()
    foreground()
    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    size = write_png(out)
    print(f"wrote {out} {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
