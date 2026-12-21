"""Read Scorpio's source format.

A source file opens with "key value" lines (family, pixelsize, ascent,
descent, version, license, and optionally ttffamily, the TrueType family
name when it is not the family), then one block per character:

    U+0041 LATIN CAPITAL LETTER A
    ....##....
    ...           (ascent + descent rows in all)

The header line is the code point, optional key=value settings, and the
character's name, which is only a comment. Each row is '.' for paper and '#'
for ink, from the top of the cell down; the baseline is under row `ascent`.
Rows are as wide as the advance unless the header says adv=N, for a glyph
whose ink runs past it. Blank lines and lines starting with '%' are ignored.
"""
import re

class Glyph:
    def __init__(self, code, adv, rows):
        self.code, self.adv, self.rows = code, adv, rows

    @property
    def width(self):
        return len(self.rows[0])

    def ink(self, x, y):
        return self.rows[y][x] == '#'

    def box(self):
        """Ink bounds as (x0, y0, x1, y1), exclusive, in cell rows from the
        top; None for a blank glyph."""
        pts = [(x, y) for y, r in enumerate(self.rows)
               for x, c in enumerate(r) if c == '#']
        if not pts:
            return None
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return min(xs), min(ys), max(xs) + 1, max(ys) + 1


class Font:
    def __init__(self):
        self.meta = {}
        self.glyphs = {}

    @property
    def ascent(self):
        return int(self.meta['ascent'])

    @property
    def descent(self):
        return int(self.meta['descent'])

    @property
    def height(self):
        return self.ascent + self.descent

    @property
    def pixelsize(self):
        return int(self.meta['pixelsize'])

    @property
    def family(self):
        return self.meta['family']


HEAD = re.compile(r'^U\+([0-9A-Fa-f]{4,6})((?:\s+\w+=\S+)*)(?:\s+(.*))?$')


def load(path):
    f = Font()
    lines = [l.rstrip('\n') for l in open(path, encoding='utf-8')]
    i = 0
    def fail(msg):
        raise SystemExit('%s:%d: %s' % (path, i + 1, msg))
    while i < len(lines):
        line = lines[i].strip()
        if not line or line.startswith('%'):
            i += 1
            continue
        m = HEAD.match(line)
        if not m:
            if 'ascent' in f.meta and f.glyphs:
                fail('expected U+XXXX')
            k, _, v = line.partition(' ')
            f.meta[k] = v.strip()
            i += 1
            continue
        code = int(m.group(1), 16)
        opts = dict(o.split('=') for o in m.group(2).split())
        rows = lines[i + 1:i + 1 + f.height]
        if len(rows) != f.height:
            fail('U+%04X: want %d rows' % (code, f.height))
        rows = [r.strip() for r in rows]
        if len({len(r) for r in rows}) != 1:
            fail('U+%04X: rows differ in width' % code)
        if any(set(r) - set('.#') for r in rows):
            fail("U+%04X: rows may hold only '.' and '#'" % code)
        if code in f.glyphs:
            fail('U+%04X: defined twice' % code)
        adv = int(opts.get('adv', len(rows[0])))
        f.glyphs[code] = Glyph(code, adv, rows)
        i += 1 + f.height
    return f


def notdef(f):
    """The box drawn for a character the font lacks: an outline the height
    of the capitals, with a pixel of space each side."""
    top = f.ascent - cap_height(f)
    w = max(f.pixelsize // 2, 5)
    rows = []
    for y in range(f.height):
        if y < top or y >= f.ascent:
            rows.append('.' * (w + 2))
        elif y in (top, f.ascent - 1):
            rows.append('.' + '#' * w + '.')
        else:
            rows.append('.#' + '.' * (w - 2) + '#.')
    return Glyph(None, w + 2, rows)


def cap_height(f):
    return f.ascent - f.glyphs[ord('H')].box()[1]


def x_height(f):
    return f.ascent - f.glyphs[ord('x')].box()[1]
