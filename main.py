"""Caught Red-Pawed: The Guilty Dog Christmas Picture.

Original programmatic cartoon, drawn shape by shape with a tiny
standard-library rasteriser (2x supersampled, PNG written via zlib).
No network, no external files, deterministic: writes /output/entry.png
at exactly 1024x1024.
"""
import math
import os
import struct
import zlib

S = 2
W = 1024
N = W * S


class Canvas:
    def __init__(self, bg):
        self.buf = bytearray(bytes(bg) * (N * N))

    def _span(self, y, x0, x1, color):
        if y < 0 or y >= N:
            return
        x0 = max(0, int(x0)); x1 = min(N - 1, int(x1))
        if x1 < x0:
            return
        i = (y * N + x0) * 3
        self.buf[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def rect(self, x, y, w, h, color):
        for yy in range(int(y * S), int((y + h) * S)):
            self._span(yy, x * S, (x + w) * S - 1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
            t = (yy / S - cy) / ry
            if abs(t) >= 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self._span(yy, (cx - dx) * S, (cx + dx) * S, color)

    def ell_o(self, cx, cy, rx, ry, fill, outline, ow=7):
        self.ellipse(cx, cy, rx + ow / 2, ry + ow / 2, outline)
        self.ellipse(cx, cy, rx - ow / 2, ry - ow / 2, fill)

    def poly(self, pts, color):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
            y = yy / S
            xs = []
            for i in range(len(pts)):
                x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._span(yy, xs[i] * S, xs[i + 1] * S, color)

    def poly_o(self, pts, fill, outline, ow=7):
        self.poly(pts, fill)
        for i in range(len(pts)):
            self.line(pts[i], pts[(i + 1) % len(pts)], ow, outline)

    def line(self, p1, p2, width, color):
        (x1, y1), (x2, y2) = p1, p2
        dx, dy = x2 - x1, y2 - y1
        length = max(1.0, math.hypot(dx, dy))
        nx, ny = -dy / length * width / 2, dx / length * width / 2
        self.poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
                   (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], color)
        self.ellipse(x1, y1, width / 2, width / 2, color)
        self.ellipse(x2, y2, width / 2, width / 2, color)

    def curve(self, pts, width, color):
        for i in range(len(pts) - 1):
            self.line(pts[i], pts[i + 1], width, color)

    def rrect(self, x, y, w, h, r, color):
        self.rect(x + r, y, w - 2 * r, h, color)
        self.rect(x, y + r, w, h - 2 * r, color)
        for cx, cy in [(x + r, y + r), (x + w - r, y + r),
                       (x + r, y + h - r), (x + w - r, y + h - r)]:
            self.ellipse(cx, cy, r, r, color)

    def rrect_o(self, x, y, w, h, r, fill, outline, ow=7):
        self.rrect(x - ow / 2, y - ow / 2, w + ow, h + ow, r + ow / 2, outline)
        self.rrect(x + ow / 2, y + ow / 2, w - ow, h - ow, max(2, r - ow / 2), fill)

    def save_png(self, path):
        raw = bytearray()
        b = self.buf
        for y in range(W):
            raw.append(0)
            r0 = (2 * y) * N * 3
            r1 = (2 * y + 1) * N * 3
            row = bytearray(W * 3)
            for x in range(W):
                i0 = r0 + 6 * x; i1 = r1 + 6 * x; j = 3 * x
                row[j] = (b[i0] + b[i0 + 3] + b[i1] + b[i1 + 3]) >> 2
                row[j + 1] = (b[i0 + 1] + b[i0 + 4] + b[i1 + 1] + b[i1 + 4]) >> 2
                row[j + 2] = (b[i0 + 2] + b[i0 + 5] + b[i1 + 2] + b[i1 + 5]) >> 2
            raw += row

        def chunk(tag, data):
            c = struct.pack(">I", len(data)) + tag + data
            return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
               + chunk(b"IEND", b""))
        with open(path, "wb") as f:
            f.write(png)


INK = (42, 30, 34)
WALL = (122, 36, 48)
WALL_D = (102, 28, 40)
CREAM = (250, 238, 214)
GREEN = (38, 116, 72)
GREEN_D = (28, 88, 56)
RED = (214, 48, 58)
GOLD = (252, 200, 64)
DOG = (196, 138, 88)
DOG_D = (140, 88, 52)
BELLY = (255, 232, 204)
WHITE = (255, 252, 245)
GRAVY = (116, 70, 36)
CRAN = (178, 24, 44)
PINK = (244, 140, 150)


