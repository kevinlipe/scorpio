# Scorpio

![Scorpio font showcase](docs/showcase.png)

A proportional bitmap font for user interfaces, inspired by the look of
DECwindows on VAX/VMS around 1990. Scorpio was the development codename of an
LSI VAX chip set.

It comes in two sizes, both covering all of ISO 8859-1 and Windows-1252:

| Size | Line | Ascent | Descent | Windows points at 96 dpi |
|---|---|---|---|---|
| 12 px | 17 | 13 | 4 | 9 |
| 16 px | 21 | 16 | 5 | 12 |

## Formats

`make` builds everything into `build/`, where N is 12 or 16:

| File | For |
|---|---|
| `scorpio-N.bdf` | X11 and anything that reads BDF |
| `plan9/scorpio.N.font` + subfonts | Plan 9, plan9port, and programs that read Plan 9 fonts |
| `Scorpio.fon` | Windows 3.x-style raster font, Windows-1252, both sizes in one file |
| `Scorpio.ttf`, `Scorpio16.ttf` | TrueType with outlines traced from the pixels |

Each size is its own TrueType family, since each has its own outlines: the
12-pixel size is "Scorpio" and the 16-pixel size "Scorpio 16". A TTF draws
exactly as its bitmap at its pixel size per em and whole multiples of it:
Scorpio at 12 px (9 pt at 96 dpi), 24 px, 36 px; Scorpio 16 at 16 px
(12 pt), 32 px, 48 px. At other sizes it
scales like any outline font and the pixels go soft.

Characters the font lacks are drawn as a box: `.notdef` in the TTF, U+FFFD in
the Plan 9 font, and the default character (0x7F) in the FON.

## Building

You need Python 3 and fontTools. `make check` also needs freetype-py, and
compares every built font with the source pixel for pixel. `make specimen`
draws `build/specimen.png`, and `make showcase` redraws the picture at the
top of this file, `docs/showcase.png`, which is committed. The Makefile
runs under BSD make and GNU make.

## Editing

Each size is one text file, `src/scorpio-12.txt` and `src/scorpio-16.txt`.
Each character is a `U+XXXX` line and a row of `.` and `#` for every pixel of
the line (17 or 21), with the baseline under the ascent's last row. Rows are
as wide as the character's advance. `tools/scorpio.py` describes the format
in full.

## Provenance

Scorpio's glyphs started as a pixel-for-pixel transcription of the interface
font DECwindows drew on a VAXstation, in the 12- and 16-pixel sizes it came
in, re-entered into Scorpio's own source format. The source carries none of the original font files, names or
metadata. Its own work so far: the Windows-1252 characters the original
lacked in each size (curly and low quotes, en and em dashes, € ƒ † ‡ • … ‰ ™ ‹ › Š š Ž ž ˆ
˜, and at 16 px Œ œ Ÿ), a shorter hyphen, a wider degree sign at 12 px, and
the missing-character box.
DEC, DECwindows, VAX and VMS are names of Digital Equipment Corporation's
products, used here only to say where the inspiration came from.

## License

Public domain. The font and the tools are dedicated to the public domain
under CC0 1.0 Universal: see `LICENSE`. No rights reserved.
