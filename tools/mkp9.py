"""Write a Plan 9 font: a .font file and one subfont per run of characters.

Usage: python3 tools/mkp9.py SRC OUTDIR NAME
writes OUTDIR/NAME.font and OUTDIR/NAME.XXXX subfonts beside it, named by
their first code point. Subfont images are uncompressed k1, 1 for ink.
"""
import os, struct, sys
import scorpio


def runs(codes):
    """Split sorted code points into runs with no gaps."""
    out = []
    for c in codes:
        if out and c == out[-1][-1] + 1:
            out[-1].append(c)
        else:
            out.append([c])
    return out


def subfont(f, codes):
    gl = [f.glyphs[c] for c in codes]
    W = sum(g.width for g in gl)
    H = f.height
    stride = (W + 7) // 8
    pix = bytearray(stride * H)
    chars, x = [], 0
    for g in gl:
        b = g.box()
        top, bottom = (b[1], b[3]) if b else (0, 0)
        chars.append(struct.pack('<HBBbB', x, top, bottom, 0, g.adv))
        for y in range(H):
            for i in range(g.width):
                if g.ink(i, y):
                    p = x + i
                    pix[y * stride + p // 8] |= 0x80 >> (p % 8)
        x += g.width
    chars.append(struct.pack('<HBBbB', x, 0, 0, 0, 0))
    head = ''.join('%11s ' % v for v in ('k1', 0, 0, W, H)).encode()
    sub = ''.join('%11d ' % v for v in (len(gl), H, f.ascent)).encode()
    return head + bytes(pix) + sub + b''.join(chars)


def main(src, outdir, name):
    f = scorpio.load(src)
    os.makedirs(outdir, exist_ok=True)
    if 0xFFFD not in f.glyphs:
        # Plan 9 programs, dave among them, draw U+FFFD for a character the
        # font lacks: give them the box.
        box = scorpio.notdef(f)
        box.code = 0xFFFD
        f.glyphs[0xFFFD] = box
    lines = ['%d %d' % (f.height, f.ascent)]
    for run in runs(sorted(f.glyphs)):
        sf = '%s.%04X' % (name, run[0])
        with open(os.path.join(outdir, sf), 'wb') as o:
            o.write(subfont(f, run))
        lines.append('0x%04X\t0x%04X\t%s' % (run[0], run[-1], sf))
    with open(os.path.join(outdir, name + '.font'), 'w') as o:
        o.write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    main(*sys.argv[1:4])
