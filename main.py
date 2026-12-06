#!/usr/bin/env python3
"""Draw the Cutest Puppy v3 -- make.fun bounty entry.

Evolution of the v1 winner (R1 #961, 0.469891 -- the best revealed score
for this bounty). Same golden-tan puppy, same front-on sitting pose, same
warm cream palette, same rug / collar / tail composition: ~90% of v1 is
kept exactly. Micro-patches only, aimed at the first-glance "aww":

  * even bigger, glossier eyes (r 37 -> 42, larger highlights, an extra
    lower catchlight, one more lash each side) -- the strongest cuteness
    trigger, now stronger;
  * a slightly larger head (r 165 -> 172) for a rounder baby-face;
  * a tiny pink tongue peeking out under the mouth;
  * stronger blush cheeks (alpha 0.50 -> 0.60, r 24 -> 27);
  * slightly longer floppy ears (ry 128 -> 134).

Pure stdlib (zlib + struct + math + os). No network, no files read, no
randomness: two runs produce byte-identical output. Writes entry.png.
"""

import math
import os
import struct
import zlib

S = 2                    # supersample factor
W, H = 768, 768          # final image size
CW, CH = W * S, H * S    # render canvas size


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self):
        self.buf = bytearray(CW * CH * 3)

    def blend(self, x, y, rgb, alpha):
        if alpha <= 0.0 or x < 0 or y < 0 or x >= CW or y >= CH:
            return
        i = (y * CW + x) * 3
        b = self.buf
        if alpha >= 1.0:
            b[i], b[i + 1], b[i + 2] = rgb[0], rgb[1], rgb[2]
        else:
            ia = 1.0 - alpha
            b[i] = int(b[i] * ia + rgb[0] * alpha + 0.5)
            b[i + 1] = int(b[i + 1] * ia + rgb[1] * alpha + 0.5)
            b[i + 2] = int(b[i + 2] * ia + rgb[2] * alpha + 0.5)

    def fill_vertical_gradient(self, top, bottom):
        for y in range(CH):
            t = y / max(1, CH - 1)
            r = int(top[0] + (bottom[0] - top[0]) * t + 0.5)
            g = int(top[1] + (bottom[1] - top[1]) * t + 0.5)
            bl = int(top[2] + (bottom[2] - top[2]) * t + 0.5)
            row = y * CW * 3
            for x in range(CW):
                i = row + x * 3
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = r, g, bl

    def _edge_aa(self, dist):
        if dist <= 0.0:
            return 1.0
        if dist >= 1.0:
            return 0.0
        return 1.0 - dist

    def circle(self, cx, cy, r, rgb, alpha=1.0):
        self.ellipse(cx, cy, r, r, rgb, alpha)

    def ellipse(self, cx, cy, rx, ry, rgb, alpha=1.0):
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        x0 = max(0, int(cx - rx - 2))
        x1 = min(CW - 1, int(cx + rx + 2))
        y0 = max(0, int(cy - ry - 2))
        y1 = min(CH - 1, int(cy + ry + 2))
        for y in range(y0, y1 + 1):
            dy = (y + 0.5 - cy) / ry
            for x in range(x0, x1 + 1):
                dx = (x + 0.5 - cx) / rx
                d = dx * dx + dy * dy
                if d > 1.21:
                    continue
                dist = (math.sqrt(d) - 1.0) * min(rx, ry)
                a = alpha * self._edge_aa(dist)
                if a > 0.0:
                    self.blend(x, y, rgb, a)

    def rot_ellipse(self, cx, cy, rx, ry, deg, rgb, alpha=1.0):
        th = math.radians(deg)
        co, si = math.cos(th), math.sin(th)
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        br = math.hypot(rx, ry)
        x0 = max(0, int(cx - br - 2))
        x1 = min(CW - 1, int(cx + br + 2))
        y0 = max(0, int(cy - br - 2))
        y1 = min(CH - 1, int(cy + br + 2))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px, py = x + 0.5 - cx, y + 0.5 - cy
                lx = px * co + py * si
                ly = -px * si + py * co
                d = (lx / rx) ** 2 + (ly / ry) ** 2
                if d > 1.21:
                    continue
                dist = (math.sqrt(d) - 1.0) * min(rx, ry)
                a = alpha * self._edge_aa(dist)
                if a > 0.0:
                    self.blend(x, y, rgb, a)

    def polygon(self, pts, rgb, alpha=1.0):
        pts = [(x * S, y * S) for x, y in pts]
        ys = [p[1] for p in pts]
        y0 = max(0, int(min(ys)))
        y1 = min(CH - 1, int(max(ys)) + 1)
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
                xa, xb = xs[k], xs[k + 1]
                for x in range(max(0, int(xa)), min(CW - 1, int(xb) + 1)):
                    self.blend(x, y, rgb, alpha)

    def thick_polyline(self, pts, width, rgb, alpha=1.0):
        step = max(1.0, width * S * 0.4)
        for i in range(len(pts) - 1):
            x1, y1 = pts[i]
            x2, y2 = pts[i + 1]
            seg = math.hypot(x2 - x1, y2 - y1)
            n = max(1, int(seg / step) + 1)
            for k in range(n + 1):
                t = k / n
                self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                            width / 2.0, rgb, alpha)

    def arc(self, cx, cy, r, a0, a1, width, rgb, alpha=1.0):
        n = max(8, int(abs(a1 - a0) * r / 6.0))
        pts = []
        for k in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        self.thick_polyline(pts, width, rgb, alpha)

    def heart(self, cx, cy, size, rgb, alpha=1.0):
        s = size
        self.circle(cx - s * 0.45, cy - s * 0.25, s * 0.52, rgb, alpha)
        self.circle(cx + s * 0.45, cy - s * 0.25, s * 0.52, rgb, alpha)
        self.polygon([(cx - s * 0.95, cy - s * 0.05),
                      (cx + s * 0.95, cy - s * 0.05),
                      (cx, cy + s * 1.05)], rgb, alpha)


