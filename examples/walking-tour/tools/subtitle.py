#!/usr/bin/env python3
"""The mod's subtitle, "Walking Tour Mod by cpc", painted under the CRAZY TAXI logo of the title screen: SPRCOMM.BIN with the logo's
bottom flame tiles redrawn.

The logo is sprCOMM textures 100-112 (texture table at 0C1433D8 in 1ST_READ.BIN: 16-byte entries h<<16|w, format, address, 0; the file
loads at 0CB40000), drawn by execAdvSprite: 100-103 (128x128) centred at x 112+128k, y 208; 104/105 (64x64) at x 592, y 176/240; 106-112
(64x64) at x 80+64k, y 304. They are VQ ARGB4444 (a 256-entry codebook of 2x2 blocks, then the block indices in twiddled order) and stored
upside down. The text lands in the transparent strip of 106-112 under the lower flames, right-aligned under the TM; only the tiles it
touches are encoded again (k-means over their 2x2 blocks, colour error weighted by alpha), each at its own size, so the file keeps its size
and every other texture its bytes.

    subtitle.py <SPRCOMM.BIN original> <1ST_READ.BIN original> <SPRCOMM.BIN out> [preview.png]"""
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

TEXT = "Walking Tour Mod by cpc"
FONTS = ("/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf",           # macOS
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf",         # Debian/Ubuntu
         "/usr/share/fonts/TTF/DejaVuSans-BoldOblique.ttf")                     # Arch
SIZE = 17            # pixels on the 640x480 screen
RIGHT = 488          # right edge of the text: under the TM
BASELINE = 328
SS = 4               # supersampling for the antialiased edge

BASE = 0x0CB40000
TABLE = 0x0C1433D8
EXE = 0x0C010000
PLACE = [(100, 112, 208), (101, 240, 208), (102, 368, 208), (103, 496, 208), (104, 592, 176), (105, 592, 240)] + \
        [(106 + k, 80 + 64 * k, 304) for k in range(7)]


def twiddled(n):
    """(x, y) of an n x n grid in storage order (y in the low bit)."""
    out = []
    for i in range(n * n):
        x = y = 0
        for b in range(16):
            y |= ((i >> (2 * b)) & 1) << b
            x |= ((i >> (2 * b + 1)) & 1) << b
        out.append((x, y))
    return out


def to_rgba(v):
    v = np.asarray(v, dtype=np.uint32)
    return (np.stack([(v >> 8) & 15, (v >> 4) & 15, v & 15, (v >> 12) & 15], -1) * 17).astype(np.uint8)


def to_4444(p):
    p = (np.asarray(p, dtype=np.float64) / 17.0).round().clip(0, 15).astype(np.uint32)
    return ((p[..., 3] << 12) | (p[..., 0] << 8) | (p[..., 1] << 4) | p[..., 2]).astype(np.uint16)


