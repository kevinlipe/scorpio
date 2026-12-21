# Builds every format from the one source. Plain BSD make and GNU make both
# run it.

PYTHON = python3
SRC = src/scorpio-12.txt
LIB = tools/scorpio.py

all: build/scorpio-12.bdf build/plan9/scorpio.12.font build/Scorpio.fon \
	build/Scorpio.ttf

build/scorpio-12.bdf: $(SRC) $(LIB) tools/mkbdf.py
	@mkdir -p build
	$(PYTHON) tools/mkbdf.py $(SRC) $@

build/plan9/scorpio.12.font: $(SRC) $(LIB) tools/mkp9.py
	@rm -rf build/plan9
	$(PYTHON) tools/mkp9.py $(SRC) build/plan9 scorpio.12

build/Scorpio.fon: $(SRC) $(LIB) tools/mkfon.py
	@mkdir -p build
	$(PYTHON) tools/mkfon.py $(SRC) $@

build/Scorpio.ttf: $(SRC) $(LIB) tools/mkttf.py
	@mkdir -p build
	$(PYTHON) tools/mkttf.py $(SRC) $@

# Compares every built font with the source, pixel for pixel. The TTF part
# needs freetype-py.
check: all
	$(PYTHON) tools/check.py $(SRC) build

specimen: build/specimen.png

build/specimen.png: $(SRC) $(LIB) tools/proof.py
	@mkdir -p build
	$(PYTHON) tools/proof.py $(SRC) $@

# The README's picture. It is committed, so redraw it after changing the font.
showcase: $(SRC) $(LIB) tools/showcase.py
	$(PYTHON) tools/showcase.py $(SRC) docs/showcase.png

clean:
	rm -rf build

.PHONY: all check specimen showcase clean
