# Build it yourself

The Build It page, https://multiply.by/build-it/: each game's prompt, model and build time, so anyone can build the games themselves.

- `page.txt`: its spec.
- `Makefile`: `make` here takes the game pictures and builds the page with an AI model; its `GAMES` line is the list of games the whole site builds.
- `shots.py`, `thumbs.py`, `game-svg.py`: the screenshots, the game icons and thumbnails, and the animated Dinosaurs picture.
