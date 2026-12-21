# Builds every format from the sources, one per size. Plain BSD make and GNU
# make both run it.

PYTHON = python3
LIB = tools/scorpio.py
S12 = src/scorpio-12.txt
S16 = src/scorpio-16.txt

all: build/scorpio-12.bdf build/scorpio-16.bdf \
	build/plan9/scorpio.12.font build/plan9/scorpio.16.font \
	build/Scorpio.fon build/Scorpio12.ttf build/Scorpio16.ttf

build/scorpio-12.bdf: $(S12) $(LIB) tools/mkbdf.py
	@mkdir -p build
	$(PYTHON) tools/mkbdf.py $(S12) $@

build/scorpio-16.bdf: $(S16) $(LIB) tools/mkbdf.py
	@mkdir -p build
	$(PYTHON) tools/mkbdf.py $(S16) $@

build/plan9/scorpio.12.font: $(S12) $(LIB) tools/mkp9.py
	@rm -f build/plan9/scorpio.12.*
	$(PYTHON) tools/mkp9.py $(S12) build/plan9 scorpio.12

build/plan9/scorpio.16.font: $(S16) $(LIB) tools/mkp9.py
	@rm -f build/plan9/scorpio.16.*
	$(PYTHON) tools/mkp9.py $(S16) build/plan9 scorpio.16

# Both sizes in one font library, as Windows font files hold them.
build/Scorpio.fon: $(S12) $(S16) $(LIB) tools/mkfon.py
	@mkdir -p build
	$(PYTHON) tools/mkfon.py $(S12) $(S16) $@

build/Scorpio12.ttf: $(S12) $(LIB) tools/mkttf.py
	@mkdir -p build
	$(PYTHON) tools/mkttf.py $(S12) $@

build/Scorpio16.ttf: $(S16) $(LIB) tools/mkttf.py
	@mkdir -p build
	$(PYTHON) tools/mkttf.py $(S16) $@

# Compares every built font with the source, pixel for pixel. The TTF part
# needs freetype-py.
check: all
	$(PYTHON) tools/check.py $(S12) build/scorpio-12.bdf build/Scorpio12.ttf
	$(PYTHON) tools/check.py $(S16) build/scorpio-16.bdf build/Scorpio16.ttf

specimen: build/specimen.png

build/specimen.png: $(S12) $(LIB) tools/proof.py
	@mkdir -p build
	$(PYTHON) tools/proof.py $(S12) $@

# The README's picture. It is committed, so redraw it after changing the font.
showcase: $(S12) $(S16) $(LIB) tools/showcase.py
	$(PYTHON) tools/showcase.py $(S12) $(S16) docs/showcase.png

clean:
	rm -rf build

.PHONY: all check specimen showcase clean
