# Builds the whole site, every file nginx serves, from the specs in specs/ and the games' prompts:
# `make` (`make KEEP_GAMES=1` keeps the games already built). Its tools are in bin/; see README.md.

SPEC  = base/prompt.txt
HEAD  = specs/head.txt
FILES = sw.js pwa.js manifest.webmanifest icon.svg pwa-icon.svg pwa-icon-maskable.svg og-image.svg
ICONS = icon-192.png icon-512.png pwa-icon-192.png pwa-icon-512.png pwa-icon-maskable-512.png
# Stands for all the Play store screenshots (phone and tablets), which store-assets.py makes together.
STORE_SHOTS = android/assets/phone/phone-01-about.png

# Every page's prompt as a web page too: FOLDER/prompt.txt -> FOLDER/prompt/index.html
# (https://multiply.by/FOLDER/prompt/), and the front page's prompt.txt -> prompt/index.html.
PROMPT_PAGES = $(sort prompt/index.html base/prompt/index.html about/prompt/index.html \
  build-it/prompt/index.html catalog/prompt/index.html progress/prompt/index.html security/prompt/index.html reviews/prompt/index.html $(patsubst %/prompt.txt,%/prompt/index.html,$(wildcard */prompt.txt)))

# PY, the Python for the model calls, and the build's Python on PATH: tools.mk.
include bin/tools.mk
# The games on the site: build-it/Makefile's list (grid.md's games), each built by mk-gamify.
GAMES := $(shell sed -n 's/^GAMES *= *//p' build-it/Makefile)
GAME_PAGES = $(GAMES:%=%/index.html)
ifdef MODEL
export MK_MODEL := $(MODEL)
endif

# Before anything is built: check-tools checks for everything the build needs (programs, Python
# packages, Chromium, an API key). If something is missing, install-tools installs the Python
# packages and Chromium in the home folder (tools.mk's VENV; no sudo), and check-tools runs again,
# saying what is still missing (an API key, git) and stopping make. Once it passes it writes
# build/tools-ok and is not run again (delete that file to check again).
ifeq ($(wildcard build/tools-ok),)
ifneq ($(shell bin/check-tools $(PY) >/dev/null 2>&1 && echo ok),ok)
$(info make: installing what the build needs, in your home folder (once))
INSTALLED := $(shell bin/install-tools >&2 && echo ok)
ifneq ($(shell bin/check-tools $(PY) >&2 && echo ok),ok)
$(error add what is listed above, then run make again)
endif
endif
endif

# FROM A FRESH CLONE, `make` builds the whole site: every file nginx serves. One API key is
# enough, from OpenRouter, Anthropic, OpenAI or Google (mk-gamify, pick_call): each page is built
# with its folder's model when the key reaches it, else with the key's default model.
# `make MODEL=claude-opus-5-5` (any name a model file takes) builds every page with that model.
# A game is rebuilt when its prompt.txt, its model file or /gamify/ (gamify.md, grid.md,
# orders.txt, the base prompt) is newer than its page; `make KEEP_GAMES=1` keeps every built game
# as it is (and still builds a missing one). About and Build It are built here ONLY
# WHEN MISSING (their prerequisites are order-only): rebuild them with make in their folders.
# The owner's notes for the ChatGPT games are not in git: their page only where the notes are.
CHAT_GPT_LOCAL = $(if $(wildcard docs/chat-gpt-local.md),chat-gpt-local.html)
all: gamify/index.html android/index.html f-droid/index.html amazon/index.html ios/index.html video/index.html video/VIDEO.txt video/security/index.html $(CHAT_GPT_LOCAL) privacy/mobile-app/index.html privacy/website/index.html grid/prompt/index.html base/index.html index.html $(FILES) build/pwa-head.html $(ICONS) og-image.png \
  $(GAME_PAGES) about/index.html build-it/index.html catalog-copies catalog/index.html progress/index.html security/index.html reviews/index.html $(PROMPT_PAGES) $(STORE_SHOTS) sitemap.xml
	@echo "The site is built. To see it: python3 -m http.server 8000, then open http://localhost:8000/"