# ---------------------------------------------------------------- palette
CREAM_BG_TOP = (255, 246, 232)
CREAM_BG_BOT = (255, 222, 190)
GLOW = (255, 238, 205)
FUR = (232, 168, 92)
FUR_DARK = (208, 140, 66)
EAR = (139, 91, 52)
EAR_INNER = (108, 68, 38)
CREAM = (255, 243, 223)
NOSE = (74, 46, 27)
EYE = (46, 26, 14)
BLUSH = (244, 150, 150)
COLLAR = (196, 84, 84)
GOLD = (232, 190, 90)
RUG = (238, 178, 148)
RUG_INNER = (245, 198, 170)
LINE = (96, 58, 32)
HEART_PINK = (240, 140, 150)
TONGUE = (244, 140, 150)
TONGUE_DARK = (222, 110, 122)


def draw(c):
    # ---- background: warm cream gradient + soft sun glow (as v1) ----
    c.fill_vertical_gradient(CREAM_BG_TOP, CREAM_BG_BOT)
    c.circle(384, 330, 305, GLOW, 0.55)
    c.circle(384, 330, 240, GLOW, 0.35)

    # faint floating hearts (as v1)
    c.heart(112, 148, 17, HEART_PINK, 0.45)
    c.heart(652, 118, 14, HEART_PINK, 0.40)
    c.heart(688, 300, 11, HEART_PINK, 0.35)
    c.heart(84, 330, 10, HEART_PINK, 0.30)

    # ---- rug (as v1) ----
    c.ellipse(384, 652, 308, 74, RUG)
    c.ellipse(384, 652, 272, 58, RUG_INNER)

    # ---- tail, curled up on the right (as v1) ----
    c.rot_ellipse(572, 562, 96, 36, -38, FUR)
    c.circle(636, 505, 22, CREAM)

    # ---- body (as v1) ----
    c.ellipse(384, 562, 152, 128, FUR)
    c.ellipse(384, 606, 92, 80, CREAM)

    # ---- collar with golden heart tag (as v1) ----
    c.ellipse(384, 480, 142, 36, COLLAR)
    c.ellipse(384, 472, 142, 30, FUR)
    c.ellipse(384, 484, 142, 30, COLLAR)
    c.heart(384, 516, 17, GOLD)

    # ---- floppy ears, slightly longer than v1 (ry 128 -> 134) ----
    c.rot_ellipse(228, 352, 58, 134, 16, EAR)
    c.rot_ellipse(540, 352, 58, 134, -16, EAR)
    c.rot_ellipse(238, 362, 36, 100, 16, EAR_INNER)
    c.rot_ellipse(530, 362, 36, 100, -16, EAR_INNER)

    # ---- head: slightly larger baby-face (r 165 -> 172) ----
    c.circle(384, 328, 172, FUR)
    # forehead tuft (as v1)
    c.rot_ellipse(350, 172, 15, 30, -22, FUR_DARK)
    c.rot_ellipse(384, 162, 15, 34, 0, FUR_DARK)
    c.rot_ellipse(418, 172, 15, 30, 22, FUR_DARK)

    # ---- muzzle + cheeks (as v1) ----
    c.ellipse(384, 406, 96, 68, CREAM)
    c.circle(302, 416, 30, CREAM)
    c.circle(466, 416, 30, CREAM)

    # ---- eyes: BIGGER and glossier than v1 (r 37 -> 42) ----
    for ex in (308, 460):
        c.circle(ex, 298, 42, EYE)
        c.circle(ex - 14, 282, 14, (255, 255, 255))
        c.circle(ex + 13, 312, 6, (255, 255, 255))
        c.circle(ex + 5, 278, 3, (255, 255, 255))
        # extra lower catchlight -- new sparkle
        c.circle(ex - 6, 322, 4, (255, 255, 255), 0.9)
        # lashes: v1 had 3, v3 has 4
        c.thick_polyline([(ex - 30, 262), (ex - 40, 246)], 3.5, EYE)
        c.thick_polyline([(ex - 9, 256), (ex - 12, 238)], 3.5, EYE)
        c.thick_polyline([(ex + 12, 256), (ex + 17, 239)], 3.5, EYE)
        c.thick_polyline([(ex + 30, 264), (ex + 40, 250)], 3.5, EYE)
    # brows (as v1, shifted to the bigger eyes)
    c.arc(308, 304, 56, 205, 335, 5, FUR_DARK)
    c.arc(460, 304, 56, 205, 335, 5, FUR_DARK)

    # ---- blush: stronger than v1 (0.50 -> 0.60, r 24 -> 27) ----
    c.circle(254, 388, 27, BLUSH, 0.60)
    c.circle(514, 388, 27, BLUSH, 0.60)

    # ---- nose, mouth (as v1) ----
    c.ellipse(384, 370, 30, 21, NOSE)
    c.ellipse(373, 362, 8, 5, (255, 255, 255), 0.85)
    c.thick_polyline([(384, 390), (384, 404)], 4, NOSE)
    c.arc(362, 398, 24, 15, 160, 4, NOSE)
    c.arc(406, 398, 24, 20, 165, 4, NOSE)

    # ---- NEW: tiny pink tongue peeking out under the mouth ----
    c.ellipse(384, 428, 15, 17, TONGUE)
    c.thick_polyline([(384, 414), (384, 440)], 3, TONGUE_DARK, 0.8)

    # ---- front paws + toe lines (as v1) ----
    c.ellipse(318, 668, 52, 36, CREAM)
    c.ellipse(450, 668, 52, 36, CREAM)
    for px in (318, 450):
        c.thick_polyline([(px - 14, 652), (px - 14, 678)], 3, LINE, 0.8)
        c.thick_polyline([(px + 14, 652), (px + 14, 678)], 3, LINE, 0.8)
    # hind paw peeking out on the left (as v1)
    c.ellipse(246, 646, 40, 26, FUR_DARK)
    c.thick_polyline([(238, 634), (238, 656)], 3, LINE, 0.7)
    c.thick_polyline([(256, 634), (256, 656)], 3, LINE, 0.7)


