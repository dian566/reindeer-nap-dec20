#!/usr/bin/env python3
"""One wordless picture: Santa's reindeer caught napping on Christmas Eve.

Pure-stdlib rasterizer (no PIL in the sandbox): shapes are drawn into a
2048x2048 buffer and box-downsampled to 1024x1024 for clean edges,
then written as a PNG with zlib. Output: /output/entry.png
"""
import math
import os
import struct
import zlib

SS = 2
W = H = 1024
BW, BH = W * SS, H * SS
buf = bytearray(BW * BH * 3)


def S(v):
    return v * SS


def put(x, y, rgb):
    if 0 <= x < BW and 0 <= y < BH:
        i = (y * BW + x) * 3
        buf[i:i + 3] = bytes(rgb)


def span(y, x0, x1, rgb):
    if y < 0 or y >= BH:
        return
    x0 = max(0, x0)
    x1 = min(BW - 1, x1)
    if x1 < x0:
        return
    i = (y * BW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)


def rect(x, y, w, h, rgb):
    for yy in range(S(y), S(y + h)):
        span(yy, S(x), S(x + w) - 1, rgb)


def ellipse(cx, cy, rx, ry, rgb, rot=0.0):
    cx, cy, rx, ry = S(cx), S(cy), S(rx), S(ry)
    if rot == 0.0:
        for yy in range(cy - ry, cy + ry + 1):
            t = (yy - cy) / ry
            if abs(t) > 1:
                continue
            dx = int(rx * math.sqrt(1 - t * t))
            span(yy, cx - dx, cx + dx, rgb)
        return
    cosr, sinr = math.cos(rot), math.sin(rot)
    ext = int(math.hypot(rx, ry)) + 1
    for yy in range(cy - ext, cy + ext + 1):
        for xx in range(cx - ext, cx + ext + 1):
            dx, dy = xx - cx, yy - cy
            u = (dx * cosr + dy * sinr) / rx
            v = (-dx * sinr + dy * cosr) / ry
            if u * u + v * v <= 1.0:
                put(xx, yy, rgb)


def circle(cx, cy, r, rgb):
    ellipse(cx, cy, r, r, rgb)


def poly(points, rgb):
    pts = [(S(x), S(y)) for x, y in points]
    ys = [p[1] for p in pts]
    for yy in range(min(ys), max(ys) + 1):
        nodes = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= yy < y1) or (y1 <= yy < y0):
                nodes.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            span(yy, int(a), int(b), rgb)