prompt-pages: $(PROMPT_PAGES)
.PHONY: all prompt-pages

# THE GAMES (https://multiply.by/trains/, ...), when missing or older than what they are built
# from: mk-gamify sends the game's prompt.txt with the text of /gamify/ and checks the page
# against the base game's GAME name.
ifdef KEEP_GAMES
$(GAME_PAGES): %/index.html: | %/prompt.txt %/model gamify/index.html base/index.html grid/prompt/index.html
else
$(GAME_PAGES): %/index.html: %/prompt.txt %/model gamify/index.html | base/index.html grid/prompt/index.html
endif
	cd $(@D) && $(PY) ../bin/mk-gamify

# ABOUT and BUILD IT, only when missing (their own Makefiles rebuild them). Build It's screenshots
# are taken of the games just built, served by serve-local.
about/prompt.txt build-it/prompt.txt catalog/prompt.txt progress/prompt.txt security/prompt.txt reviews/prompt.txt:
	$(MAKE) -C $(@D) prompt.txt

about/index.html: | about/prompt.txt
	$(MAKE) -C about index.html PY=$(PY)

build-it/index.html: | $(GAME_PAGES) base/index.html build-it/prompt.txt build/pwa-head.html
	bin/serve-local $(MAKE) -C build-it PY=$(PY)

# THE CATALOG (https://multiply.by/catalog/): the page only when missing, like About; its copies of
# the games' finish screens (catalog/GAME.html) every time a game is newer than its copy, taken of
# the games just built, served by serve-local.
catalog/index.html: | catalog/prompt.txt
	$(MAKE) -C catalog index.html PY=$(PY)

# PROGRESS (https://multiply.by/progress/): only when missing, like About.
progress/index.html: | progress/prompt.txt
	$(MAKE) -C progress index.html PY=$(PY)

# SECURITY (https://multiply.by/security/): only when missing, like About. The models' answers it
# shows (security/results.json) are made only by hand, `make -C security check` (it costs about
# $1.50 and needs an OpenRouter key); without them the page says the check has not been run.
security/index.html: | security/prompt.txt
	$(MAKE) -C security index.html PY=$(PY)

# REVIEWS (https://multiply.by/reviews/): only when missing, like Security; the models' answers it
# shows (reviews/results.json) are made only by hand, `make -C reviews review`.
reviews/index.html: | reviews/prompt.txt
	$(MAKE) -C reviews index.html PY=$(PY)

catalog-copies: | $(GAME_PAGES)
	bin/serve-local $(MAKE) -C catalog copies PY=$(PY)
.PHONY: catalog-copies

# THE BASE GAME (https://multiply.by/base/)
# Its complete prompt (base/prompt.txt, shown on its prompt/ page and Build It's Base Game card): game.txt with the
# site's shared layout.txt put in at its "#include layout.txt" line.
$(SPEC): specs/game.txt specs/layout.txt bin/assemble-spec
	mkdir -p base
	bin/assemble-spec specs/game.txt > $(SPEC).tmp
	mv $(SPEC).tmp $(SPEC)

# https://multiply.by/gamify/: ONE file for building a GAMIFIED game in any chatbot: gamify.md,
# grid.md (the games grid on the finish screen) and orders.txt (its order), then the base game's
# complete
# prompt, HTML-escaped in a <pre> (Gemini's web app refuses a .txt upload but takes an .html one).
# No AI model involved.
gamify/index.html: specs/gamify.md specs/grid.md specs/orders.txt $(SPEC) bin/gamify-html.py
	mkdir -p gamify
	python3 bin/gamify-html.py specs/gamify.md specs/grid.md specs/orders.txt $(SPEC) > gamify/index.html.tmp
	mv gamify/index.html.tmp gamify/index.html

# The prompt pages: the prompt.txt text (a game's short prompt flowing, as on Build It and the Catalog), in a box with a copy button (bin/txt-html.py). No AI model.
prompt/index.html: prompt.txt bin/txt-html.py
	mkdir -p prompt
	python3 bin/txt-html.py prompt.txt > prompt/index.html.tmp
	mv prompt/index.html.tmp prompt/index.html

