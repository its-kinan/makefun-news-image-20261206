#!/usr/bin/env python3
"""THE SUNDAY GLOBE - one-page front page for Sunday 6 December 2026.

Pure stdlib (zlib + struct only). Draws a 1024x1024 newspaper front page
with one lead story and five smaller stories, every story naming its source
and the date 6 December 2026. Deterministic: no network, no clock, no
unseeded randomness. Writes /output/entry.png.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is blank.
FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    'a': (".....", ".....", ".###.", "....#", ".####", "#...#", ".###."),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".###.", "#....", "#....", "#....", ".###."),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    'g': (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    'j': ("....#", ".....", "..##.", "...#.", "...#.", "...#.", ".##.."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", "####.", "#...#", "#...#", "####.", "#....", "#...."),
    'q': (".....", ".####", "#...#", "#...#", ".####", "....#", "....#"),
    'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", "#...#", "#...#", "#...#", ".####", "....#", ".###."),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".....", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
    ':': (".....", ".##..", ".....", ".....", ".....", ".##..", "....."),
    ';': (".....", ".##..", ".....", ".....", ".##..", "..#..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '-': (".....", ".....", ".....", ".####", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '+': (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    '=': (".....", ".....", ".####", ".....", ".####", ".....", "....."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.#.#", "#..##"),
}


def char_width(scale):
    return 6 * scale


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap_text(text, scale, max_w):
    """Greedy word wrap; returns list of lines."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:(yy * self.w + x1) * 3] = bytes(c) * (x1 - x0)

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            self.fill_rect(x - t // 2, y - t // 2, t, t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def fill_circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def fill_poly(self, pts, c):
        """Scanline polygon fill."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    if y1 != y0:
                        xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, c)

    def fill_semicircle_lower(self, cx, cy, r, c):
        """Lower half of a disc (rows cy..cy+r)."""
        for yy in range(cy, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def fill_semicircle_upper(self, cx, cy, r, c):
        """Upper half of a disc (rows cy-r..cy)."""
        for yy in range(cy - r, cy + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def draw_text(self, x, y, text, scale, color):
        cx = x
        for ch in text:
            glyph = FONT.get(ch, FONT[' '])
            for r, row in enumerate(glyph):
                for col, cell in enumerate(row):
                    if cell == '#':
                        self.fill_rect(cx + col * scale, y + r * scale,
                                       scale, scale, color)
            cx += 6 * scale
        return cx

    def draw_text_centered(self, cx, y, text, scale, color):
        self.draw_text(cx - text_width(text, scale) // 2, y, text, scale, color)

    def draw_wrapped(self, x, y, text, scale, color, max_w, leading=None):
        if leading is None:
            leading = 7 * scale + 3
        yy = y
        for line in wrap_text(text, scale, max_w):
            self.draw_text(x, yy, line, scale, color)
            yy += leading
        return yy

# ------------------------------------------------------------------ palette
PAPER = (247, 243, 232)
CARD = (255, 253, 246)
INK = (26, 26, 26)
RED = (163, 22, 33)
NAVY = (31, 58, 95)
GRAY = (96, 92, 84)
SKY = (176, 212, 236)
SKY2 = (140, 190, 224)
SEA = (34, 88, 128)
SEA2 = (22, 66, 100)
SUN = (240, 178, 44)
GOLD = (201, 162, 39)
GREEN = (46, 125, 50)
ORANGE = (224, 110, 26)
FLAME = (244, 162, 30)
DARK = (20, 20, 20)
STEEL = (90, 100, 110)
WHITE = (255, 255, 255)


# ------------------------------------------------------------------ scenes
def scene_f16(cv, x, y, w, h):
    """Jet over the Strait of Hormuz, drone boat below, low sun."""
    horizon = y + int(h * 0.62)
    cv.fill_rect(x, y, w, horizon - y, SKY)
    cv.fill_rect(x, y, w, 6, SKY2)
    cv.fill_rect(x, horizon, w, y + h - horizon, SEA)
    cv.fill_rect(x, horizon, w, 3, SEA2)
    # sun
    sx, sy = x + w - 70, y + 26
    cv.fill_circle(sx, sy, 20, SUN)
    cv.fill_circle(sx, sy, 14, (246, 198, 90))
    # clouds
    for cx, cy, r in ((x + 70, y + 22, 14), (x + 92, y + 26, 10),
                      (x + 250, y + 16, 12), (x + 268, y + 20, 9)):
        cv.fill_circle(cx, cy, r, WHITE)
    # jet silhouette
    jx, jy = x + w // 2 - 90, y + 34
    cv.fill_poly([(jx, jy + 12), (jx + 150, jy + 12), (jx + 180, jy + 18),
                  (jx + 150, jy + 22), (jx + 60, jy + 26), (jx + 30, jy + 40),
                  (jx + 18, jy + 26), (jx, jy + 20)], DARK)
    cv.fill_poly([(jx + 70, jy + 12), (jx + 96, jy - 12), (jx + 104, jy + 12)],
                 DARK)
    cv.fill_poly([(jx + 70, jy + 22), (jx + 96, jy + 44), (jx + 104, jy + 22)],
                 DARK)
    # waves
    for wy in (horizon + 10, horizon + 24, horizon + 38):
        for wx in range(x + 8, x + w - 30, 46):
            cv.line(wx, y + wy, wx + 26, y + wy, (150, 200, 228), 2)
    # drone boat
    bx, by = x + 90, y + h - 34
    cv.fill_poly([(bx, by), (bx + 84, by), (bx + 72, by + 14),
                  (bx + 12, by + 14)], (60, 60, 60))
    cv.fill_rect(bx + 34, by - 16, 4, 16, (60, 60, 60))
    cv.fill_rect(bx + 30, by - 20, 12, 5, RED)
    cv.fill_circle(bx + 88, by + 6, 3, WHITE)
    # wake
    cv.line(bx - 30, by + 12, bx + 8, by + 12, WHITE, 2)
    cv.line(bx - 18, by + 16, bx + 20, by + 16, WHITE, 2)


def scene_waltz(cv, x, y, w, h):
    """Podium, flags, microphones."""
    cv.fill_rect(x, y, w, h, NAVY)
    if h < 60:
        # compact strip: two flags only
        fx, fy = x + 16, y + 6
        cv.fill_rect(fx, fy, 74, 24, WHITE)
        for i in range(4):
            cv.fill_rect(fx, fy + i * 6, 74, 3, RED)
        cv.fill_rect(fx, fy, 30, 12, NAVY)
        cv.vline(fx - 3, fy - 2, 28, GOLD, 3)
        fx2 = x + w - 90
        cv.fill_rect(fx2, fy, 74, 24, (66, 130, 200))
        cv.fill_circle(fx2 + 37, fy + 12, 7, WHITE)
        cv.vline(fx2 + 77, fy - 2, 28, GOLD, 3)
        return
    cv.fill_rect(x, y + h - 26, w, 26, (18, 34, 58))
    px = x + w // 2 - 52
    cv.fill_rect(px, y + h - 62, 104, 62, (122, 82, 46))
    cv.fill_rect(px, y + h - 62, 104, 6, (150, 106, 62))
    # figure
    cv.fill_circle(x + w // 2, y + h - 96, 15, (232, 196, 160))
    cv.fill_poly([(x + w // 2 - 26, y + h - 78), (x + w // 2 + 26, y + h - 78),
                  (x + w // 2 + 18, y + h - 62), (x + w // 2 - 18, y + h - 62)],
                 (40, 40, 48))
    cv.fill_rect(x + w // 2 - 3, y + h - 78, 6, 16, RED)
    # microphones
    cv.line(x + w // 2 - 20, y + h - 62, x + w // 2 - 30, y + h - 80, DARK, 3)
    cv.fill_circle(x + w // 2 - 31, y + h - 82, 4, DARK)
    cv.line(x + w // 2 + 20, y + h - 62, x + w // 2 + 30, y + h - 80, DARK, 3)
    cv.fill_circle(x + w // 2 + 31, y + h - 82, 4, DARK)


def scene_nvidia(cv, x, y, w, h):
    """Chip and falling chart line."""
    cv.fill_rect(x, y, w, h, (16, 26, 20))
    # chart bars, falling
    base = y + h - 10
    bars = [34, 30, 26, 20, 16, 10]
    if h < 60:
        bars = [int(b * (h - 12) / 34) for b in bars]
    bw = (w - 20) // len(bars)
    for i, bh in enumerate(bars):
        bx = x + 10 + i * bw
        cv.fill_rect(bx, base - bh, bw - 4, bh, (58, 160, 90) if i < 2
                     else (200, 60, 50))
    # red arrow down across
    cv.line(x + 14, y + 10, x + w - 14, y + h - 22, RED, 3)
    cv.fill_poly([(x + w - 14, y + h - 22), (x + w - 30, y + h - 24),
                  (x + w - 16, y + h - 8)], RED)
    if h < 60:
        return
    # chip
    cx, cy = x + w // 2 - 26, y + 12
    cv.fill_rect(cx, cy, 52, 52, (30, 30, 34))
    cv.rect(cx, cy, 52, 52, GOLD, 2)
    cv.fill_rect(cx + 16, cy + 16, 20, 20, (58, 160, 90))
    for i in range(4):
        cv.fill_rect(cx + 8 + i * 11, cy - 6, 5, 6, GOLD)
        cv.fill_rect(cx + 8 + i * 11, cy + 52, 5, 6, GOLD)
        cv.fill_rect(cx - 6, cy + 8 + i * 11, 6, 5, GOLD)
        cv.fill_rect(cx + 52, cy + 8 + i * 11, 6, 5, GOLD)


def scene_fujian(cv, x, y, w, h):
    """Tunnel mouth, flames, road."""
    cv.fill_rect(x, y, w, h, (196, 188, 172))
    # hills
    cv.fill_poly([(x, y + h), (x, y + 34), (x + w // 3, y + 12),
                  (x + w // 2, y + h)], (120, 140, 96))
    cv.fill_poly([(x + w, y + h), (x + w, y + 40), (x + 2 * w // 3, y + 16),
                  (x + w // 2, y + h)], (104, 126, 88))
    # tunnel face: arch with a domed top inside the scene
    tx, tw = x + w // 2 - 78, 156
    cv.fill_rect(tx, y + 88, tw, h - 88, (84, 80, 76))
    cv.fill_semicircle_upper(x + w // 2, y + 88, 78, (84, 80, 76))
    # mouth: dark arch inside the face
    cv.fill_rect(x + w // 2 - 58, y + 98, 116, h - 98, (24, 22, 20))
    cv.fill_semicircle_upper(x + w // 2, y + 98, 58, (24, 22, 20))
    # flames inside the mouth
    fx, fy = x + w // 2, y + h - 66
    cv.fill_poly([(fx - 34, fy + 40), (fx - 22, fy + 6), (fx - 8, fy + 22),
                  (fx, fy - 12), (fx + 10, fy + 20), (fx + 24, fy + 4),
                  (fx + 34, fy + 40)], FLAME)
    cv.fill_poly([(fx - 18, fy + 40), (fx - 8, fy + 16), (fx + 2, fy + 30),
                  (fx + 10, fy + 10), (fx + 18, fy + 40)], (250, 220, 80))
    # road
    cv.fill_rect(x, y + h - 26, w, 26, (56, 54, 50))
    for i in range(5):
        cv.fill_rect(x + 12 + i * (w // 5), y + h - 14, 22, 4, (240, 220, 60))
    # bus silhouette, stopped before the tunnel
    bx, by = x + 18, y + h - 62
    cv.fill_rect(bx, by, 52, 26, (200, 60, 40))
    for i in range(4):
        cv.fill_rect(bx + 5 + i * 12, by + 5, 8, 9, SKY)
    cv.fill_circle(bx + 12, by + 28, 5, DARK)
    cv.fill_circle(bx + 40, by + 28, 5, DARK)


def scene_chess(cv, x, y, w, h):
    """Chessboard with king and queen."""
    cv.fill_rect(x, y, w, h, (232, 222, 200))
    n = 8
    sq = min(w, h) // n
    ox = x + (w - sq * n) // 2
    oy = y + (h - sq * n) // 2
    for r in range(n):
        for c in range(n):
            col = (240, 228, 200) if (r + c) % 2 == 0 else (74, 58, 44)
            cv.fill_rect(ox + c * sq, oy + r * sq, sq, sq, col)
    cv.rect(ox, oy, sq * n, sq * n, INK, 2)
    # white king
    kx, ky = ox + 2 * sq + sq // 2, oy + 2 * sq + sq // 2
    cv.fill_circle(kx, ky - 4, 7, WHITE)
    cv.fill_rect(kx - 2, ky - 14, 4, 10, WHITE)
    cv.fill_rect(kx - 6, ky - 11, 12, 4, WHITE)
    cv.fill_poly([(kx - 10, ky + 12), (kx + 10, ky + 12), (kx + 6, ky - 2),
                  (kx - 6, ky - 2)], WHITE)
    # black queen
    qx, qy = ox + 5 * sq + sq // 2, oy + 5 * sq + sq // 2
    cv.fill_circle(qx, qy - 4, 7, DARK)
    for dx in (-8, 0, 8):
        cv.fill_circle(qx + dx, qy - 12, 3, DARK)
    cv.fill_poly([(qx - 10, qy + 12), (qx + 10, qy + 12), (qx + 6, qy - 2),
                  (qx - 6, qy - 2)], DARK)


def scene_gaza(cv, x, y, w, h):
    """Skyline at dusk, white flag, olive branch."""
    cv.fill_rect(x, y, w, h, (250, 214, 160))
    cv.fill_circle(x + w - 46, y + 26, 18, SUN)
    # skyline
    heights = [52, 78, 60, 92, 66, 84, 48, 70]
    bw = w // len(heights)
    for i, bh in enumerate(heights):
        bx = x + i * bw
        cv.fill_rect(bx + 2, y + h - 34 - bh, bw - 4, bh, (96, 78, 66))
        cv.fill_rect(bx + 6, y + h - 34 - bh + 8, 5, 6, (250, 220, 120))
        cv.fill_rect(bx + 6, y + h - 34 - bh + 22, 5, 6, (250, 220, 120))
    cv.fill_rect(x, y + h - 34, w, 34, (74, 60, 50))
    # flag pole + white flag
    px = x + 34
    cv.vline(px, y + 26, h - 60, (60, 48, 40), 3)
    cv.fill_poly([(px + 3, y + 26), (px + 74, y + 34), (px + 3, y + 48)],
                 WHITE)
    cv.rect(px + 3, y + 26, 71, 22, (200, 200, 200), 1)
    # olive branch
    bx, by = x + w - 96, y + h - 58
    cv.line(bx, by, bx + 60, by - 26, GREEN, 3)
    for i in range(4):
        lx, ly = bx + 8 + i * 14, by - 4 - i * 6
        cv.fill_circle(lx, ly - 6, 5, GREEN)
        cv.fill_circle(lx + 6, ly + 2, 5, (90, 160, 70))


# -------------------------------------------------------------------- card
def source_lines(source, max_w):
    """Source credit, split cleanly so '6 December 2026' stays whole."""
    if text_width(source, 2) <= max_w:
        return [source]
    head, sep, _ = source.partition(", 6 December 2026")
    if sep:
        return [head + ",", "6 December 2026"]
    return wrap_text(source, 2, max_w)


def draw_card(cv, x, y, w, h, kicker, headline, body, source, scene):
    cv.fill_rect(x, y, w, h, CARD)
    cv.rect(x, y, w, h, INK, 2)
    pad = 12
    yy = y + pad
    cv.draw_text(x + pad, yy, kicker, 2, RED)
    yy += 18
    yy = cv.draw_wrapped(x + pad, yy, headline, 3, INK, w - 2 * pad, 24)
    yy += 6
    sh = 150 if h > 300 else 36
    scene(cv, x + pad, yy, w - 2 * pad, sh)
    yy += sh + 8
    yy = cv.draw_wrapped(x + pad, yy, body, 2, INK, w - 2 * pad, 17)
    # source line, wrapped and anchored to the card bottom
    src_lines = source_lines(source, w - 2 * pad)
    sy = y + h - pad - 14 - 17 * (len(src_lines) - 1)
    for ln in src_lines:
        cv.draw_text(x + pad, sy, ln, 2, GRAY)
        sy += 17
    return yy


# -------------------------------------------------------------------- page
def build_page():
    cv = Canvas(W, H, PAPER)

    # masthead
    cv.hline(24, 16, W - 48, RED, 3)
    cv.draw_text_centered(W // 2, 22, "THE SUNDAY GLOBE", 8, INK)
    cv.hline(24, 86, W - 48, INK, 2)
    cv.draw_text_centered(W // 2, 92, "SUNDAY 6 DECEMBER 2026", 3, RED)
    cv.hline(24, 118, W - 48, INK, 3)
    cv.hline(24, 122, W - 48, INK, 1)

    # ---- lead story (left, wide)
    lx, ly, lw, lh = 24, 132, 600, 428
    cv.fill_rect(lx, ly, lw, lh, CARD)
    cv.rect(lx, ly, lw, lh, INK, 2)
    pad = 14
    yy = ly + pad
    cv.draw_text(lx + pad, yy, "LEAD STORY - MIDDLE EAST", 2, RED)
    yy += 18
    yy = cv.draw_wrapped(lx + pad, yy, "F-16 DOWN IN STRAIT",
                         4, INK, lw - 2 * pad, 32)
    yy = cv.draw_wrapped(lx + pad, yy, "DRONE BOAT SAVES PILOT",
                         4, INK, lw - 2 * pad, 32)
    yy += 8
    scene_f16(cv, lx + pad, yy, lw - 2 * pad, 128)
    yy += 128 + 10
    yy = cv.draw_wrapped(
        lx + pad, yy,
        "A US F-16 went down near the Strait of Hormuz on Friday. "
        "Its pilot was rescued by an unmanned drone boat, and "
        "President Trump said he was in great shape.",
        3, INK, lw - 2 * pad, 27)
    src_lines = source_lines(
        "Source: Wall Street Journal, 6 December 2026", lw - 2 * pad)
    sy = ly + lh - pad - 14 - 17 * (len(src_lines) - 1)
    for ln in src_lines:
        cv.draw_text(lx + pad, sy, ln, 2, GRAY)
        sy += 17

    # ---- right column: two cards
    rx, rw = 640, 360
    draw_card(cv, rx, 132, rw, 208, "WASHINGTON",
              "TRUMP NAMES WALTZ",
              "Trump named UN envoy Mike Waltz press secretary from "
              "1 January 2027.",
              "Source: Associated Press, 6 December 2026", scene_waltz)
    draw_card(cv, rx, 356, rw, 204, "MARKETS - TECH",
              "NVIDIA DELAYS 10-Q",
              "Nvidia delayed its 10-Q, citing material weaknesses "
              "in its financial controls.",
              "Source: MarketWatch, 6 December 2026", scene_nvidia)

    # ---- bottom row: three cards
    by, bh = 576, 404
    bw = 314
    draw_card(cv, 24, by, bw, bh, "CHINA",
              "TUNNEL FIRE IN CHINA KILLS 26",
              "A truck tyre caught fire in the Jikeng tunnel in "
              "Fujian, trapping a bus behind it. CCTV said 26 "
              "people died, most of them bus passengers.",
              "Source: Reuters, 6 December 2026", scene_fujian)
    draw_card(cv, 354, by, bw, bh, "SPORT - CHESS",
              "GUKESH DRAWS GAME 8 AT WORLD CHESS",
              "World champion D Gukesh drew Game 8 against "
              "Uzbekistan's Javokhir Sindarov at the World Chess "
              "Championship.",
              "Source: The Daily Jagran, 6 December 2026", scene_chess)
    draw_card(cv, 686, by, bw, bh, "MIDDLE EAST",
              "GAZA FORCE COULD ARRIVE IN A MONTH",
              "An international force could enter Gaza within a "
              "month, the head of the Board of Peace told the "
              "Associated Press.",
              "Source: Associated Press, 6 December 2026", scene_gaza)

    # footer
    cv.hline(24, 992, W - 48, INK, 2)
    cv.draw_text_centered(
        W // 2, 998,
        "All stories as reported on 6 December 2026 - sources named with each story",
        2, GRAY)
    return cv


# --------------------------------------------------------------------- png
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    cv = build_page()
    os.makedirs("/output", exist_ok=True)
    n = write_png(cv, "/output/entry.png")
    print("wrote /output/entry.png %d bytes %dx%d" % (n, W, H))


if __name__ == "__main__":
    main()
