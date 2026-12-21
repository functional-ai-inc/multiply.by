# The Catalog page (index.html, https://multiply.by/catalog/): every game's finish screen without
# the score and the games grid (its stage pictures and its own block of facts) in one place.
# The page is built by an AI model from page.txt; the finish screens are copied from the games by
# extract.py into GAME.html (one per game, shown in the page's <iframe>s), retaken when the game
# is rebuilt. extract.py opens the games at $SITE (default https://multiply.by); the top-level
# make runs this Makefile under ../bin/serve-local, which serves this folder's parent.
# Every file is written under a temporary name and renamed into place,
# so a visitor never gets a half-written page.

# PY, the Python for the model calls, and the build's Python on PATH: ../bin/tools.mk.
# run-claude.py calls the model with whichever API key there is (see mk-gamify).
include ../bin/tools.mk

# The games (how-its-made/Makefile's list), not the base game: it has no stages or facts of its own.
GAMES := $(shell sed -n 's/^GAMES *= *//p' ../how-its-made/Makefile)
COPIES = $(GAMES:%=%.html)
# The prompt box's text (the prompt less the parts cuts.txt names) and the model (prompt-extract.py),
# remade when the prompt, the build or cuts.txt changes.
PROMPTS = $(GAMES:%=%-prompt.json)

all: $(COPIES) $(PROMPTS) index.html

copies: $(COPIES) $(PROMPTS)

# A game's finish screen, retaken when the game is newer.
$(COPIES): %.html: ../%/index.html extract.py
	python3 extract.py $* $@.tmp
	mv $@.tmp $@

$(PROMPTS): %-prompt.json: ../%/prompt.txt ../%/build.txt prompt-extract.py cuts.txt
	python3 prompt-extract.py $* $@.tmp
	mv $@.tmp $@

index.html: prompt.txt ../bin/check-scripts.py
	ANTHROPIC_API_KEY="$$(cat $$HOME/.anthropic_key 2>/dev/null)" $(PY) ../about/run-claude.py prompt.txt index.html.tmp
	python3 ../bin/check-scripts.py index.html.tmp
	python3 ../bin/frame-check.py index.html.tmp || echo 'note: the code of the site frame differs from layout.txt (not a failure since 2026-12-07; page-check.py tests what the frame does)'
	mv index.html.tmp index.html

# The page's complete build instructions (the file SOURCE links to): page.txt with the site's
# shared layout.txt, footer.txt and orders.txt put in at its "#include" lines.
prompt.txt: page.txt ../specs/layout.txt ../specs/footer.txt ../specs/orders.txt ../bin/assemble-spec
	../bin/assemble-spec page.txt > prompt.txt.tmp
	mv prompt.txt.tmp prompt.txt

.PHONY: all copies
