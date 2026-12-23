# Build tools

The scripts `make` runs to build the site. Each finds the site folder as the one above `bin/`.

- `mk-gamify`: builds a game from its folder's prompt (`cd dino && ../bin/mk-gamify`).
- `run-model`: builds the base game and the front page with an AI model.
- `assemble-spec`: puts the shared frame (`#include` lines) into a page's spec.
- `check-scripts.py`: checks a built page's scripts before it goes live; `frame-check.py` notes how
  far its site frame's code differs from layout.txt (not a failure since 2026-12-07).
- `play-test.py`: plays a game to its finish screen in a headless browser.
- `page-check.py`: the acceptance checks (the site frame by what it does, layout, answers,
  storage, the games grid, the game board), moved out of the specs on 2026-12-06; `--chatgpt`
  is the lighter check for games whose model is gpt.
- `gamify-html.py`, `md-html.py`, `txt-html.py`: make the /gamify/, notes and prompt pages.
- `video-script.py`: the promo video's script, a Google Doc's table, into docs/video-script.csv, and
  that into the Script table at the top of the /video/ page (not in docs/VIDEO.md).
- `make-video.py`, `video_lib.py`: make the promo video (docs/VIDEO.md): stage 1, each scene's image
  from one model call; stage 2, the voice and the finished files in video/.
- `video-pin.py`: docs/VIDEO.md tells an agent to download the video tools from GitHub at one
  commit; this notes when that commit is out of date (`--update` after committing and pushing a
  tool).
- `render-svg.py`, `extract-files.py`, `make-sitemap.py`: icons, the web app's files, the sitemap.
- `deploy-from-test` (`make deploy`): copies the clone test's build from its VM over the live
  site (docs/clone-test.md, step 6).
- `check-tools`, `install-tools`, `tools.mk`: check for and install what the build needs.
- `build_python.py`: the scripts above import it first. When the Python running a script lacks the
  build's packages (a shell without the venv on PATH), it starts the script again with the venv's
  python3 (`~/.local/share/multiply.by/venv`, which install-tools makes), so the commands in the
  main README work from any shell.
- `serve-local`, `mk-custom`, `reformat-spec.py`: a local server, the older custom-game builder, spec line wrapping.