def draw():
    c = Canvas(WALL)
    for x in range(0, 1024, 128):
        c.rect(x, 0, 5, 1024, WALL_D)
    # garland across the top with lights
    pts = [(x, 54 + 44 * math.sin(x / 150.0)) for x in range(-10, 1040, 42)]
    c.curve(pts, 16, GREEN_D)
    for i, (x, y) in enumerate(pts):
        c.ellipse(x, y + 16, 11, 14, [RED, GOLD, (96, 200, 220), PINK][i % 4])

    # ---- Christmas tree, leaning after the incident ----
    c.poly_o([(150, 120), (268, 380), (52, 380)], GREEN, INK, 8)
    c.poly_o([(158, 300), (306, 590), (30, 590)], GREEN, INK, 8)
    c.poly_o([(166, 500), (340, 800), (6, 800)], GREEN_D, INK, 8)
    c.rrect_o(138, 786, 64, 70, 8, (120, 76, 44), INK, 7)
    for (x, y, col) in [(150, 260, RED), (196, 340, GOLD), (108, 420, GOLD),
                        (222, 470, RED), (140, 540, (96, 200, 220)),
                        (252, 620, GOLD), (96, 660, RED), (190, 712, PINK),
                        (286, 730, (96, 200, 220))]:
        c.ell_o(x, y, 17, 17, col, INK, 5)
    # star, knocked sideways
    star = []
    for i in range(10):
        a = math.radians(-90 + i * 36 + 24)
        r = 46 if i % 2 == 0 else 19
        star.append((150 + r * math.cos(a), 104 + r * math.sin(a)))
    c.poly_o(star, GOLD, INK, 6)
    # one ornament escaped onto the floor
    c.ell_o(392, 946, 26, 26, RED, INK, 6)
    c.ellipse(382, 936, 8, 8, WHITE)

    # ---- dog body behind the table ----
    c.ell_o(560, 700, 210, 230, DOG, INK, 9)
    c.ellipse(560, 760, 126, 158, BELLY)
    # tail wagging: motion arcs right side
    for r in (86, 126):
        pts = [(756 + r * math.cos(math.radians(a)),
                700 + r * math.sin(math.radians(a))) for a in range(-52, 42, 9)]
        c.curve(pts, 9, CREAM)
    c.curve([(742, 780), (836, 748), (876, 676)], 54, INK)
    c.curve([(742, 780), (836, 748), (876, 676)], 40, DOG)
    c.ellipse(880, 664, 28, 28, DOG_D)

    # ---- head ----
    # floppy ears, pinned back in guilt
    c.ell_o(376, 428, 72, 150, DOG_D, INK, 8)
    c.ell_o(744, 428, 72, 150, DOG_D, INK, 8)
    c.ell_o(560, 420, 204, 182, DOG, INK, 9)
    c.ellipse(560, 330, 120, 66, (214, 162, 108))   # forehead light patch
    # muzzle
    c.ell_o(560, 516, 122, 88, BELLY, INK, 7)
    # eyes: huge, glancing sideways at the ruined dinner
    for ex in (472, 648):
        c.ell_o(ex, 408, 54, 64, WHITE, INK, 8)
        c.ellipse(ex + 22, 420, 26, 32, (92, 58, 34))
        c.ellipse(ex + 24, 422, 14, 20, INK)
        c.ellipse(ex + 14, 400, 10, 10, WHITE)
    # brows up in the middle: classic guilty
    c.curve([(424, 330), (472, 308), (518, 328)], 11, INK)
    c.curve([(602, 328), (648, 308), (696, 330)], 11, INK)
    # nose with gravy on it
    c.ell_o(560, 486, 44, 32, INK, INK, 4)
    c.ellipse(544, 474, 14, 9, WHITE)
    c.ellipse(592, 502, 20, 14, GRAVY)
    c.curve([(600, 512), (606, 540), (600, 562)], 11, GRAVY)
    # guilty grin with teeth, gravy at the corner
    c.poly_o([(478, 548), (642, 548), (618, 602), (502, 602)], WHITE, INK, 7)
    for tx in (518, 560, 602):
        c.line((tx, 550), (tx, 598), 6, INK)
    c.ellipse(648, 566, 18, 13, GRAVY)
    c.ellipse(452, 540, 30, 18, (248, 170, 150))
    c.ellipse(668, 540, 30, 18, (248, 170, 150))
    # Santa hat, askew
    c.poly_o([(420, 300), (560, 118), (716, 272), (640, 322), (500, 340)],
             RED, INK, 8)
    c.curve([(416, 302), (560, 348), (712, 278)], 52, INK)
    c.curve([(416, 302), (560, 348), (712, 278)], 38, WHITE)
    c.ell_o(724, 268, 40, 40, WHITE, INK, 7)
    # string lights tangled round the neck like a scarf of evidence
    pts = [(392 + 26 * i, 648 + 34 * math.sin(i * 1.15)) for i in range(14)]
    c.curve(pts, 10, GREEN_D)
    for i, (x, y) in enumerate(pts):
        c.ellipse(x, y + 14, 12, 15, [RED, GOLD, (96, 200, 220)][i % 3])

    # ---- raised paw: 'I can explain' ----
    c.curve([(392, 700), (300, 640), (268, 548)], 74, INK)
    c.curve([(392, 700), (300, 640), (268, 548)], 58, DOG)
    c.ell_o(262, 520, 56, 62, BELLY, INK, 8)
    for (x, y) in [(232, 472), (262, 458), (292, 472)]:
        c.ell_o(x, y, 17, 24, BELLY, INK, 6)
    c.ellipse(262, 532, 26, 20, PINK)  # paw pad

    # ---- table with the ruined Christmas dinner ----
    c.rect(0, 806, 1024, 218, CREAM)
    c.rect(0, 806, 1024, 16, (226, 206, 176))
    for x in range(60, 1024, 120):
        c.poly([(x, 1024), (x + 44, 1024), (x + 22, 962)], (238, 224, 198))
    # gravy lake + cranberry splat
    c.ellipse(640, 902, 330, 78, GRAVY)
    c.ellipse(430, 940, 170, 48, GRAVY)
    c.ellipse(846, 946, 130, 42, CRAN)
    for (x, y, r) in [(300, 884, 18), (958, 884, 14), (540, 972, 15)]:
        c.ellipse(x, y, r, r * 0.6, GRAVY)
    # platter with turkey carcass
    c.ell_o(660, 862, 238, 66, WHITE, INK, 8)
    c.ell_o(660, 862, 196, 48, (226, 232, 238), INK, 5)
    c.ell_o(648, 820, 150, 76, (176, 104, 52), INK, 8)
    c.ellipse(612, 792, 84, 40, (204, 134, 70))
    # drumstick bones sticking up, meat gone
    for (x, tilt) in [(556, -34), (748, 30)]:
        c.line((x, 792), (x + tilt, 706), 26, INK)
        c.line((x, 792), (x + tilt, 706), 16, WHITE)
        c.ell_o(x + tilt - 14, 698, 20, 20, WHITE, INK, 6)
        c.ell_o(x + tilt + 16, 698, 20, 20, WHITE, INK, 6)
    # rib arcs on the carcass
    for i in range(4):
        x = 580 + i * 46
        c.curve([(x, 782), (x + 16, 822), (x, 858)], 9, (140, 78, 40))
    # peas everywhere
    for (x, y) in [(420, 862), (466, 896), (512, 852), (872, 856), (918, 902),
                   (356, 922), (788, 928), (640, 952), (262, 962), (970, 962)]:
        c.ell_o(x, y, 13, 13, (96, 186, 92), INK, 4)
    # overturned goblet, wine spill
    c.ellipse(238, 918, 92, 30, CRAN)
    c.poly_o([(196, 852), (282, 838), (300, 902), (214, 916)], (190, 220, 228), INK, 7)
    c.line((300, 878), (352, 892), 12, INK)
    c.ell_o(366, 896, 30, 12, (190, 220, 228), INK, 6)
    # fallen candle, still smoking
    c.rrect_o(856, 826, 118, 30, 14, RED, INK, 7)
    c.ellipse(984, 840, 16, 12, GOLD)
    pts = [(992 + 14 * math.sin(t / 20.0), 828 - t) for t in range(0, 84, 14)]
    c.curve(pts, 7, (220, 220, 220))
    # broken plate shards
    c.poly_o([(118, 966), (196, 946), (178, 996), (104, 1000)], WHITE, INK, 6)
    c.poly_o([(210, 986), (268, 966), (282, 1006), (222, 1012)], WHITE, INK, 6)

    # ---- other paw ON the table, red-pawed in cranberry ----
    c.curve([(724, 716), (800, 786), (836, 856)], 76, INK)
    c.curve([(724, 716), (800, 786), (836, 856)], 60, DOG)
    c.ell_o(848, 886, 64, 44, BELLY, INK, 8)
    c.ellipse(848, 896, 34, 22, CRAN)               # caught red-pawed
    for dx in (-38, -13, 13, 38):
        c.ellipse(848 + dx, 862, 11, 14, CRAN)
    # red paw prints leading away across the cloth
    for (x, y, s) in [(742, 952, 1.0), (650, 982, 0.9)]:
        c.ellipse(x, y, 18 * s, 13 * s, CRAN)
        for dx in (-19, -6, 7, 19):
            c.ellipse(x + dx * s, y - 20 * s, 7 * s, 9 * s, CRAN)
    # torn gift, ribbon in the dog's fur zone
    c.rrect_o(60, 836, 128, 96, 10, GREEN, INK, 8)
    c.rect(112, 836, 24, 96, GOLD)
    c.poly_o([(52, 836), (196, 836), (172, 796), (76, 796)], GREEN_D, INK, 7)
    c.curve([(124, 796), (170, 748), (226, 762)], 14, GOLD)
    return c


def main():
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    draw().save_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
