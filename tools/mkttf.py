"""Write a TrueType font whose outlines are one size of Scorpio's pixels.
Each size is its own family, since each has its own outlines: the source's
ttffamily, or else its family. Scorpio 12 is "Scorpio"; Scorpio 16 is
"Scorpio 16".

Usage: python3 tools/mkttf.py SRC OUT.ttf

Each pixel is UNIT font units square and the em is pixelsize pixels, so at
pixelsize ppem (and whole multiples of it) every edge lands on the pixel
grid and the font draws exactly as the bitmap. Outlines are traced around
each glyph's ink, not drawn as a square per pixel, so they are clean shapes
with holes where the letters have them.
"""
import sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.agl import UV2AGL
from fontTools.ttLib import newTable
from fontTools.ttLib.tables.ttProgram import Program
import scorpio

UNIT = 100


def trace(g, ascent):
    """Return the closed outlines around g's ink, in pixel coordinates with y
    up from the baseline, outer contours clockwise and holes anticlockwise."""
    edges = {}
    H = len(g.rows)
    for y in range(H):
        for x in range(g.width):
            if not g.ink(x, y):
                continue
            b = ascent - y - 1          # bottom edge of this pixel, y up
            sq = [(x, b), (x, b + 1), (x + 1, b + 1), (x + 1, b)]
            for i in range(4):
                e = (sq[i], sq[(i + 1) % 4])
                rev = (e[1], e[0])
                if rev in edges:
                    del edges[rev]      # shared with a neighbour: inside
                else:
                    edges[e] = True
    out = {}
    for a, b in edges:
        out.setdefault(a, []).append(b)
    loops = []
    while out:
        start = next(iter(out))
        loop, p, prev = [start], start, None
        while True:
            nexts = out[p]
            if len(nexts) > 1 and prev is not None:
                # Two pixels touch corner to corner here: turn so the ink
                # stays on the right, keeping each loop simple.
                d = (p[0] - prev[0], p[1] - prev[1])
                right = (d[1], -d[0])
                q = next((n for n in nexts
                          if (n[0] - p[0], n[1] - p[1]) == right), nexts[0])
            else:
                q = nexts[0]
            nexts.remove(q)
            if not nexts:
                del out[p]
            prev, p = p, q
            if p == start:
                break
            loop.append(p)
        loops.append(simplify(loop))
    return loops


def simplify(loop):
    """Drop points that lie on a straight line between their neighbours."""
    n = len(loop)
    keep = []
    for i in range(n):
        a, b, c = loop[i - 1], loop[i], loop[(i + 1) % n]
        if (b[0] - a[0]) * (c[1] - b[1]) != (b[1] - a[1]) * (c[0] - b[0]):
            keep.append(b)
    return keep


def build(f, out):
    em = f.pixelsize * UNIT
    order = ['.notdef'] + [UV2AGL.get(c, 'uni%04X' % c)
                           for c in sorted(f.glyphs)]
    names = dict(zip(sorted(f.glyphs), order[1:]))
    fb = FontBuilder(em, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({c: names[c] for c in f.glyphs})

    glyphs, metrics = {}, {}
    box = scorpio.notdef(f)
    pen = TTGlyphPen(None)
    for loop in trace(box, f.ascent):
        pen.moveTo((loop[0][0] * UNIT, loop[0][1] * UNIT))
        for p in loop[1:]:
            pen.lineTo((p[0] * UNIT, p[1] * UNIT))
        pen.closePath()
    glyphs['.notdef'] = pen.glyph()
    metrics['.notdef'] = (box.adv * UNIT, box.box()[0] * UNIT)

    for code, g in f.glyphs.items():
        pen = TTGlyphPen(None)
        for loop in trace(g, f.ascent):
            pen.moveTo((loop[0][0] * UNIT, loop[0][1] * UNIT))
            for p in loop[1:]:
                pen.lineTo((p[0] * UNIT, p[1] * UNIT))
            pen.closePath()
        glyph = pen.glyph()
        glyphs[names[code]] = glyph
        b = g.box()
        metrics[names[code]] = (g.adv * UNIT, b[0] * UNIT if b else 0)

    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    asc, desc = f.ascent * UNIT, f.descent * UNIT
    fb.setupHorizontalHeader(ascent=asc, descent=-desc, lineGap=0)
    version = f.meta.get('version', '1.0')
    family = f.meta.get('ttffamily', f.family)
    fb.setupNameTable({
        'familyName': family,
        'styleName': 'Regular',
        'uniqueFontIdentifier': '%s-Regular %s' % (family.replace(' ', ''), version),
        'fullName': family,
        'psName': family.replace(' ', '') + '-Regular',
        'version': 'Version %s' % version,
        'licenseDescription': f.meta['license'],
        'licenseInfoURL': 'https://creativecommons.org/publicdomain/zero/1.0/',
    })
    fb.setupOS2(version=4, sTypoAscender=asc, sTypoDescender=-desc, sTypoLineGap=0,
                usWinAscent=asc, usWinDescent=desc,
                sxHeight=scorpio.x_height(f) * UNIT,
                sCapHeight=scorpio.cap_height(f) * UNIT,
                achVendID='NONE', fsSelection=0x40 | 0x80,
                usWeightClass=400)
    fb.setupPost(isFixedPitch=0)
    # A font with no font program gets FreeType's auto-hinter (2.15 does
    # this even with a prep), and it snaps the tallest glyphs a pixel out of
    # place. An fpgm holding one empty function, and a prep turning on
    # dropout control, make FreeType use the TrueType interpreter instead:
    # with no glyph instructions it leaves outlines that are already on the
    # pixel grid exactly where they are.
    fpgm = newTable('fpgm')
    fpgm.program = Program()
    fpgm.program.fromAssembly(['PUSHB[ ]', '0', 'FDEF[ ]', 'ENDF[ ]'])
    fb.font['fpgm'] = fpgm
    prep = newTable('prep')
    prep.program = Program()
    prep.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]',
                               'PUSHB[ ]', '4', 'SCANTYPE[ ]'])
    fb.font['prep'] = prep
    gasp = newTable('gasp')
    gasp.version = 1
    gasp.gaspRange = {0xFFFF: 0x000F}
    fb.font['gasp'] = gasp
    fb.font['head'].fontRevision = float(version)
    fb.font['head'].flags |= 1 << 3       # integer ppem scaling
    fb.save(out)



if __name__ == '__main__':
    build(scorpio.load(sys.argv[1]), sys.argv[2])
