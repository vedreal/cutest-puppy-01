#!/usr/bin/env python3
"""
Draw the Cutest Puppy -- a make.fun bounty entry.

A pure standard-library program: it draws one cute puppy entirely with
procedural code (ellipses, polygons, bezier curves, gradients) into a
supersampled pixel buffer, downsamples it for smooth edges, and writes a
PNG to /output/entry.png. No third-party libraries, no network, no files
read from anywhere: everything the picture needs is computed here.
"""

import math
import os
import struct
import zlib

# ---------------------------------------------------------------------------
# Canvas setup
# ---------------------------------------------------------------------------

OUT = 800            # output image is OUT x OUT pixels
SS = 2               # supersampling factor (render at 2x, then average down)
W = OUT * SS
H = OUT * SS


def lerp_color(c1, c2, t):
    """Blend two RGB colours; t=0 gives c1, t=1 gives c2."""
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


class Canvas:
    """An RGB pixel buffer with fast filled-shape primitives.

    All drawing coordinates are given in output space (0..800) and scaled
    by SS internally. Horizontal spans are written with slice assignment,
    which keeps even a 1600x1600 buffer quick in pure Python.
    """

    def __init__(self):
        self.buf = bytearray(W * H * 3)

    # -- low level ---------------------------------------------------------
    def _span(self, y, x0, x1, color):
        """Fill one horizontal run of pixels on buffer row y."""
        if y < 0 or y >= H:
            return
        if x0 < 0:
            x0 = 0
        if x1 >= W:
            x1 = W - 1
        if x1 < x0:
            return
        n = x1 - x0 + 1
        r, g, b = color
        i = (y * W + x0) * 3
        self.buf[i:i + n * 3] = bytes((r, g, b)) * n

    # -- gradients ---------------------------------------------------------
    def vertical_gradient(self, top, bottom):
        for y in range(H):
            t = y / (H - 1)
            self._span(y, 0, W - 1, lerp_color(top, bottom, t))

    # -- shapes ------------------------------------------------------------
    def ellipse(self, cx, cy, rx, ry, color):
        """Filled ellipse, centre/radii in output-space units."""
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        y0 = max(0, int(cy - ry))
        y1 = min(H - 1, int(cy + ry))
        for y in range(y0, y1 + 1):
            dy = (y + 0.5 - cy) / ry
            if dy < -1.0 or dy > 1.0:
                continue
            dx = rx * math.sqrt(1.0 - dy * dy)
            self._span(y, int(cx - dx), int(cx + dx), color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def soft_ellipse(self, cx, cy, rx, ry, color, edge, steps=10):
        """Ellipse with a soft feathered edge.

        Draws nested ellipses from large to small, each colour lerped
        between the surrounding `edge` colour and the target `color`,
        so the shape fades into its background (shadows, blush, glow).
        """
        for i in range(steps, 0, -1):
            t = 1.0 - i / steps          # 0 at the rim, 1 at the core
            scale = 1.0 + (1.0 - t) * 0.28
            self.ellipse(cx, cy, rx * scale, ry * scale,
                         lerp_color(edge, color, t))

    def polygon(self, pts, color):
        """Filled polygon from a list of (x, y) output-space points."""
        pts = [(x * SS, y * SS) for (x, y) in pts]
        ys = [p[1] for p in pts]
        y0 = max(0, int(min(ys)))
        y1 = min(H - 1, int(max(ys)))
        n = len(pts)
        for y in range(y0, y1 + 1):
            yc = y + 0.5
            xs = []
            for i in range(n):
                x1, y1p = pts[i]
                x2, y2p = pts[(i + 1) % n]
                if (y1p <= yc < y2p) or (y2p <= yc < y1p):
                    t = (yc - y1p) / (y2p - y1p)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self._span(y, int(xs[k]), int(xs[k + 1]), color)

    def disc_line(self, x1, y1, x2, y2, width, color):
        """Thick line with round caps, drawn as overlapping discs."""
        step = max(1.0, width / 3.0)
        dist = math.hypot(x2 - x1, y2 - y1)
        count = max(1, int(dist / step) + 1)
        for i in range(count + 1):
            t = i / count
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                        width / 2.0, color)

    def bezier(self, x1, y1, cx, cy, x2, y2, width, color):
        """Thick quadratic bezier curve."""
        count = 48
        px, py = x1, y1
        for i in range(1, count + 1):
            t = i / count
            u = 1.0 - t
            x = u * u * x1 + 2 * u * t * cx + t * t * x2
            y = u * u * y1 + 2 * u * t * cy + t * t * y2
            self.disc_line(px, py, x, y, width, color)
            px, py = x, y

    def heart(self, cx, cy, s, color):
        """Heart shape from the classic parametric heart curve."""
        pts = []
        for i in range(64):
            t = 2.0 * math.pi * i / 64.0
            hx = 16 * math.sin(t) ** 3
            hy = (13 * math.cos(t) - 5 * math.cos(2 * t)
                  - 2 * math.cos(3 * t) - math.cos(4 * t))
            pts.append((cx + hx * s / 16.0, cy - hy * s / 16.0))
        self.polygon(pts, color)

    def paw_print(self, cx, cy, s, color):
        """Tiny paw print: one pad ellipse plus three toe beans."""
        self.ellipse(cx, cy + 0.28 * s, 0.42 * s, 0.32 * s, color)
        for dx, dy in ((-0.38, -0.22), (0.0, -0.38), (0.38, -0.22)):
            self.ellipse(cx + dx * s, cy + dy * s, 0.15 * s, 0.18 * s, color)

    # -- output ------------------------------------------------------------
    def downsample(self):
        """Average each SS x SS block into one output pixel."""
        out = bytearray(OUT * OUT * 3)
        buf = self.buf
        for oy in range(OUT):
            y0 = oy * SS
            row_out = oy * OUT * 3
            for ox in range(OUT):
                x0 = ox * SS
                r = g = b = 0
                for dy in range(SS):
                    base = ((y0 + dy) * W + x0) * 3
                    for dx in range(SS):
                        j = base + dx * 3
                        r += buf[j]
                        g += buf[j + 1]
                        b += buf[j + 2]
                n = SS * SS
                k = row_out + ox * 3
                out[k] = r // n
                out[k + 1] = g // n
                out[k + 2] = b // n
        return bytes(out)