$(filter-out prompt/index.html,$(PROMPT_PAGES)): %/prompt/index.html: %/prompt.txt bin/txt-html.py
	mkdir -p $(@D)
	python3 bin/txt-html.py $< > $@.tmp
	mv $@.tmp $@

# https://multiply.by/android/: the Android app notes, ANDROID.md rendered as a page. No AI model.
android/index.html: docs/ANDROID.md bin/md-html.py
	mkdir -p android
	python3 bin/md-html.py docs/ANDROID.md > android/index.html.tmp
	mv android/index.html.tmp android/index.html

# https://multiply.by/amazon/: the Amazon Appstore notes, AMAZON.md rendered as a page. No AI model.
amazon/index.html: docs/AMAZON.md bin/md-html.py
	mkdir -p amazon
	python3 bin/md-html.py docs/AMAZON.md > amazon/index.html.tmp
	mv amazon/index.html.tmp amazon/index.html

# https://multiply.by/f-droid/: the F-Droid notes, F-DROID.md rendered as a page. No AI model.
f-droid/index.html: docs/F-DROID.md bin/md-html.py
	mkdir -p f-droid
	python3 bin/md-html.py docs/F-DROID.md > f-droid/index.html.tmp
	mv f-droid/index.html.tmp f-droid/index.html

# https://multiply.by/ios/: the iPhone and iPad app notes, IOS.md rendered as a page. No AI model.
ios/index.html: docs/IOS.md bin/md-html.py
	mkdir -p ios
	python3 bin/md-html.py docs/IOS.md > ios/index.html.tmp
	mv ios/index.html.tmp ios/index.html

# https://multiply.by/video/: the promo video's notes and script, VIDEO.md rendered as a page. No AI
# model. The video itself is made by bin/make-video.py (docs/VIDEO.md), not by make.
# The video's script: the Google Doc, read on every make into docs/video-script.csv (rewritten
# only when the Doc changed; without the network the old one is kept), and from that CSV the
# Script table at the top of the page (not in VIDEO.md itself). bin/make-video.py reads the same CSV.
docs/video-script.csv: FORCE
	python3 bin/video-script.py --fetch $@

video/index.html: docs/VIDEO.md docs/video-script.csv bin/video-script.py bin/md-html.py
	mkdir -p video build
	python3 bin/video-pin.py
	python3 bin/video-script.py --page docs/VIDEO.md build/video-page.md
	python3 bin/md-html.py --no-source build/video-page.md > video/index.html.tmp
	mv video/index.html.tmp video/index.html

# https://multiply.by/video/security/: what the AI models answered about /video and its tools
# (security/check.py's `video` check, kept in security/results.json; `make check ONLY=video` in
# security/ asks them again and remakes this page). No AI model. Linked from VIDEO.md's Security
# section. Without results.json (a fresh clone) the page says the check has not been run.
video/security/index.html: $(wildcard security/results.json) security/video-page.py bin/md-html.py
	mkdir -p video/security build
	python3 security/video-page.py security/results.json build/video-security.md
	python3 bin/md-html.py --no-source build/video-security.md > $@.tmp
	mv $@.tmp $@

# The same notes as a .txt download, for a visitor to edit before giving it to an agent ("Make your
# own video" in VIDEO.md): a downloaded .md opens in a reader that cannot edit it.
video/VIDEO.txt: docs/VIDEO.md
	mkdir -p video
	cp docs/VIDEO.md $@

# The iOS app icon (tracked in git): the Android app's icon.svg at 1024 x 1024 with no
# transparency (App Store rule). `make ios-icon` after changing the icon's design.
IOS_ICON = ios/Assets.xcassets/AppIcon.appiconset/icon-1024.png
ios-icon: $(IOS_ICON)
$(IOS_ICON): android/icon.svg bin/render-svg.py
	python3 bin/render-svg.py android/icon.svg $@.tmp.png 1024
	python3 -c "from PIL import Image; i = Image.open('$@.tmp.png').convert('RGBA'); \
	  b = Image.new('RGB', i.size, (5, 8, 5)); b.paste(i, mask=i.split()[3]); b.save('$@')"
	rm -f $@.tmp.png