def decode(data, off, n):
    book = np.frombuffer(data, "<u2", 1024, off).reshape(256, 4)
    idx = np.frombuffer(data, np.uint8, (n // 2) ** 2, off + 2048)
    img = np.zeros((n, n, 4), np.uint8)
    for k, (x, y) in enumerate(twiddled(n // 2)):
        e = to_rgba(book[idx[k]])
        img[2 * y, 2 * x], img[2 * y + 1, 2 * x], img[2 * y, 2 * x + 1], img[2 * y + 1, 2 * x + 1] = e
    return img


def encode(img, rounds=40):
    n = img.shape[0]
    order = twiddled(n // 2)
    v = np.array([np.concatenate([img[2 * y, 2 * x], img[2 * y + 1, 2 * x], img[2 * y, 2 * x + 1], img[2 * y + 1, 2 * x + 1]])
                  for x, y in order], dtype=np.float64)
    w = np.ones_like(v)
    for j in range(4):
        w[:, 4 * j:4 * j + 3] = v[:, 4 * j + 3:4 * j + 4] / 255.0 + 0.05
    uniq, inv = np.unique(v, axis=0, return_inverse=True)
    inv = inv.ravel()
    if len(uniq) <= 256:
        book = np.zeros((256, 16))
        book[:len(uniq)] = uniq
        lab = inv
    else:
        rng = np.random.default_rng(0)
        cnt = np.bincount(inv)
        book = [uniq[np.argmax(cnt)]]
        d = ((uniq - book[0]) ** 2).sum(1)
        for _ in range(255):
            p = d * cnt
            i = rng.choice(len(uniq), p=p / p.sum()) if p.sum() > 0 else int(rng.integers(len(uniq)))
            book.append(uniq[i])
            d = np.minimum(d, ((uniq - uniq[i]) ** 2).sum(1))
        book = np.array(book)
        for _ in range(rounds):
            lab = ((((v[:, None, :] - book[None]) ** 2) * w[:, None, :]).sum(2)).argmin(1)
            for c in range(256):
                m = lab == c
                if m.any():
                    book[c] = (v[m] * w[m]).sum(0) / w[m].sum(0)
        lab = ((((v[:, None, :] - book[None]) ** 2) * w[:, None, :]).sum(2)).argmin(1)
    return to_4444(book.reshape(256, 4, 4)).astype("<u2").tobytes() + lab.astype(np.uint8).tobytes()


def text_layer():
    font = next((f for f in FONTS if os.path.exists(f)), None)
    if font is None:
        raise SystemExit("subtitle.py: no bold italic font found (tried %s)" % ", ".join(FONTS))
    font = ImageFont.truetype(font, SIZE * SS)
    layer = Image.new("RGBA", (640 * SS, 480 * SS), (0, 0, 0, 0))
    dr = ImageDraw.Draw(layer)
    x1 = dr.textbbox((0, 0), TEXT, font=font, anchor="ls", stroke_width=2 * SS)[2]
    dr.text((RIGHT * SS - x1, BASELINE * SS), TEXT, font=font, anchor="ls", fill=(255, 255, 255, 255),
            stroke_width=2 * SS, stroke_fill=(0, 0, 0, 255))
    return np.array(layer.resize((640, 480), Image.LANCZOS))


def main():
    src, exe, dst = sys.argv[1:4]
    prev = sys.argv[4] if len(sys.argv) > 4 else None
    d = bytearray(open(src, "rb").read())
    x = open(exe, "rb").read()
    layer = text_layer()
    before = Image.new("RGBA", (640, 480), (0, 0, 0, 0))
    after = Image.new("RGBA", (640, 480), (0, 0, 0, 0))
    for i, cx, cy in PLACE:
        size, fmt, addr, _ = struct.unpack_from("<4I", x, TABLE - EXE + 16 * i)
        n = size & 0xFFFF
        if fmt != 0x302 or size >> 16 != n:
            raise SystemExit("subtitle.py: texture %d is not a square VQ ARGB4444 (%08X %08X)" % (i, size, fmt))
        off = addr - BASE
        up = decode(d, off, n)[::-1]
        X, Y = cx - n // 2, cy - n // 2
        before.alpha_composite(Image.fromarray(up), (X, Y))
        sub = np.ascontiguousarray(layer[Y:Y + n, X:X + n])
        if sub[..., 3].any():
            if ((sub[..., 3] > 0) & (up[..., 3] > 0)).any():
                raise SystemExit("subtitle.py: the text would cover the logo on texture %d" % i)
            tile = Image.fromarray(up)
            tile.alpha_composite(Image.fromarray(sub))
            enc = encode(np.array(tile)[::-1].copy())
            d[off:off + len(enc)] = enc
            up = decode(enc, 0, n)[::-1]
            print("subtitle: texture %d redrawn" % i)
        after.alpha_composite(Image.fromarray(up), (X, Y))
    if layer[..., 3].any() and Image.fromarray(layer).getbbox()[3] > 336:
        raise SystemExit("subtitle.py: the text runs below the logo's tiles")
    open(dst, "wb").write(d)
    if prev:
        bg = Image.new("RGBA", (640, 480), (40, 70, 140, 255))
        pv = Image.new("RGBA", (1280, 480))
        pv.paste(Image.alpha_composite(bg, before), (0, 0))
        pv.paste(Image.alpha_composite(bg, after), (640, 0))
        pv.save(prev)


if __name__ == "__main__":
    main()
