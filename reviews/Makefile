# The Reviews page (index.html, https://multiply.by/reviews/): what an AI model answers when asked to
# review https://multiply.by/gamify, the prompt behind every game, with the games it produces, and to
# review the site. Made
# like the Security page: the page is built by an AI model from page.txt; the answers are in
# results.json, written by review.py (no page model) and read by the page each time it opens.
# Every file is written under a temporary name and renamed into place.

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

# Ask the model again (needs an OpenRouter key; README.md has the cost): only by hand, `make review`.
# The page shows the new answers at once, with no rebuild. `make review ONLY=site` (or `gamify`) asks
# only that prompt and keeps the other's answers.
review:
	$(PY) review.py results.json $(ONLY)

.PHONY: review