# ---------------------------------------------------------------------------
# PNG encoding (standard library only)
# ---------------------------------------------------------------------------

def png_chunk(kind, data):
    crc = zlib.crc32(kind)
    crc = zlib.crc32(data, crc)
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", crc & 0xFFFFFFFF)


def write_png(path, pixels, size):
    ihdr = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = size * 3
    for y in range(size):
        raw.append(0)  # filter: none
        raw += pixels[y * stride:(y + 1) * stride]
    png = (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", ihdr)
        + png_chunk(b"IDAT", zlib.compress(bytes(raw), 6))
        + png_chunk(b"IEND", b"")
    )
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------------------
# The puppy
# ---------------------------------------------------------------------------

# Palette: warm golden fur, cream muzzle and belly, chocolate ears,
# rosy blush, cherry-red bows, on a soft peach morning background.
BG_TOP = (255, 231, 200)
BG_BOTTOM = (255, 199, 155)
GLOW = (255, 247, 230)
FUR = (233, 169, 79)
FUR_DARK = (209, 138, 46)
CREAM = (255, 241, 214)
EAR = (138, 90, 36)
EAR_INNER = (176, 122, 58)
DARK = (43, 26, 18)
NOSE = (74, 44, 26)
MOUTH = (91, 58, 41)
BLUSH = (242, 165, 148)
TONGUE = (247, 143, 168)
BOW = (228, 87, 75)
BOW_DARK = (199, 67, 56)
HEART = (247, 168, 160)
PAW = (237, 185, 138)
SHADOW = (201, 139, 82)
WHITE = (255, 255, 255)


