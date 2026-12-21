# The page is written under a temporary name and renamed into place,
# so a visitor never gets a half-written page.

# PY, the Python for the model calls, and the build's Python on PATH: ../bin/tools.mk.
# run-claude.py calls the model with whichever API key there is (OpenRouter, Anthropic, OpenAI or
# Google; see mk-gamify); with MK_DIRECT=1, the Anthropic API with ~/.anthropic_key.
include ../bin/tools.mk

index.html: prompt.txt ../bin/check-scripts.py
	ANTHROPIC_API_KEY="$$(cat $$HOME/.anthropic_key 2>/dev/null)" $(PY) ../about/run-claude.py prompt.txt index.html.tmp
	python3 ../bin/check-scripts.py index.html.tmp
	python3 ../bin/frame-check.py index.html.tmp || echo 'note: the code of the site frame differs from layout.txt (not a failure since 2026-12-07; page-check.py tests what the frame does)'
	mv index.html.tmp index.html

# The page's complete build instructions (the file SOURCE links to): page.txt with the
# site's shared layout.txt put in at its "#include layout.txt" line.
prompt.txt: page.txt ../specs/layout.txt ../specs/footer.txt ../bin/assemble-spec
	../bin/assemble-spec page.txt > prompt.txt.tmp
	mv prompt.txt.tmp prompt.txt

