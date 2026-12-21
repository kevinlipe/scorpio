"""Write a BDF font from Scorpio source.

Usage: python3 tools/mkbdf.py SRC OUT.bdf
"""
import sys
import scorpio

def bdf(f):
    g = f.glyphs
    avg = round(sum(v.adv for v in g.values()) * 10 / len(g))
    xlfd = '-Scorpio-%s-Medium-R-Normal--%d-%d-75-75-P-%d-ISO10646-1' % (
        f.family, f.pixelsize, f.pixelsize * 10, avg)
    boxes = [v.box() for v in g.values() if v.box()]
    fbb = (max(b[2] - b[0] for b in boxes), f.height, 0, -f.descent)
    props = [
        ('FOUNDRY', '"Scorpio"'), ('FAMILY_NAME', '"%s"' % f.family),
        ('WEIGHT_NAME', '"Medium"'), ('SLANT', '"R"'),
        ('SETWIDTH_NAME', '"Normal"'), ('ADD_STYLE_NAME', '""'),
        ('PIXEL_SIZE', f.pixelsize), ('POINT_SIZE', f.pixelsize * 10),
        ('RESOLUTION_X', 75), ('RESOLUTION_Y', 75), ('SPACING', '"P"'),
        ('AVERAGE_WIDTH', avg), ('CHARSET_REGISTRY', '"ISO10646"'),
        ('CHARSET_ENCODING', '"1"'), ('FONT_ASCENT', f.ascent),
        ('FONT_DESCENT', f.descent), ('DEFAULT_CHAR', 0x3f),
        ('COPYRIGHT', '"%s"' % f.meta['copyright']),
    ]
    out = ['STARTFONT 2.1', 'FONT ' + xlfd,
           'SIZE %d 75 75' % f.pixelsize,
           'FONTBOUNDINGBOX %d %d %d %d' % fbb,
           'STARTPROPERTIES %d' % len(props)]
    out += ['%s %s' % p for p in props]
    out += ['ENDPROPERTIES', 'CHARS %d' % len(g)]
    for code, v in sorted(g.items()):
        b = v.box() or (0, f.ascent - 1, 0, f.ascent)
        x0, y0, x1, y1 = b
        w = x1 - x0
        out += ['STARTCHAR uni%04X' % code, 'ENCODING %d' % code,
                'SWIDTH %d 0' % round(v.adv * 1000 / f.pixelsize),
                'DWIDTH %d 0' % v.adv,
                'BBX %d %d %d %d' % (w, y1 - y0, x0, f.ascent - y1),
                'BITMAP']
        nb = max((w + 7) // 8, 1)
        for y in range(y0, y1):
            bits = ''.join('1' if v.ink(x, y) else '0' for x in range(x0, x1))
            n = int(bits or '0', 2) << (nb * 8 - w)
            out.append('%0*X' % (nb * 2, n))
        out.append('ENDCHAR')
    out.append('ENDFONT')
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    text = bdf(scorpio.load(sys.argv[1]))
    with open(sys.argv[2], 'w') as o:
        o.write(text)
