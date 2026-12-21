# Scorpio

![Scorpio font showcase](docs/showcase.png)

A proportional bitmap font for user interfaces, inspired by the look of
DECwindows on VAX/VMS around 1990. Scorpio was the development codename of an
LSI VAX chip set.

The one size so far is 12 pixels: 17-pixel line, ascent 13, descent 4,
covering all of ISO 8859-1 and Windows-1252.

## Formats

`make` builds everything into `build/`:

| File | For |
|---|---|
| `scorpio-12.bdf` | X11 and anything that reads BDF |
| `plan9/scorpio.12.font` + subfonts | Plan 9, plan9port, and programs that read Plan 9 fonts |
| `Scorpio.fon` | Windows 3.x-style raster font, Windows-1252 |
| `Scorpio.ttf` | TrueType with outlines traced from the pixels |

The TTF draws exactly as the bitmap at 12 pixels per em and whole multiples
of it: 9 pt at 96 dpi, 18 pt, 27 pt. At other sizes it scales like any
outline font and the pixels go soft.

Characters the font lacks are drawn as a box: `.notdef` in the TTF, U+FFFD in
the Plan 9 font, and the default character (0x7F) in the FON.

## Building

You need Python 3 and fontTools. `make check` also needs freetype-py, and
compares every built font with the source pixel for pixel. `make specimen`
draws `build/specimen.png`, and `make showcase` redraws the picture at the
top of this file, `docs/showcase.png`, which is committed. The Makefile
runs under BSD make and GNU make.

## Editing

The whole font is one text file, `src/scorpio-12.txt`. Each character is a
`U+XXXX` line and 17 rows of `.` and `#`, with the baseline under the
thirteenth row. Rows are as wide as the character's advance. `tools/scorpio.py`
describes the format in full.

## Provenance

Scorpio's glyphs started as a pixel-for-pixel transcription of the interface
font DECwindows drew on a VAXstation, re-entered into Scorpio's own source
format. The source carries none of the original font files, names or
metadata. Its own work so far: the Windows-1252 characters the original
lacked (curly and low quotes, en and em dashes, € ƒ † ‡ • … ‰ ™ ‹ › Š š Ž ž ˆ
˜), a shorter hyphen, a wider degree sign, and the missing-character box.
DEC, DECwindows, VAX and VMS are names of Digital Equipment Corporation's
products, used here only to say where the inspiration came from.

## License

Public domain. The font and the tools are dedicated to the public domain
under CC0 1.0 Universal: see `LICENSE`. No rights reserved.
