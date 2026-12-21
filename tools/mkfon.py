"""Write a Windows 3 .FON: an FNT 2.0 raster font for each source, every
one Windows-1252 (ANSI), inside a 16-bit New Executable.

Usage: python3 tools/mkfon.py SRC... OUT.fon

The NE layout follows what Windows 3.x font libraries hold: an MZ stub, the
NE header, a resource table with one FONTDIR and a FONT resource per size, the
resident and non-resident name tables (the latter carrying the FONTRES
description), then the resources themselves.
"""
import struct, sys
import scorpio

ALIGN = 4  # resource alignment shift: resources sit on 16-byte boundaries
DPI = 96
DEFAULT = 0x7f


def w(*v):
    return struct.pack('<%dH' % len(v), *v)


def pascal(s):
    return bytes([len(s)]) + s.encode('latin-1')


def cp1252(b):
    try:
        return ord(bytes([b]).decode('cp1252'))
    except UnicodeDecodeError:
        return None


def fnt(f):
    first, last = 0x20, 0xff
    H = f.height
    points = round(f.pixelsize * 72 / DPI)
    face = f.family.encode('latin-1') + b'\0'
    # Every code in range needs a bitmap. A code with no character repeats
    # the box at DEFAULT, 0x7F, which is not a character in Windows-1252;
    # that sameness is how a reader tells a missing character.
    box = scorpio.notdef(f)
    glyphs = []
    for b in range(first, last + 1):
        u = cp1252(b)
        g = f.glyphs.get(u) if u is not None and b != DEFAULT else None
        glyphs.append(g or box)
    for g in glyphs:
        if g.width != g.adv:
            raise SystemExit('U+%04X: ink past the advance cannot go in a FNT'
                             % g.code)
    table = 118
    nent = len(glyphs) + 1          # plus the sentinel
    bits = table + nent * 4
    out, offs = bytearray(), []
    for g in glyphs:
        offs.append(bits + len(out))
        for c in range((g.width + 7) // 8):
            for y in range(H):
                byte = 0
                for i in range(8):
                    x = c * 8 + i
                    if x < g.width and g.ink(x, y):
                        byte |= 0x80 >> i
                out.append(byte)
    if len(out) & 1:
        out.append(0)
    sentinel = bits + len(out)
    out += bytes(H)                 # the sentinel: one blank 8-pixel column
    face_off = bits + len(out)
    size = face_off + len(face)
    if size > 0xffff:
        raise SystemExit('font too big for FNT 2.0')
    advs = [g.adv for g in glyphs]
    widthbytes = sum((a + 7) // 8 for a in advs) + 2
    widthbytes += widthbytes & 1
    # The 60-byte field Windows calls the copyright holds the licence.
    notice = f.meta['license'].encode('latin-1')[:60].ljust(60, b'\0')
    hdr = struct.pack(
        '<HI60sHHHHHHHBBBHBHHBHHBBBBHIIIIB',
        0x200, size, notice, 0, points, DPI, DPI,
        f.ascent, H - f.pixelsize, 0,       # ascent, internal, external leading
        0, 0, 0, 400, 0,                    # italic, underline, strikeout, weight, ANSI
        0, H, 0x21,                         # pixwidth (variable), pixheight, VARIABLE|FF_SWISS
        round(sum(advs) / len(advs)), max(advs),
        first, last, DEFAULT - first, 0x20 - first, widthbytes,
        0, face_off, 0, bits, 0)            # device, face, bits pointer/offset
    assert len(hdr) == 118
    tab = b''.join(struct.pack('<HH', a, o) for a, o in zip(advs, offs))
    tab += struct.pack('<HH', 8, sentinel)
    data = hdr + tab + bytes(out) + face
    assert len(data) == size
    return data


def align(b, shift=ALIGN):
    n = (1 << shift)
    return b + bytes(-len(b) % n)


def fon(fs):
    """A font library holding one raster font per source, smallest first."""
    fs = sorted(fs, key=lambda f: f.pixelsize)
    fonts = [fnt(f) for f in fs]
    family = fs[0].family
    name = family.upper()
    desc = 'FONTRES 100,%d,%d : %s %s' % (DPI, DPI, family, ', '.join(
        str(round(f.pixelsize * 72 / DPI)) for f in fs))
    fontdir = w(len(fonts)) + b''.join(
        w(i + 1) + font[:113] + b'\0' + family.encode('latin-1') + b'\0'
        for i, font in enumerate(fonts))

    stub_code = bytes([0x0e, 0x1f, 0xba, 0x0e, 0x00, 0xb4, 0x09, 0xcd, 0x21,
                       0xb8, 0x01, 0x4c, 0xcd, 0x21])
    stub = stub_code + b'This is a Windows font file.\r\n$'
    ne_off = 0x40 + len(stub)
    ne_off += -ne_off % 16

    # Tables after the 64-byte NE header, offsets relative to it.
    resident = pascal(name) + w(0) + b'\0'
    modref = b''
    imported = b'\0'
    entry = b'\0\0'
    nonres = pascal(desc) + w(0) + b'\0'

    def build(dir_off, font_off):
        rt = w(ALIGN)
        rt += w(0x8007, 1) + b'\0' * 4
        rt += w(dir_off >> ALIGN, len(align(fontdir)) >> ALIGN, 0x0c50,
                0, 0, 0)          # id patched below: points at "FONTDIR"
        rt += w(0x8008, len(fonts)) + b'\0' * 4
        off = font_off
        for i, font in enumerate(fonts):
            rt += w(off >> ALIGN, len(align(font)) >> ALIGN, 0x1c30,
                    0x8001 + i, 0, 0)
            off += len(align(font))
        rt += w(0)
        name_off = len(rt)
        rt += pascal('FONTDIR') + b'\0'
        rt = bytearray(rt)
        struct.pack_into('<H', rt, 2 + 8 + 6, name_off)
        return bytes(rt)

    rt = build(0, 0)
    hdr_len = 0x40
    rt_off = hdr_len
    res_off = rt_off + len(rt)
    mod_off = res_off + len(resident)
    imp_off = mod_off + len(modref)
    ent_off = imp_off + len(imported)
    nonres_abs = ne_off + ent_off + len(entry)
    end = nonres_abs + len(nonres)
    dir_off = end + (-end % (1 << ALIGN))
    font_off = dir_off + len(align(fontdir))
    rt = build(dir_off, font_off)

    ne = struct.pack(
        '<2sBBHHIHHHHIIHHHHHHHHIHHHBBHHHH',
        b'NE', 5, 10, ent_off, len(entry), 0,
        0x8300,                     # library, protected mode, no data segment
        0, 0, 0, 0, 0,              # autodata, heap, stack, CS:IP, SS:SP
        0, 0, len(nonres),          # segments, module refs, non-resident size
        hdr_len, rt_off, res_off, mod_off, imp_off, nonres_abs,
        0, ALIGN, 0,                # movable entries, alignment, res segments
        2, 0, 0, 0, 0, 0x300)       # Windows; Windows 3.0 expected
    assert len(ne) == 0x40, len(ne)

    file_len = font_off + sum(len(align(font)) for font in fonts)
    mz = struct.pack('<2sHHHHHHHHHHHHH', b'MZ', file_len % 512,
                     (file_len + 511) // 512, 0, 4, 0x10, 0xffff, 0, 0xb8,
                     0, 0, 0, 0x40, 0)
    mz += bytes(0x3c - len(mz)) + struct.pack('<I', ne_off)
    head = mz + stub
    head += bytes(ne_off - len(head))
    body = head + ne + rt + resident + modref + imported + entry + nonres
    body += bytes(dir_off - len(body))
    body += align(fontdir) + b''.join(align(font) for font in fonts)
    assert len(body) == file_len
    return body


if __name__ == '__main__':
    data = fon([scorpio.load(p) for p in sys.argv[1:-1]])
    with open(sys.argv[-1], 'wb') as o:
        o.write(data)
