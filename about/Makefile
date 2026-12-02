# The page is written under a temporary name and renamed into place,
# so a visitor never gets a half-written page.

# The Python with the anthropic and openai packages (python3.10 here; python3 elsewhere).
# run-claude.py calls the model with whichever API key there is (OpenRouter, Anthropic, OpenAI or
# Google; see mk-gamify); with MK_DIRECT=1, the Anthropic API with ~/.anthropic_key.
PY ?= $(if $(shell command -v python3.10),python3.10,python3)

index.html: prompt.txt ../check-scripts.py
	ANTHROPIC_API_KEY="$$(cat $$HOME/.anthropic_key 2>/dev/null)" $(PY) run-claude.py prompt.txt index.html.tmp
	python3 ../check-scripts.py index.html.tmp
	python3 ../frame-check.py index.html.tmp
	mv index.html.tmp index.html

# The page's complete build instructions (the file SOURCE links to): about.txt with the
# site's shared layout.txt put in at its "#include layout.txt" line.
prompt.txt: about.txt ../layout.txt ../footer.txt ../assemble-spec
	../assemble-spec about.txt > prompt.txt.tmp
	mv prompt.txt.tmp prompt.txt

