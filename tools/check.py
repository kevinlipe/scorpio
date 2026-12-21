"""Check built fonts against the source, pixel for pixel.

Usage: python3 tools/check.py SRC FONT.bdf FONT.ttf

Reads the BDF back, and draws every character from the TTF with FreeType
(freetype-py, monochrome) at the native size and twice it, and compares each
with the source. Exits non-zero on any difference.
"""
import sys
import scorpio


def source_cell(f, g, scale=1):
    w = max(g.width, g.adv)
    return [[g.ink(x // scale, y // scale) if x // scale < g.width else False
             for x in range(w * scale)] for y in range(f.height * scale)]


def ttf_cell(face, f, g, scale):
    import freetype
    face.load_char(chr(g.code), freetype.FT_LOAD_RENDER |
                   freetype.FT_LOAD_TARGET_MONO)
    gl, bm = face.glyph, face.glyph.bitmap
    w = max(g.width, g.adv) * scale
    grid = [[False] * w for _ in range(f.height * scale)]
    extra = gl.advance.x != g.adv * scale * 64
    for y in range(bm.rows):
        for x in range(bm.width):
            if bm.buffer[y * bm.pitch + x // 8] >> (7 - x % 8) & 1:
                gx, gy = gl.bitmap_left + x, f.ascent * scale - gl.bitmap_top + y
                if 0 <= gx < w and 0 <= gy < len(grid):
                    grid[gy][gx] = True
                else:
                    extra = True
    return grid, extra


def bdf_glyphs(path, f):
    out, cur = {}, None
    lines = open(path).read().split('\n')
    i = 0
    while i < len(lines):
        l = lines[i].split()
        if l and l[0] == 'ENCODING':
            cur = {'code': int(l[1])}
        elif l and l[0] == 'DWIDTH':
            cur['adv'] = int(l[1])
        elif l and l[0] == 'BBX':
            cur['bbx'] = [int(v) for v in l[1:]]
        elif l and l[0] == 'BITMAP':
            w, h, xo, yo = cur['bbx']
            grid = [[False] * max(cur['adv'], w + xo) for _ in range(f.height)]
            for r in range(h):
                n = int(lines[i + 1 + r], 16)
                nb = len(lines[i + 1 + r]) * 4
                for x in range(w):
                    if n >> (nb - 1 - x) & 1:
                        grid[f.ascent - yo - h + r][xo + x] = True
            out[cur['code']] = (cur['adv'], grid)
            i += h
        i += 1
    return out


def main(src, bdf_path, ttf_path):
    f = scorpio.load(src)
    bad = 0
    try:
        import freetype
    except ImportError:
        freetype = None
        print('freetype-py not installed: TTF not checked')
    for scale in (1, 2) if freetype else ():
        face = freetype.Face(ttf_path)
        face.set_pixel_sizes(0, f.pixelsize * scale)
        for code, g in sorted(f.glyphs.items()):
            got, extra = ttf_cell(face, f, g, scale)
            if got != source_cell(f, g, scale) or extra:
                bad += 1
                print('ttf %dx: U+%04X differs' % (scale, code))
    bdf = bdf_glyphs(bdf_path, f)
    for code, g in sorted(f.glyphs.items()):
        adv, grid = bdf.get(code, (None, None))
        want = source_cell(f, g)
        if adv != g.adv or grid != [r + [False] * (len(grid[0]) - len(r))
                                     for r in want]:
            bad += 1
            print('bdf: U+%04X differs' % code)
    if set(bdf) != set(f.glyphs):
        bad += 1
        print('bdf: character set differs')
    print('%s: %d glyphs, %d problems' % (src, len(f.glyphs), bad))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main(*sys.argv[1:4])
