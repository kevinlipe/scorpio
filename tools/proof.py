"""Draw a specimen sheet straight from the source.

Usage: python3 tools/proof.py SRC OUT.png [SCALE]
"""
import sys
import scorpio
from PIL import Image

INK, PAPER = (0x11, 0x00, 0x11), (0xff, 0xee, 0xcc)

LINES = [
    'Scorpio 12',
    '',
    'The quick brown fox jumps over the lazy dog.',
    'SPHINX OF BLACK QUARTZ, JUDGE MY VOW!',
    'File  Edit  View  Customize  Help    0123456789',
    '',
    ' !"#$%&\'()*+,-./0123456789:;<=>?@',
    'ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`',
    'abcdefghijklmnopqrstuvwxyz{|}~',
    ''.join(chr(c) for c in range(0xa0, 0xc0)),
    ''.join(chr(c) for c in range(0xc0, 0xe0)),
    ''.join(chr(c) for c in range(0xe0, 0x100)),
    ''.join(bytes([b]).decode('cp1252') for b in range(0x80, 0xa0)
            if b not in (0x81, 0x8d, 0x8f, 0x90, 0x9d)),
]


def main(src, out, scale=2):
    f = scorpio.load(src)
    box = scorpio.notdef(f)
    def glyph(ch):
        return f.glyphs.get(ord(ch), box)
    pad = 8
    W = max(sum(glyph(c).adv for c in l) for l in LINES) + 2 * pad
    H = len(LINES) * f.height + 2 * pad
    im = Image.new('RGB', (W, H), PAPER)
    px = im.load()
    for n, line in enumerate(LINES):
        x, y0 = pad, pad + n * f.height
        for ch in line:
            g = glyph(ch)
            for y in range(f.height):
                for i in range(g.width):
                    if g.ink(i, y):
                        px[x + i, y0 + y] = INK
            x += g.adv
    im = im.resize((W * scale, H * scale), Image.NEAREST)
    im.save(out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], *(int(a) for a in sys.argv[3:4]))
