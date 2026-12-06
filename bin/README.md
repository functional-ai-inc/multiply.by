# Build tools

The scripts `make` runs to build the site. Each finds the site folder as the one above `bin/`.

- `mk-gamify`: builds a game from its folder's prompt (`cd dino && ../bin/mk-gamify`).
- `run-model`: builds the base game and the front page with an AI model.
- `assemble-spec`: puts the shared frame (`#include` lines) into a page's spec.
- `check-scripts.py`, `frame-check.py`: check a built page before it goes live.
- `play-test.py`: plays a game to its finish screen in a headless browser.
- `gamify-html.py`, `md-html.py`, `txt-html.py`: make the /gamify/, notes and prompt pages.
- `render-svg.py`, `extract-files.py`, `make-sitemap.py`: icons, the web app's files, the sitemap.
- `check-tools`, `install-tools`, `tools.mk`: check for and install what the build needs.
- `serve-local`, `mk-custom`, `reformat-spec.py`: a local server, the older custom-game builder, spec line wrapping.
