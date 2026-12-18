#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard - one-frame gag.

Draws a close-up orange cat caught sitting on a keyboard: huge innocent
eyes, one paw still planted on the keys, the other raised in a "wasn't me"
gesture, glowing gibberish on the monitor behind, a popped keycap and a
spilled coffee for the extra gag. Stdlib only; writes /output/entry.png.
"""
import os
import struct
import zlib

W = 1024
H = 1024

# ---------- canvas ----------
buf = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def blend_px(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = int(buf[i] * (1 - a) + c[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + c[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + c[2] * a)


def fill_rect(x0, y0, x1, y1, c):
    x0, y0 = max(0, int(x0)), max(0, int(y0))
    x1, y1 = min(W - 1, int(x1)), min(H - 1, int(y1))
    for y in range(y0, y1 + 1):
        base = y * W * 3
        for x in range(x0, x1 + 1):
            i = base + x * 3
            buf[i], buf[i + 1], buf[i + 2] = c


def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = int(cx), int(cy), int(rx), int(ry)
    for y in range(cy - ry, cy + ry + 1):
        if y < 0 or y >= H:
            continue
        dy = (y - cy) / ry if ry else 0
        span = rx * (1 - dy * dy) ** 0.5 if abs(dy) <= 1 else 0
        x0, x1 = int(cx - span), int(cx + span)
        base = y * W * 3
        for x in range(max(0, x0), min(W - 1, x1) + 1):
            i = base + x * 3
            buf[i], buf[i + 1], buf[i + 2] = c


def ellipse_outline(cx, cy, rx, ry, c, thick=6):
    ellipse(cx, cy, rx, ry, c)
    ellipse(cx, cy, rx - thick, ry - thick, (0, 0, 0))


def polygon(pts, c):
    ys = [p[1] for p in pts]
    y0, y1 = max(0, int(min(ys))), min(H - 1, int(max(ys)))
    n = len(pts)
    for y in range(y0, y1 + 1):
        nodes = []
        for i in range(n):
            x1, yy1 = pts[i]
            x2, yy2 = pts[(i + 1) % n]
            if (yy1 <= y < yy2) or (yy2 <= y < yy1):
                if yy2 != yy1:
                    nodes.append(x1 + (y - yy1) * (x2 - x1) / (yy2 - yy1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            xa, xb = int(nodes[i]), int(nodes[i + 1])
            base = y * W * 3
            for x in range(max(0, xa), min(W - 1, xb) + 1):
                j = base + x * 3
                buf[j], buf[j + 1], buf[j + 2] = c


def thick_line(x0, y0, x1, y1, c, w=6):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    r = w // 2
    for s in range(steps + 1):
        x = int(x0 + (x1 - x0) * s / steps)
        y = int(y0 + (y1 - y0) * s / steps)
        ellipse(x, y, r, r, c)


def arc(cx, cy, rx, ry, a0, a1, c, w=7):
    import math
    steps = 60
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        x = int(cx + rx * math.cos(a))
        y = int(cy + ry * math.sin(a))
        ellipse(x, y, w // 2, w // 2, c)


def rounded_rect(x0, y0, x1, y1, r, c):
    fill_rect(x0 + r, y0, x1 - r, y1, c)
    fill_rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, c)


# ---------- 5x7 bitmap font (gibberish) ----------
FONT = {
    'a': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'b': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'c': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'd': ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    'e': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'f': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'g': ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    'h': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'i': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    'j': ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    'k': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    'l': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'm': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    'n': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'o': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'p': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    'q': ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    'r': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    's': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    't': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'u': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    'v': ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    'w': ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    'x': ["10001", "01010", "00100", "00100", "00100", "01010", "10001"],
    'y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    'z': ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    ';': ["00100", "00100", "00000", "00000", "00100", "00100", "01000"],
    ',': ["00000", "00000", "00000", "00000", "00100", "00100", "01000"],
    '.': ["00000", "00000", "00000", "00000", "00000", "00110", "00110"],
    '/': ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    ' ': ["00000"] * 7,
}


def draw_text(x, y, s, c, scale=3, glow=True):
    if glow:
        for dy in (-2, 0, 2):
            for dx in (-2, 0, 2):
                if dx or dy:
                    draw_text_plain(x + dx, y + dy, s, (30, 120, 70), scale)
    draw_text_plain(x, y, s, c, scale)


def draw_text_plain(x, y, s, c, scale=3):
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for r in range(7):
            for col in range(5):
                if g[r][col] == '1':
                    fill_rect(cx + col * scale, y + r * scale,
                              cx + col * scale + scale - 1, y + r * scale + scale - 1, c)
        cx += 6 * scale


# ---------- palette ----------
WALL_TOP = (38, 48, 92)
WALL_BOT = (24, 30, 64)
DESK = (122, 82, 52)
DESK_D = (92, 60, 38)
SCREEN_BG = (10, 26, 34)
SCREEN_GLOW = (16, 44, 52)
FRAME = (22, 24, 34)
GIB = (140, 255, 170)
GIB2 = (200, 255, 215)
ORANGE = (245, 158, 11)
ORANGE_D = (217, 119, 6)
ORANGE_L = (251, 191, 36)
CREAM = (255, 243, 214)
PINK = (244, 114, 182)
PINK_D = (219, 39, 119)
KEY = (226, 232, 240)
KEY_D = (148, 163, 184)
KEY_SH = (71, 85, 105)
KB_BASE = (30, 36, 54)
COFFEE = (101, 58, 28)
INK = (30, 27, 24)

# ---------- background wall ----------
for y in range(H):
    t = y / H
    c = (int(WALL_TOP[0] * (1 - t) + WALL_BOT[0] * t),
         int(WALL_TOP[1] * (1 - t) + WALL_BOT[1] * t),
         int(WALL_TOP[2] * (1 - t) + WALL_BOT[2] * t))
    fill_rect(0, y, W - 1, y, c)

# desk
fill_rect(0, 760, W - 1, H - 1, DESK)
fill_rect(0, 760, W - 1, 776, DESK_D)

# ---------- monitor (behind cat) ----------
rounded_rect(70, 36, 954, 400, 26, FRAME)
rounded_rect(92, 58, 932, 378, 14, SCREEN_BG)
# screen glow wash
for y in range(58, 379):
    for x in range(92, 933):
        if (x + y) % 3 == 0:
            blend_px(x, y, SCREEN_GLOW, 0.35)
# monitor stand
fill_rect(472, 400, 552, 452, FRAME)
polygon([(420, 452), (604, 452), (640, 478), (384, 478)], FRAME)

# gibberish lines on screen (keyboard mash, no real words)
lines = [
    "asdfjkl; asdfjkl; qwertyuiop",
    "qwertyuiop zxcvbnm,./ asdfghjkl",
    "jkl;asdf qwer tyuiop zxcvbnm",
    "zxcvbnm,./ asdfghjkl; qwerty",
    "poiuytrewq lkjhgfdsa mnbvcxz",
    "asdf asdf jkl; jkl; qwer qwer",
]
ly = 78
for i, ln in enumerate(lines):
    draw_text(118, ly, ln, GIB if i % 2 == 0 else GIB2, scale=4)
    ly += 44
# blinking cursor block after last line
fill_rect(118 + 18 * 24, ly - 44, 118 + 18 * 24 + 18, ly - 44 + 26, GIB)
# "sent" paper-plane twist icon top-right of screen
polygon([(820, 84), (900, 108), (848, 140), (838, 114)], GIB2)
polygon([(848, 140), (900, 108), (866, 158)], GIB)
thick_line(820, 84, 848, 140, SCREEN_BG, 4)

# ---------- cat body (sitting, center) ----------
# (tail is drawn later, draped over the front-left corner of the keyboard)
# body
ellipse(512, 700, 300, 210, ORANGE)
ellipse(512, 730, 190, 150, CREAM)
# body stripes
for sx in (330, 390, 634, 694):
    thick_line(sx, 620, sx - 14, 700, ORANGE_D, 12)

# ---------- head ----------
HX, HY = 512, 420
# ears slightly back (tilted outward/down = caught look)
polygon([(HX - 250, HY - 120), (HX - 300, HY - 300), (HX - 110, HY - 210)], ORANGE)
polygon([(HX + 250, HY - 120), (HX + 300, HY - 300), (HX + 110, HY - 210)], ORANGE)
polygon([(HX - 238, HY - 150), (HX - 272, HY - 262), (HX - 150, HY - 200)], PINK)
polygon([(HX + 238, HY - 150), (HX + 272, HY - 262), (HX + 150, HY - 200)], PINK)
# head shape
ellipse(HX, HY, 278, 238, ORANGE)
ellipse(HX, HY + 60, 278, 190, ORANGE)
# forehead stripes
for sx, ln in ((-90, 70), (-32, 84), (32, 84), (90, 70)):
    thick_line(HX + sx, HY - 225, HX + sx, HY - 225 + ln, ORANGE_D, 16)
# cheek stripes
for sgn in (-1, 1):
    thick_line(HX + sgn * 250, HY + 10, HX + sgn * 196, HY + 26, ORANGE_D, 11)
    thick_line(HX + sgn * 244, HY + 58, HX + sgn * 194, HY + 66, ORANGE_D, 11)
# muzzle
ellipse(HX, HY + 118, 150, 96, CREAM)
# nose
polygon([(HX - 26, HY + 84), (HX + 26, HY + 84), (HX, HY + 112)], PINK_D)
# mouth: small flat sheepish "who, me?" line, corners turned down
thick_line(HX - 44, HY + 128, HX + 44, HY + 128, INK, 7)
thick_line(HX - 44, HY + 128, HX - 56, HY + 140, INK, 7)
thick_line(HX + 44, HY + 128, HX + 56, HY + 140, INK, 7)
thick_line(HX, HY + 112, HX, HY + 128, INK, 6)
# whiskers
for sgn in (-1, 1):
    thick_line(HX + sgn * 90, HY + 100, HX + sgn * 300, HY + 78, (255, 255, 255), 5)
    thick_line(HX + sgn * 92, HY + 122, HX + sgn * 302, HY + 124, (255, 255, 255), 5)
    thick_line(HX + sgn * 88, HY + 142, HX + sgn * 292, HY + 168, (255, 255, 255), 5)

# huge innocent eyes looking up at viewer
for sgn in (-1, 1):
    ex = HX + sgn * 118
    ellipse(ex, HY - 30, 74, 88, (255, 255, 255))
    ellipse(ex, HY - 46, 46, 56, (34, 120, 60))       # green iris, pupils high = looking up
    ellipse(ex, HY - 50, 30, 40, INK)                  # big pupil
    ellipse(ex - 12, HY - 66, 12, 12, (255, 255, 255))  # sparkle
    ellipse(ex + 14, HY - 34, 6, 6, (255, 255, 255))
    # raised innocent brows
    arc(ex, HY - 118, 62, 30, 3.5, 5.9, ORANGE_D, 12)

# blush of guilt
for sgn in (-1, 1):
    for dx in range(-40, 41, 4):
        for dy in range(-14, 15, 4):
            if (dx / 40) ** 2 + (dy / 14) ** 2 < 1:
                blend_px(HX + sgn * 200 + dx, HY + 86 + dy, PINK, 0.45)

# sweat drop of panic (extra gag)
polygon([(HX + 268, HY - 150), (HX + 292, HY - 96), (HX + 244, HY - 96)], (125, 211, 252))
ellipse(HX + 268, HY - 96, 24, 20, (125, 211, 252))
ellipse(HX + 260, HY - 104, 7, 9, (224, 242, 254))

# ---------- raised "wasn't me" paw (left, palm out) ----------
thick_line(300, 660, 196, 560, ORANGE, 64)
ellipse(186, 540, 62, 70, ORANGE)
ellipse(186, 548, 30, 34, PINK)  # main pad
for tx, ty in ((150, 496), (186, 486), (222, 496)):
    ellipse(tx, ty, 14, 16, PINK)  # toe beans

# ---------- keyboard (foreground) ----------
polygon([(60, 830), (964, 830), (1010, 1006), (14, 1006)], KB_BASE)
polygon([(60, 830), (964, 830), (1010, 1006), (14, 1006)], KB_BASE)
# key rows (chunky, perspective-ish)
rows = [
    (848, 34, 13),
    (892, 38, 12),
    (940, 42, 11),
]
key_w = 64
for ri, (ry, kh, n) in enumerate(rows):
    total = n * key_w + (n - 1) * 8
    x0 = (W - total) // 2 + ri * 14
    for ci in range(n):
        kx = x0 + ci * (key_w + 8)
        pressed = (ri == 1 and ci in (5, 6)) or (ri == 0 and ci == 6)
        top = ry + (10 if pressed else 0)
        rounded_rect(kx, top, kx + key_w, top + kh, 8, KEY_D if pressed else KEY_SH)
        rounded_rect(kx + 4, top + 3, kx + key_w - 4, top + kh - 6, 7, KEY)
        # letter dots on keys (glyph-ish marks)
        fill_rect(kx + 26, top + 12, kx + 38, top + 20, KEY_D)
# spacebar
rounded_rect(332, 940, 692, 982, 10, KEY_SH)
rounded_rect(338, 943, 686, 976, 8, KEY)

# haunches + belly bottom drawn OVER the top keys: the cat is sitting ON it
ellipse(512, 862, 262, 96, ORANGE)
ellipse(512, 878, 168, 66, CREAM)
ellipse(300, 866, 96, 62, ORANGE)
ellipse(724, 866, 96, 62, ORANGE)
thick_line(268, 838, 262, 886, ORANGE_D, 11)
thick_line(756, 838, 762, 886, ORANGE_D, 11)
# hind feet resting on the keys at both sides
ellipse(282, 922, 62, 30, ORANGE_L)
ellipse(742, 922, 62, 30, ORANGE_L)
for fx in (256, 282, 308, 716, 742, 768):
    thick_line(fx, 910, fx, 932, ORANGE_D, 5)

# tail draped over the front-left corner of the keyboard, tip flicking up
thick_line(330, 896, 210, 946, ORANGE, 38)
thick_line(210, 946, 118, 940, ORANGE, 34)
thick_line(118, 940, 92, 884, ORANGE, 30)
ellipse(90, 872, 22, 28, ORANGE_L)
thick_line(252, 922, 244, 948, ORANGE_D, 10)
thick_line(168, 936, 162, 958, ORANGE_D, 9)
thick_line(104, 908, 96, 930, ORANGE_D, 8)

# popped-off keycap flying (extra gag) + motion lines
thick_line(700, 800, 742, 762, (255, 255, 255), 6)
thick_line(724, 816, 770, 786, (255, 255, 255), 6)
polygon([(742, 742), (806, 724), (820, 782), (756, 800)], KEY_SH)
polygon([(750, 748), (800, 734), (810, 776), (760, 790)], KEY)
draw_text_plain(766, 744, "x", (100, 116, 139), scale=3)

# ---------- paw planted on keys (right-center, pressing) ----------
thick_line(640, 640, 620, 820, ORANGE, 78)
ellipse(616, 852, 86, 58, ORANGE)
ellipse(616, 862, 56, 36, ORANGE_L)
for tx in (566, 600, 634, 668):
    ellipse(tx, 896, 17, 14, ORANGE_L)
    thick_line(tx, 884, tx, 900, ORANGE_D, 5)

# ---------- spilled coffee (right) ----------
ellipse(884, 952, 96, 26, COFFEE)
ellipse(884, 948, 70, 18, (140, 90, 45))
polygon([(856, 884), (928, 900), (920, 940), (848, 924)], (248, 250, 252))
polygon([(856, 884), (928, 900), (924, 912), (852, 896)], (220, 38, 38))
arc(934, 912, 22, 18, -1.2, 1.2, (248, 250, 252), 8)
thick_line(880, 906, 906, 940, COFFEE, 7)

# ---------- PNG write ----------
def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(buf[y * W * 3:(y + 1) * W * 3])
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        c += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return c

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    try:
        os.makedirs("/output", exist_ok=True)
        write_png("/output/entry.png")
    except OSError:
        os.makedirs("output", exist_ok=True)
        write_png("output/entry.png")


if __name__ == "__main__":
    main()
