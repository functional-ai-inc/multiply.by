# The Security page (index.html, https://multiply.by/security/): what three AI models answer when
# asked whether https://multiply.by/gamify, the prompt behind every game, holds anything malicious.
# The page is built by an AI model from page.txt; the answers are in results.json, written by
# check.py (no page model) and read by the page each time it opens.
# Every file is written under a temporary name and renamed into place,
# so a visitor never gets a half-written page.

# PY, the Python for the model calls, and the build's Python on PATH: ../bin/tools.mk.
# run-claude.py calls the model with whichever API key there is (see mk-gamify).
include ../bin/tools.mk

index.html: prompt.txt ../bin/check-scripts.py
	ANTHROPIC_API_KEY="$$(cat $$HOME/.anthropic_key 2>/dev/null)" $(PY) ../about/run-claude.py prompt.txt index.html.tmp
	python3 ../bin/check-scripts.py index.html.tmp
	python3 ../bin/frame-check.py index.html.tmp || echo 'note: the code of the site frame differs from layout.txt (not a failure since 2026-12-07; page-check.py tests what the frame does)'
	mv index.html.tmp index.html

# The page's complete build instructions (the file SOURCE links to): page.txt with the
# site's shared layout.txt and footer.txt put in at its "#include" lines.
prompt.txt: page.txt ../specs/layout.txt ../specs/footer.txt ../bin/assemble-spec
	../bin/assemble-spec page.txt > prompt.txt.tmp
	mv prompt.txt.tmp prompt.txt

# Ask the models again about both pages, /gamify and /video (about $3.20; needs an OpenRouter key):
# only by hand, `make check`, after a page changes. The page shows the new answers at once, with no
# rebuild. `make check ONLY=video` checks only that page (about $1.30, with the Python tools it
# references; `gamify` about $1.90) and `make check ONLY='"Gemini 4 Carbon"'` asks only that
# model; what is not asked again is kept. /video's answers are shown at /video/security/, remade here.
check:
	$(PY) check.py results.json $(ONLY)
	$(MAKE) -C .. video/security/index.html

.PHONY: check
