# The How It's Made page (index.html) and its screenshots (also used by the front page). Each screenshot is taken from the live game
# (shots.py: sixteen right answers, then a picture), so it is retaken when the game is rebuilt.
# The page is written under a temporary name and renamed into place,
# so a visitor never gets a half-written page.
# shots.py and thumbs.py open the pages at $SITE (default https://multiply.by); the top-level
# make runs this Makefile under ../bin/serve-local, which serves this folder's parent and sets SITE.

# PY, the Python for the model calls, and the build's Python on PATH: ../bin/tools.mk.
# run-claude.py calls the model with whichever API key there is (OpenRouter, Anthropic, OpenAI or
# Google; see mk-gamify); with MK_DIRECT=1, the Anthropic API with ~/.anthropic_key.
include ../bin/tools.mk

# The games on the site (grid.md's list), in specs/orders.txt's order (the base game, built first
# anyway, is not here); the top-level Makefile builds these folders too, in this order.
GAMES = robot dots dino monster blocks trains planes reward evolution chinese test
SHOTS = base.png $(GAMES:%=%.png)
# Animated pictures (game-svg.py: the game's own animated SVG, copied out with its CSS and colour
# definitions), on the How It's Made card and the front page in place of the still screenshot (grid.md);
# the still .png stays for the store pictures.
ANIMS = dino.svg
# The front page's strip pictures (thumbs.py: the game's main picture, 200 x 160). Made only when
# missing (no prerequisites), so a hand-made one in ../thumbnails/ is never overwritten; delete a
# file to make it again.
THUMBS = $(GAMES:%=../thumbnails/%-thumbnail.png)
# The big icons of the game board (grid.md) and How It's Made's cards: the strip's picture (thumbs.py,
# the game's main picture only: no question, no progress bar) at 824 x 660, WebP (small: the
# front page loads twelve), retaken when the game
# is rebuilt. Dinosaurs has dino.svg (ANIMS) instead. Test has no picture of its own (a plain test):
# its icon is the hand-made clipboard of ../thumbnails/test-thumbnail.png, made only when missing
# and never retaken from the game (since 2026-12-15: its rebuild has no #main-picture).
ICONS = base-icon.webp test-icon.webp $(filter-out dino-icon.webp test-icon.webp,$(GAMES:%=%-icon.webp))

all: $(SHOTS) $(ANIMS) $(THUMBS) $(ICONS) index.html

../thumbnails/%-thumbnail.png:
	mkdir -p ../thumbnails
	python3 thumbs.py $* $@.tmp.png
	mv $@.tmp.png $@

base-icon.webp: ../base/index.html thumbs.py
	python3 thumbs.py base $@.tmp.webp 824 660
	mv $@.tmp.webp $@

test-icon.webp: | ../thumbnails/test-thumbnail.png
	python3 -c "from PIL import Image; Image.open('../thumbnails/test-thumbnail.png').convert('RGB').resize((824, 660), Image.LANCZOS).save('$@.tmp.webp', 'WEBP', quality=90)"
	mv $@.tmp.webp $@

%-icon.webp: ../%/index.html thumbs.py
	python3 thumbs.py $* $@.tmp.webp 824 660
	mv $@.tmp.webp $@

# The base game (https://multiply.by/base/).
base.png: ../base/index.html shots.py
	python3 shots.py base $@.tmp.png
	mv $@.tmp.png $@

%.png: ../%/index.html shots.py
	python3 shots.py $* $@.tmp.png
	mv $@.tmp.png $@

%.svg: ../%/index.html game-svg.py
	python3 game-svg.py $* $@.tmp.svg
	mv $@.tmp.svg $@

# page.html is the model's build; index.html is it with the web app's head tags (../specs/head.txt:
# manifest, app icon, pwa.js, which makes the words "install the web app" install the site)
# inserted before </head>, so a change to them needs no new model build.
page.html: prompt.txt ../bin/check-scripts.py
	ANTHROPIC_API_KEY="$$(cat $$HOME/.anthropic_key 2>/dev/null)" $(PY) ../about/run-claude.py prompt.txt page.html.tmp
	python3 ../bin/check-scripts.py page.html.tmp
	python3 ../bin/frame-check.py page.html.tmp || echo 'note: the code of the site frame differs from layout.txt (not a failure since 2026-12-07; page-check.py tests what the frame does)'
	mv page.html.tmp page.html

../build/pwa-head.html: ../specs/head.txt
	$(MAKE) -C .. build/pwa-head.html

index.html: page.html ../build/pwa-head.html ../bin/check-scripts.py
	test "$$(grep -c "</head>" page.html)" = 1
	sed "/<\/head>/e cat ../build/pwa-head.html" page.html > index.html.tmp
	python3 ../bin/check-scripts.py index.html.tmp
	mv index.html.tmp index.html

# The page's complete build instructions (the file SOURCE links to): page.txt with the
# site's shared layout.txt put in at its "#include layout.txt" line.
prompt.txt: page.txt ../specs/layout.txt ../specs/footer.txt ../specs/orders.txt ../bin/assemble-spec
	../bin/assemble-spec page.txt > prompt.txt.tmp
	mv prompt.txt.tmp prompt.txt

.PHONY: all
