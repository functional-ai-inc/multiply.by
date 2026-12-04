# The Build it page (index.html) and its screenshots (also used by the front page). Each screenshot is taken from the live game
# (shots.py: sixteen right answers, then a picture), so it is retaken when the game is rebuilt.
# The page is written under a temporary name and renamed into place,
# so a visitor never gets a half-written page.
# shots.py and thumbs.py open the pages at $SITE (default https://multiply.by); the top-level
# make runs this Makefile under ../serve-local, which serves this folder's parent and sets SITE.

# The Python with the anthropic and openai packages (python3.10 here; python3 elsewhere).
# run-claude.py calls the model with whichever API key there is (OpenRouter, Anthropic, OpenAI or
# Google; see mk-gamify); with MK_DIRECT=1, the Anthropic API with ~/.anthropic_key.
PY ?= $(if $(shell command -v python3.10),python3.10,python3)

# The games on the site (grid.md's list); the top-level Makefile builds these folders too.
GAMES = trains monster dino planets chinese robot planes blocks evolution test dots
SHOTS = base.png $(GAMES:%=%.png)
# Animated pictures (game-svg.py: the game's own animated SVG, copied out with its CSS and colour
# definitions), on the Build It card and the front page in place of the still screenshot (grid.md);
# the still .png stays for the store pictures.
ANIMS = dino.svg
# The front page's strip pictures (thumbs.py: the game's main picture, 200 x 160). Made only when
# missing (no prerequisites), so a hand-made one in ../thumbnails/ is never overwritten; delete a
# file to make it again.
THUMBS = $(GAMES:%=../thumbnails/%-thumbnail.png)

all: $(SHOTS) $(ANIMS) $(THUMBS) index.html

../thumbnails/%-thumbnail.png:
	mkdir -p ../thumbnails
	python3 thumbs.py $* $@.tmp.png
	mv $@.tmp.png $@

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

# page.html is the model's build; index.html is it with the web app's head tags (../head.txt:
# manifest, app icon, pwa.js, which makes the words "install the web app" install the site)
# inserted before </head>, so a change to them needs no new model build.
page.html: prompt.txt ../check-scripts.py
	ANTHROPIC_API_KEY="$$(cat $$HOME/.anthropic_key 2>/dev/null)" $(PY) ../about/run-claude.py prompt.txt page.html.tmp
	python3 ../check-scripts.py page.html.tmp
	python3 ../frame-check.py page.html.tmp
	mv page.html.tmp page.html

../build/pwa-head.html: ../head.txt
	$(MAKE) -C .. build/pwa-head.html

index.html: page.html ../build/pwa-head.html ../check-scripts.py
	test "$$(grep -c "</head>" page.html)" = 1
	sed "/<\/head>/e cat ../build/pwa-head.html" page.html > index.html.tmp
	python3 ../check-scripts.py index.html.tmp
	mv index.html.tmp index.html

# The page's complete build instructions (the file SOURCE links to): page.txt with the
# site's shared layout.txt put in at its "#include layout.txt" line.
prompt.txt: page.txt ../layout.txt ../footer.txt ../orders.txt ../assemble-spec
	../assemble-spec page.txt > prompt.txt.tmp
	mv prompt.txt.tmp prompt.txt

.PHONY: all