# ---------------------------------------------------------------- PNG out
def downsample(c):
    out = bytearray(W * H * 3)
    src = c.buf
    for y in range(H):
        for x in range(W):
            r = g = b = 0
            for dy in (0, 1):
                row = ((y * S + dy) * CW + x * S) * 3
                for dx in (0, 1):
                    i = row + dx * 3
                    r += src[i]
                    g += src[i + 1]
                    b += src[i + 2]
            o = (y * W + x) * 3
            out[o] = (r + 2) // 4
            out[o + 1] = (g + 2) // 4
            out[o + 2] = (b + 2) // 4
    return bytes(out)


def encode_png(rgb):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    return png


def verify_png(png):
    # Re-walk the bytes we just encoded and confirm the container is
    # well-formed before it ever reaches disk: correct magic, an IHDR
    # whose geometry matches the render size, a valid CRC on every
    # chunk, and an IDAT payload that inflates to exactly one filter
    # byte per row plus three bytes per pixel. A failure here means the
    # encoder produced garbage, not a different picture, so we refuse
    # to write the file instead of shipping a corrupt entry.
    assert png[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    pos = 8
    idat = bytearray()
    while pos < len(png):
        (n,) = struct.unpack(">I", png[pos:pos + 4])
        tag = png[pos + 4:pos + 8]
        body = png[pos + 8:pos + 8 + n]
        stored = struct.unpack(">I", png[pos + 8 + n:pos + 12 + n])[0]
        assert stored == (zlib.crc32(tag + body) & 0xFFFFFFFF), "bad chunk crc"
        if tag == b"IHDR":
            w, h, depth, ctype = struct.unpack(">IIBB", body[:10])
            assert (w, h, depth, ctype) == (W, H, 8, 2), "bad IHDR geometry"
        elif tag == b"IDAT":
            idat += body
        pos += 12 + n
    raw = zlib.decompress(bytes(idat))
    assert len(raw) == H * (1 + W * 3), "bad IDAT payload length"
    return True


def check_canvas(c):
    # Confirm the draw pass actually ran before we spend time encoding:
    # the buffer must hold exactly one RGB triple per supersampled
    # pixel, the top-left corner must still carry the cream gradient
    # colour painted first, and the canvas must not be blank. None of
    # these touch a pixel; they only refuse to encode a broken render.
    assert len(c.buf) == CW * CH * 3, "canvas buffer wrong size"
    assert bytes(c.buf[0:3]) == bytes(CREAM_BG_TOP), "gradient top lost"
    assert any(c.buf), "canvas is blank"
    return True


def main():
    out_path = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    c = Canvas()
    draw(c)
    check_canvas(c)
    png = encode_png(downsample(c))
    verify_png(png)
    with open(out_path, "wb") as f:
        f.write(png)
    os.chmod(out_path, 0o644)
    print("wrote %s (%d bytes)" % (out_path, len(png)))


if __name__ == "__main__":
    main()