def line(x0, y0, x1, y1, width, rgb):
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(1, int(dist * SS / max(1, width // 2)))
    for i in range(steps + 1):
        t = i / steps
        circle(round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t),
               max(1, width // 2), rgb)


def polyline(points, width, rgb):
    for a, b in zip(points, points[1:]):
        line(a[0], a[1], b[0], b[1], width, rgb)


def arc(cx, cy, r, a0, a1, width, rgb):
    steps = max(8, int(abs(a1 - a0) * r))
    pts = [(cx + r * math.cos(a0 + (a1 - a0) * i / steps),
            cy + r * math.sin(a0 + (a1 - a0) * i / steps))
           for i in range(steps + 1)]
    polyline([(round(x), round(y)) for x, y in pts], width, rgb)


def curve(p0, p1, p2, width, rgb):
    pts = []
    for i in range(41):
        t = i / 40
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        pts.append((round(x), round(y)))
    polyline(pts, width, rgb)


# palette
SKY_TOP = (16, 24, 66)
SKY_BOT = (52, 74, 140)
MOON = (250, 238, 190)
SNOW = (238, 244, 252)
SNOW_SH = (196, 212, 238)
BROWN = (150, 96, 58)
BROWN_D = (110, 66, 38)
CREAM = (244, 222, 190)
RED = (204, 38, 44)
RED_D = (150, 24, 34)
GOLD = (246, 190, 60)
GREEN = (34, 120, 70)
INK = (38, 26, 30)
PINK = (244, 150, 160)
WHITE = (255, 255, 255)


def sky():
    for y in range(H):
        t = y / H
        rgb = tuple(round(SKY_TOP[i] + (SKY_BOT[i] - SKY_TOP[i]) * t)
                    for i in range(3))
        rect(0, y, W, 1, rgb)
    # stars, deterministic scatter
    seed = 7
    for _ in range(140):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = seed % W
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = seed % 560
        r = 2 + seed % 3
        circle(x, y, r, (255, 250, 220))
    # big warm moon, top right
    circle(858, 148, 92, (255, 246, 200))
    circle(858, 148, 80, MOON)
    circle(828, 122, 13, (238, 222, 168))
    circle(884, 176, 10, (238, 222, 168))
    circle(862, 196, 7, (238, 222, 168))
    # distant pine silhouettes
    for x, h in [(40, 210), (120, 160), (950, 190), (1010, 240), (700, 130)]:
        for i in range(3):
            wdt = 90 - i * 22
            top = 700 - h + i * (h // 3)
            poly([(x - wdt // 2, top + h // 3), (x + wdt // 2, top + h // 3),
                  (x, top)], (24, 58, 62))
        rect(x - 7, 692, 14, 26, (60, 40, 30))
    # snow ground with a soft drift line
    poly([(0, 700), (220, 672), (520, 692), (800, 668), (1024, 696),
          (1024, 1024), (0, 1024)], SNOW)
    ellipse(300, 1010, 420, 90, SNOW_SH)
    ellipse(860, 1030, 380, 100, (214, 226, 246))


def gift(x, y, w, h, box, ribbon):
    rect(x, y, w, h, box)
    rect(x + w // 2 - 6, y, 12, h, ribbon)
    rect(x, y + h // 2 - 6, w, 12, ribbon)
    ellipse(x + w // 2 - 14, y - 8, 16, 10, ribbon, rot=-0.5)
    ellipse(x + w // 2 + 14, y - 8, 16, 10, ribbon, rot=0.5)


def sleigh():
    """Loaded sleigh waiting at right, reins trailing off toward the deer."""
    # runners
    curve((668, 812), (820, 842), (986, 806), 10, GOLD)
    curve((986, 806), (1006, 788), (992, 766), 10, GOLD)
    line(716, 790, 706, 824, 9, GOLD)
    line(920, 786, 928, 820, 9, GOLD)
    # body: bold red hull with gold trim
    poly([(660, 700), (972, 700), (946, 792), (700, 792)], RED)
    poly([(660, 700), (972, 700), (960, 736), (672, 736)], RED_D)
    curve((660, 700), (816, 730), (972, 700), 12, GOLD)
    ellipse(816, 762, 120, 26, (224, 62, 66))
    circle(816, 758, 17, GOLD)
    circle(816, 758, 9, RED_D)
    # seat back + sack of gifts
    poly([(918, 700), (972, 700), (966, 612), (924, 612)], RED_D)
    ellipse(800, 648, 108, 66, (128, 84, 44))
    ellipse(800, 620, 92, 52, (150, 102, 56))
    gift(716, 576, 76, 66, GREEN, GOLD)
    gift(806, 556, 84, 72, (64, 110, 190), WHITE)
    gift(884, 592, 62, 54, (150, 70, 170), GOLD)
    circle(770, 560, 20, RED)
    circle(852, 548, 16, GOLD)
    # lantern hanging at the front, still lit and waiting
    line(664, 706, 640, 740, 6, INK)
    rect(622, 740, 36, 46, GOLD)
    rect(630, 748, 20, 30, (255, 226, 130))
    circle(640, 763, 26, (255, 240, 170))
    rect(622, 740, 36, 8, INK)


def reindeer():
    """The star: sprawled on its back in the snow, fast asleep."""
    # soft shadow + snow kicked up around the body
    ellipse(420, 896, 300, 44, SNOW_SH)
    for x, y, r in [(180, 880, 34), (660, 872, 40), (560, 906, 30),
                    (260, 912, 28)]:
        ellipse(x, y, r, r // 2, WHITE)
    # gift box used as a pillow
    gift(180, 742, 150, 104, (64, 110, 190), GOLD)
    # legs in the air first (behind body), hooves flopped
    for x0, x1, y1, x2, y2 in [(330, 300, 560, 352, 500),
                               (470, 452, 540, 512, 486),
                               (560, 588, 566, 540, 500),
                               (400, 392, 596, 330, 548)]:
        line(x0, 700, x1, y1, 44, BROWN_D)
        line(x1, y1, x2, y2, 36, BROWN)
        ellipse(x2, y2, 30, 20, INK, rot=0.6)
    # big round body, belly up
    ellipse(430, 768, 248, 128, BROWN, rot=-0.08)
    ellipse(452, 742, 176, 92, CREAM, rot=-0.08)
    ellipse(452, 726, 128, 62, (252, 238, 212), rot=-0.08)
    # tail flopped on the snow
    ellipse(678, 820, 44, 26, CREAM, rot=0.5)
    # harness HALF on: one strap buckled across the chest with bells,
    # the other strap undone, dangling loose onto the snow
    polyline([(372, 668), (430, 800), (452, 884)], 34, RED)
    polyline([(372, 668), (430, 800), (452, 884)], 10, GOLD)
    for x, y in [(398, 724), (422, 786), (444, 844)]:
        circle(x, y, 17, GOLD)
        circle(x, y + 5, 6, (160, 110, 20))
    curve((560, 690), (640, 800), (606, 896), 30, RED_D)
    curve((606, 896), (560, 930), (500, 912), 26, RED_D)
    rect(588, 880, 44, 34, GOLD)          # loose buckle, unfastened
    rect(600, 890, 20, 14, SNOW)
    circle(540, 918, 15, GOLD)            # bell in the snow
    # slack reins: sagging from the collar, tangled in a loop, to the sleigh
    curve((340, 700), (460, 880), (596, 884), 9, (90, 52, 34))
    arc(596, 872, 44, 0.2, 5.6, 9, (90, 52, 34))
    curve((632, 850), (660, 780), (668, 712), 9, (90, 52, 34))
    # neck + head resting sideways on the gift pillow
    ellipse(330, 716, 92, 74, BROWN, rot=0.5)
    ellipse(282, 682, 104, 84, BROWN, rot=-0.25)
    # flopped ear
    ellipse(352, 606, 52, 24, BROWN_D, rot=0.9)
    ellipse(352, 606, 34, 13, PINK, rot=0.9)
    # antlers, one with a bauble hooked on it
    for bx, flip in [(322, 1), (234, -1)]:
        polyline([(bx, 612), (bx + 26 * flip, 512), (bx + 58 * flip, 438)],
                 20, (196, 158, 110))
        polyline([(bx + 20 * flip, 536), (bx + 74 * flip, 496)], 15,
                  (196, 158, 110))
        polyline([(bx + 40 * flip, 486), (bx + 96 * flip, 452)], 13,
                  (196, 158, 110))
        polyline([(bx + 14 * flip, 566), (bx - 34 * flip, 522)], 13,
                  (196, 158, 110))
    line(416, 452, 416, 486, 5, GOLD)
    circle(416, 508, 24, RED)
    circle(408, 500, 7, (255, 190, 190))
    # muzzle, big red nose, tongue lolling out, drool
    ellipse(198, 724, 66, 50, CREAM, rot=-0.2)
    circle(172, 700, 30, RED)
    circle(162, 690, 10, (255, 170, 170))
    poly([(182, 762), (236, 756), (232, 812), (190, 820)], PINK)
    ellipse(210, 816, 22, 12, PINK)
    curve((170, 772), (162, 812), (174, 844), 7, (150, 200, 240))
    circle(176, 852, 9, (150, 200, 240))
    # closed sleeping eye (happy arc) + cheek blush
    arc(282, 668, 30, 0.25, 2.9, 11, INK)
    ellipse(324, 716, 26, 15, (240, 170, 150))
    # sleep bubbles drifting up from the nose (no letters, just bubbles)
    for x, y, r in [(172, 632, 13), (224, 578, 20), (284, 512, 28),
                    (358, 434, 38)]:
        circle(x, y, r, (210, 228, 252))
        circle(x - r // 3, y - r // 3, max(3, r // 4), WHITE)


def santa():
    """Santa waiting at the left edge: coffee in hand, foot tapping."""
    ellipse(84, 922, 78, 18, SNOW_SH)
    # boots, one raised mid-tap with motion arcs
    rect(38, 884, 52, 30, INK)
    poly([(104, 862), (158, 848), (164, 876), (108, 890)], INK)
    arc(168, 838, 30, -0.6, 0.9, 7, (120, 140, 190))
    arc(182, 830, 46, -0.6, 0.9, 7, (120, 140, 190))
    # coat + belt + trim
    poly([(34, 906), (44, 660), (128, 660), (140, 906)], RED)
    rect(78, 660, 16, 246, WHITE)
    rect(40, 776, 96, 34, INK)
    rect(72, 780, 30, 26, GOLD)
    rect(82, 787, 10, 12, INK)
    # arm akimbo + arm holding a steaming mug
    polyline([(48, 690), (8, 756), (44, 806)], 34, RED_D)
    circle(46, 808, 17, WHITE)
    polyline([(126, 692), (162, 762), (148, 752)], 34, RED_D)
    rect(116, 724, 44, 38, GREEN)
    arc(164, 742, 15, -1.4, 1.4, 8, GREEN)
    curve((130, 712), (122, 684), (132, 660), 7, (220, 232, 250))
    curve((148, 712), (156, 684), (146, 660), 7, (220, 232, 250))
    # beard, face, hat; eyes half-closed, unimpressed
    ellipse(86, 646, 62, 74, WHITE)
    ellipse(86, 596, 48, 42, (248, 206, 170))
    ellipse(86, 640, 40, 34, WHITE)
    circle(86, 618, 12, (240, 160, 140))
    arc(66, 592, 11, 0.2, 2.9, 7, INK)
    arc(108, 592, 11, 0.2, 2.9, 7, INK)
    line(52, 574, 78, 582, 9, WHITE)
    line(122, 574, 96, 582, 9, WHITE)
    poly([(36, 566), (136, 566), (104, 486), (150, 520)], RED)
    rect(32, 552, 112, 26, WHITE)
    circle(152, 524, 20, WHITE)
    # alarm clock in the snow in front, ignored
    circle(316, 934, 42, GOLD)
    circle(316, 934, 33, WHITE)
    line(316, 934, 316, 910, 7, INK)
    line(316, 934, 336, 946, 7, INK)
    circle(284, 892, 14, RED)
    circle(348, 892, 14, RED)
    line(294, 968, 282, 990, 8, INK)
    line(338, 968, 350, 990, 8, INK)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            acc = [0, 0, 0]
            for dy in range(SS):
                base = ((y * SS + dy) * BW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    acc[0] += buf[i]
                    acc[1] += buf[i + 1]
                    acc[2] += buf[i + 2]
            n = SS * SS
            raw += bytes((acc[0] // n, acc[1] // n, acc[2] // n))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    sky()
    # aurora ribbons + far rooftops so the top half is not empty sky
    for off, col in [(0, (46, 130, 110)), (40, (56, 110, 150)),
                     (80, (96, 82, 150))]:
        curve((-40, 210 + off), (300, 90 + off), (640, 190 + off), 15, col)
    for x, wdt, hgt in [(560, 150, 84), (716, 120, 66)]:
        rect(x, 700 - hgt, wdt, hgt, (30, 40, 84))
        poly([(x - 12, 700 - hgt), (x + wdt + 12, 700 - hgt),
              (x + wdt // 2, 700 - hgt - 52)], (24, 32, 70))
        rect(x + wdt - 34, 700 - hgt - 66, 22, 40, (24, 32, 70))
        for wx in (x + 22, x + wdt // 2 - 11, x + wdt - 44):
            rect(wx, 700 - hgt + 24, 22, 26, (255, 214, 120))
    sleigh()
    reindeer()
    santa()  # foreground left, fully visible, watching the nap
    # falling snow in front, sparse so the gag stays readable
    seed = 99
    for _ in range(90):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = seed % W
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        circle(x, seed % H, 3 + seed % 4, WHITE)
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    size = write_png(out)
    assert size <= 1048576, size
    print(f"wrote {out} {size} bytes {W}x{H}")


if __name__ == "__main__":
    main()