def draw_puppy(cv):
    # -- backdrop: warm gradient, soft glow, floating hearts and paws ----
    cv.vertical_gradient(BG_TOP, BG_BOTTOM)
    cv.soft_ellipse(400, 340, 560, 520, GLOW, (255, 215, 178), steps=12)
    cv.heart(118, 175, 20, HEART)
    cv.heart(692, 148, 16, HEART)
    cv.heart(702, 555, 14, HEART)
    cv.heart(102, 525, 13, HEART)
    cv.paw_print(140, 645, 26, PAW)
    cv.paw_print(668, 655, 22, PAW)
    cv.circle(95, 330, 6, (255, 244, 220))
    cv.circle(715, 330, 5, (255, 244, 220))
    cv.circle(660, 80, 6, (255, 244, 220))
    cv.circle(150, 90, 5, (255, 244, 220))

    # -- soft ground shadow ------------------------------------------------
    cv.soft_ellipse(400, 724, 235, 28, SHADOW, BG_BOTTOM, steps=12)

    # -- wagging tail (behind the body) ------------------------------------
    cv.bezier(585, 625, 650, 600, 664, 528, 34, FUR)
    cv.ellipse(666, 520, 26, 29, CREAM)

    # -- body and belly -----------------------------------------------------
    cv.ellipse(400, 600, 205, 120, FUR)
    cv.ellipse(400, 648, 135, 80, CREAM)

    # -- hind paws peeking out at the sides ---------------------------------
    cv.ellipse(212, 688, 36, 26, CREAM)
    cv.ellipse(588, 688, 36, 26, CREAM)

    # -- head ----------------------------------------------------------------
    cv.ellipse(400, 330, 200, 180, FUR)

    # -- forehead blaze and little tuft --------------------------------------
    cv.polygon([(400, 155), (372, 195), (366, 235), (382, 272),
                (400, 286), (418, 272), (434, 235), (428, 195)], CREAM)
    cv.polygon([(392, 158), (400, 132), (408, 158)], FUR_DARK)

    # -- floppy ears, flopping over the sides of the head --------------------
    cv.polygon([(258, 190), (220, 196), (188, 230), (170, 290),
                (168, 360), (180, 430), (205, 478), (238, 486),
                (260, 440), (268, 360), (270, 280), (266, 225)], EAR)
    cv.polygon([(542, 190), (580, 196), (612, 230), (630, 290),
                (632, 360), (620, 430), (595, 478), (562, 486),
                (540, 440), (532, 360), (530, 280), (534, 225)], EAR)
    cv.polygon([(238, 240), (210, 265), (198, 320), (205, 400),
                (228, 438), (246, 400), (250, 320), (246, 265)], EAR_INNER)
    cv.polygon([(562, 240), (590, 265), (602, 320), (595, 400),
                (572, 438), (554, 400), (550, 320), (554, 265)], EAR_INNER)

    # -- muzzle ----------------------------------------------------------------
    cv.ellipse(400, 420, 128, 72, CREAM)

    # -- tongue peeking out ------------------------------------------------------
    cv.ellipse(400, 452, 22, 19, TONGUE)
    cv.disc_line(400, 440, 400, 466, 4, (224, 110, 138))

    # -- nose ----------------------------------------------------------------------
    cv.ellipse(400, 382, 36, 26, NOSE)
    cv.ellipse(388, 373, 10, 7, WHITE)

    # -- smile -----------------------------------------------------------------------
    cv.disc_line(400, 406, 400, 420, 6, MOUTH)
    cv.bezier(400, 420, 372, 448, 344, 424, 6, MOUTH)
    cv.bezier(400, 420, 428, 448, 456, 424, 6, MOUTH)

    # -- big glossy eyes ---------------------------------------------------------------
    for ex in (318, 482):
        cv.ellipse(ex, 305, 33, 39, DARK)
        cv.circle(ex - 12, 291, 11, WHITE)
        cv.circle(ex + 12, 319, 5, WHITE)
    # eyelashes on the outer corners
    cv.disc_line(288, 272, 276, 258, 5, DARK)
    cv.disc_line(300, 264, 292, 248, 5, DARK)
    cv.disc_line(512, 272, 524, 258, 5, DARK)
    cv.disc_line(500, 264, 508, 248, 5, DARK)
    # soft raised brows
    cv.bezier(290, 248, 318, 232, 346, 244, 7, (255, 227, 176))
    cv.bezier(454, 244, 482, 232, 510, 248, 7, (255, 227, 176))

    # -- rosy blush, tucked inside the muzzle --------------------------------
    cv.soft_ellipse(298, 398, 26, 15, BLUSH, CREAM, steps=6)
    cv.soft_ellipse(502, 398, 26, 15, BLUSH, CREAM, steps=6)

    # -- front paws ---------------------------------------------------------------------------
    cv.ellipse(318, 695, 58, 40, CREAM)
    cv.ellipse(482, 695, 58, 40, CREAM)
    for px in (300, 336, 464, 500):
        cv.disc_line(px, 682, px, 712, 5, (201, 138, 75))

    # -- cherry-red bow tie at the neck ---------------------------------------------------------
    cv.polygon([(400, 522), (350, 498), (350, 546)], BOW)
    cv.polygon([(400, 522), (450, 498), (450, 546)], BOW_DARK)
    cv.circle(400, 522, 12, BOW_DARK)

    # -- little bow on the head -------------------------------------------------------------------
    cv.polygon([(540, 182), (502, 152), (502, 212)], BOW)
    cv.polygon([(540, 182), (578, 152), (578, 212)], BOW)
    cv.circle(540, 182, 11, BOW_DARK)
    cv.circle(540, 182, 4, (255, 201, 60))


def main():
    cv = Canvas()
    draw_puppy(cv)
    pixels = cv.downsample()
    os.makedirs("/output", exist_ok=True)
    size = write_png("/output/entry.png", pixels, OUT)
    print("wrote /output/entry.png (%d bytes, %dx%d)" % (size, OUT, OUT))


if __name__ == "__main__":
    main()