.PHONY: ios-icon

# The Play store screenshots (android/assets/phone/, tablet-7/, tablet-10/), retaken when a page
# they show changes. store-assets.py photographs the LIVE site (not serve-local: Build It fetches
# each game's prompt.txt and build.txt from https://multiply.by/, which a page served from another
# address may not read), so this runs after the page is published (as every build here is).
# Needs Playwright with Chromium; about two minutes.
$(STORE_SHOTS): about/index.html build-it/index.html index.html android/store-assets.py
	cd android && python3 store-assets.py --only phone,tablet

# https://multiply.by/chat-gpt-local.html: how Claude Code on the owner's desktop (with Claude in
# Chrome) builds the ChatGPT games (trains, planes, planets, building, evolution), chat-gpt-local.md
# rendered as a page. No AI model.
chat-gpt-local.html: docs/chat-gpt-local.md bin/md-html.py
	python3 bin/md-html.py docs/chat-gpt-local.md > chat-gpt-local.html.tmp
	mv chat-gpt-local.html.tmp chat-gpt-local.html

# https://multiply.by/privacy/mobile-app/: the app's privacy policy (the Play listing links to it),
# PRIVACY.md rendered as a page. No AI model.
privacy/mobile-app/index.html: docs/PRIVACY.md bin/md-html.py
	mkdir -p privacy/mobile-app
	python3 bin/md-html.py docs/PRIVACY.md > privacy/mobile-app/index.html.tmp
	mv privacy/mobile-app/index.html.tmp privacy/mobile-app/index.html

# https://multiply.by/privacy/website/: the website's own privacy policy (footer link), PRIVACY-WEBSITE.md
privacy/website/index.html: docs/PRIVACY-WEBSITE.md bin/md-html.py
	mkdir -p privacy/website
	python3 bin/md-html.py docs/PRIVACY-WEBSITE.md > privacy/website/index.html.tmp
	mv privacy/website/index.html.tmp privacy/website/index.html

# The plain game page, built from base/prompt.txt (no head tags) by the model named in the
# file "model" (carbon, fable, ...; see bin/run-model).
build/index.html: $(SPEC) specs/model bin/run-model grid/prompt/index.html specs/grid.md specs/orders.txt
	mkdir -p build
	$(PY) bin/run-model --fetch $(SPEC) build/index.html specs/model
	python3 bin/frame-check.py build/index.html || echo 'note: the code of the site frame differs from layout.txt (not a failure since 2026-12-07; page-check.py tests what the frame does)'

# THE FRONT PAGE (https://multiply.by/): the game board, where a child picks a game.
# Its complete prompt, prompt.txt (generated; SOURCE opens it as /prompt/): home.txt with the
# site's layout.txt and footer.txt put in at its "#include" lines.
prompt.txt: specs/home.txt specs/layout.txt specs/footer.txt bin/assemble-spec
	bin/assemble-spec specs/home.txt > prompt.txt.tmp
	mv prompt.txt.tmp prompt.txt

# https://multiply.by/grid/prompt/: grid.md (the games grid: finish screens and the games page)
# rendered as a page (bin/md-html.py). No AI model.
grid/prompt/index.html: specs/grid.md bin/md-html.py
	mkdir -p grid/prompt
	python3 bin/md-html.py specs/grid.md > grid/prompt/index.html.tmp
	mv grid/prompt/index.html.tmp grid/prompt/index.html

# bin/run-model --fetch sends prompt.txt with the full text of its "Use" lines (grid.md, orders.txt), as a
# chat's fetch would, to the model named in home-model. build/home/ so that its build.txt does not
# overwrite the base game's build/build.txt.
build/home/index.html: prompt.txt specs/grid.md grid/prompt/index.html specs/orders.txt specs/home-model bin/run-model
	mkdir -p build/home
	$(PY) bin/run-model --any-model --fetch prompt.txt build/home/index.html specs/home-model
	python3 bin/frame-check.py build/home/index.html || echo 'note: the code of the site frame differs from layout.txt (not a failure since 2026-12-07; page-check.py tests what the frame does)'

