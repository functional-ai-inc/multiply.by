# How it's made

The How It's Made page, https://multiply.by/how-its-made/: each game's prompt, model and build time, so anyone can see how the games were made.

- `page.txt`: its spec.
- `Makefile`: `make` here takes the game pictures and builds the page with an AI model; its `GAMES` line is the list of games the whole site builds.
- `shots.py`, `thumbs.py`, `game-svg.py`: the screenshots, the game icons and thumbnails, and the animated Dinosaurs picture. Test's icon is made from its hand-made thumbnail (the game has no picture of its own).
