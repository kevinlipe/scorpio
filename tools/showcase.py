"""Draw the README's showcase image, every word of it in Scorpio.

Usage: python3 tools/showcase.py SRC12 SRC16 OUT.png

The layout is 880 pixels wide, about the width GitHub gives a README, and
is saved at twice that: a high-density screen shows it pixel for pixel, and
a standard one halves it exactly, so either way every pixel of the font is
a crisp square. Text is drawn at whole-number scales of the one strike;
labels are at the font's true size.
"""
import sys
import scorpio
from PIL import Image, ImageDraw

INK = (0x11, 0x11, 0x11)
GREY = (0x77, 0x77, 0x77)
RULE = (0xbb, 0xbb, 0xbb)
PAPER = (0xff, 0xff, 0xff)
HILITE = (0x11, 0x11, 0x11)

W = 880
MARGIN = 24
COL = 170                   # where the samples start, right of the labels
OUT_SCALE = 2


class Canvas:
    def __init__(self, f, h):
        self.f = f
        self.box = scorpio.notdef(f)
        self.im = Image.new('RGB', (W, h), PAPER)
        self.px = self.im.load()
        self.d = ImageDraw.Draw(self.im)

    def glyph(self, ch, f=None):
        f = f or self.f
        return f.glyphs.get(ord(ch)) or scorpio.notdef(f)

    def measure(self, s, scale=1, f=None):
        return sum(self.glyph(c, f).adv for c in s) * scale

    def text(self, x, y, s, scale=1, col=INK, f=None):
        """Draw s in font f (the canvas's own if None) with the top of its
        cell at y; return the pen's x."""
        f = f or self.f
        for ch in s:
            g = self.glyph(ch, f)
            for yy in range(f.height):
                for xx in range(g.width):
                    if g.ink(xx, yy):
                        self.d.rectangle([x + xx * scale, y + yy * scale,
                                          x + (xx + 1) * scale - 1,
                                          y + (yy + 1) * scale - 1], fill=col)
            x += g.adv * scale
        return x

    def rule(self, y):
        self.d.line([MARGIN, y, W - MARGIN, y], fill=RULE)

    def label(self, y, s, row_h):
        """A grey label in the left column, centred on a row row_h high."""
        self.text(MARGIN, y + (row_h - self.f.height) // 2, s, 1, GREY)


def menu_demo(f):
    """A little window with its File menu open, at 1x."""
    c = Canvas(f, 1)
    H = f.height
    w, h = 250, 6 * H + 30
    im = Image.new('RGB', (w, h), PAPER)
    c.im, c.px, c.d = im, im.load(), ImageDraw.Draw(im)
    d = c.d
    d.rectangle([0, 0, w - 1, h - 1], outline=INK)
    d.rectangle([1, 1, w - 2, H + 3], fill=INK)
    c.text((w - c.measure('Untitled')) // 2, 3, 'Untitled', 1, PAPER)
    y = H + 4
    d.line([0, y + H + 4, w - 1, y + H + 4], fill=INK)
    x = 8
    for i, m in enumerate(['File', 'Edit', 'View', 'Help']):
        mw = c.measure(m)
        if i == 0:
            d.rectangle([x - 4, y + 1, x + mw + 3, y + H + 3], fill=HILITE)
            c.text(x, y + 2, m, 1, PAPER)
        else:
            c.text(x, y + 2, m, 1)
        x += mw + 16
    items = [('New', 'Ctrl+N'), ('Open\u2026', 'Ctrl+O'), ('Save', 'Ctrl+S'),
             None, ('Quit', 'Ctrl+Q')]
    mx, my, mw = 4, y + H + 4, 140
    mh = sum(H + 2 if it else 9 for it in items) + 4
    d.rectangle([mx, my, mx + mw, my + mh], fill=PAPER, outline=INK)
    d.line([mx + mw + 1, my + 2, mx + mw + 1, my + mh + 1], fill=INK)
    d.line([mx + 2, my + mh + 1, mx + mw + 1, my + mh + 1], fill=INK)
    yy = my + 3
    for i, it in enumerate(items):
        if it is None:
            d.line([mx + 1, yy + 4, mx + mw - 1, yy + 4], fill=INK)
            yy += 9
            continue
        col = INK
        if i == 1:
            d.rectangle([mx + 2, yy, mx + mw - 2, yy + H + 1], fill=HILITE)
            col = PAPER
        c.text(mx + 10, yy + 1, it[0], 1, col)
        c.text(mx + mw - 10 - c.measure(it[1]), yy + 1, it[1], 1, col)
        yy += H + 2
    return im


def wrap(c, chars, width, scale):
    """Split a run of characters into lines no wider than width."""
    lines, cur = [], ''
    for ch in chars:
        if c.measure(cur + ch, scale) > width:
            lines.append(cur)
            cur = ''
        cur += ch
    return lines + [cur]


def main(src12, src16, out):
    f = scorpio.load(src12)
    big = scorpio.load(src16)
    H = f.height
    c = Canvas(f, 2400)
    y = MARGIN

    # The name, in the larger size, and what it is, on the right.
    c.text(MARGIN, y, 'Scorpio', 4, f=big)
    for i, s in enumerate(['A bitmap font for user interfaces,',
                           'in 12 and 16 pixels']):
        c.text(W - MARGIN - c.measure(s), y + 34 + i * H, s, 1, GREY)
    y += big.height * 4 + 6
    c.rule(y)
    y += 20

    # The two sizes, at whole-number scales.
    c.text(MARGIN, y, 'SIZE', 1, GREY)
    c.text(COL, y, 'TEXT', 1, GREY)
    y += H + 8
    room = W - MARGIN - COL
    samples = ['Sphinx of black quartz, judge my vow.',
               'Judge my vow, sphinx of quartz.', 'Judge my vow, sphinx.',
               'Quartz sphinx.']
    for font, scale in ((f, 1), (big, 1), (f, 2), (big, 2), (big, 3)):
        s = next(t for t in samples if c.measure(t, scale, font) <= room)
        row = font.height * scale
        name = '%d px' % font.pixelsize
        if scale > 1:
            name += '  %d\u00d7' % scale
        c.label(y, name, row)
        c.text(COL, y, s, scale, f=font)
        y += row + 8
    y += 8
    c.rule(y)
    y += 20

    # Every character, at twice size.
    chars = (''.join(chr(i) for i in range(0x21, 0x7f)) +
             ''.join(chr(i) for i in range(0xa1, 0x100) if i != 0xad) +
             ''.join(bytes([b]).decode('cp1252') for b in range(0x80, 0xa0)
                     if b not in (0x81, 0x8d, 0x8f, 0x90, 0x9d)))
    c.label(y, 'CHARACTERS', H * 2)
    for s in wrap(c, chars, W - MARGIN - COL, 2):
        c.text(COL, y, s, 2)
        y += H * 2
    y += 14
    c.rule(y)
    y += 20

    # Symbols, large, in the larger size.
    sym = '\u20ac \u00a7 \u00b6 \u2020 \u2021 \u2022 \u2026 \u2030 \u2122 \u00a9 \u00ae \u00ab \u00bb \u201c \u201d'
    c.label(y, 'SYMBOLS', big.height * 2)
    c.text(COL, y, sym, 2, f=big)
    y += big.height * 2 + 14
    c.rule(y)
    y += 20

    # In use: a menu, at twice size.
    demo = menu_demo(f)
    big = demo.resize((demo.width * 2, demo.height * 2), Image.NEAREST)
    c.label(y, 'IN USE', big.height)
    c.im.paste(big, (COL, y))
    y += big.height + 20
    c.rule(y)
    y += 20

    # The formats.
    c.label(y, 'FORMATS', H * 2)
    c.text(COL, y, 'BDF   Plan 9   Windows FON   TrueType', 2)
    y += H * 2 + MARGIN

    im = c.im.crop((0, 0, W, y))
    im = im.resize((W * OUT_SCALE, y * OUT_SCALE), Image.NEAREST)
    im.save(out, optimize=True)


if __name__ == '__main__':
    main(*sys.argv[1:4])