# Icons, link preview picture and the web app's files (sw.js, pwa.js, manifest), copied verbatim
# from head.txt.
$(FILES) &: $(HEAD) bin/extract-files.py
	python3 bin/extract-files.py $(HEAD) . $(FILES)

build/head.html: $(HEAD) bin/extract-files.py
	python3 bin/extract-files.py $(HEAD) build head.html

# The web app's head tags (manifest, app icon, pwa.js), which build-it/Makefile puts into Build It.
build/pwa-head.html: $(HEAD) bin/extract-files.py
	python3 bin/extract-files.py $(HEAD) build pwa-head.html

# Every served file is written under a temporary name and renamed into place,
# so a visitor never gets a half-written page.

# The served pages: the plain page with the head tags (icons, link previews) inserted before </head>.
base/index.html: build/index.html build/head.html bin/check-scripts.py
	test "$$(grep -c "</head>" build/index.html)" = 1
	sed "/<\/head>/e cat build/head.html" build/index.html > base/index.html.tmp
	python3 bin/check-scripts.py base/index.html.tmp
	mv base/index.html.tmp base/index.html

index.html: build/home/index.html build/head.html bin/check-scripts.py
	test "$$(grep -c "</head>" build/home/index.html)" = 1
	sed "/<\/head>/e cat build/head.html" build/home/index.html > index.html.tmp
	python3 bin/check-scripts.py index.html.tmp
	mv index.html.tmp index.html

# App icons, rendered from icon.svg with Chromium (bin/render-svg.py).
$(filter icon-%,$(ICONS)): icon-%.png: icon.svg bin/render-svg.py
	python3 bin/render-svg.py icon.svg $@.tmp.png $*
	mv $@.tmp.png $@

# The web app's icons: the orange X (the Android app's icon until 2026-12-18) with a "PWA" badge
# (head.txt), rendered with Chromium by bin/render-svg.py.
pwa-icon-192.png pwa-icon-512.png: pwa-icon-%.png: pwa-icon.svg bin/render-svg.py
	python3 bin/render-svg.py pwa-icon.svg $@.tmp.png $*
	mv $@.tmp.png $@

pwa-icon-maskable-512.png: pwa-icon-maskable.svg bin/render-svg.py
	python3 bin/render-svg.py pwa-icon-maskable.svg $@.tmp.png 512
	mv $@.tmp.png $@

# Link preview picture (Open Graph), rendered from og-image.svg.
og-image.png: og-image.svg bin/render-svg.py
	python3 bin/render-svg.py og-image.svg og-image.tmp.png
	mv og-image.tmp.png og-image.png

# sitemap.xml for search engines (robots.txt points to it): the public pages, each dated by its
# index.html. Remade on every make (it takes a moment); it never depends on a page's date (only
# order-only, so that a fresh clone's pages are there first), so making it never rebuilds a page.
# Pages are listed in bin/make-sitemap.py.
sitemap.xml: | base/index.html index.html $(GAME_PAGES) about/index.html build-it/index.html catalog/index.html security/index.html reviews/index.html
	python3 bin/make-sitemap.py > sitemap.xml.tmp
	mv sitemap.xml.tmp sitemap.xml

.PHONY: all sitemap.xml

# DEPLOY (on the multiply.by server, only when the owner asks): copy the clone test's build from
# its VM (docs/clone-test.md, https://test.multiply.by) over this folder, the live site: every
# generated file and each game's build.txt, the ChatGPT games included. It refuses a failed build
# or one of another commit, and keeps the files it replaces in build/deploy-backup-TIME.tar.gz.
# `make deploy TEST_VM=name` for another VM.
deploy:
	TEST_VM=$(or $(TEST_VM),multiply-test) bin/deploy-from-test
.PHONY: deploy

FORCE:
.PHONY: FORCE
