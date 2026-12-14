# Catalog

The Catalog page, https://multiply.by/catalog/: the end of every game in one place. For each game, its own block of facts ("Plane Facts", "Why Dots?", ...) as its finish screen shows it, and the prompt and model that made it.

- `page.txt`: its spec.
- `Makefile`: `make` here copies each game's finish screen and builds the page with an AI model.
- `prompt-extract.py`: writes `GAME-prompt.json` (generated) for each card's prompt box: the game's whole prompt less the lines every prompt has (the deliverable, the /gamify link, the question format, "On the finish screen, at the bottom of the page") and the parts `cuts.txt` names, and the model that built it.
- `cuts.txt`: for each game, the paragraphs of its prompt about play, sounds and rewards, left out of the box. Edit it by hand.
- `extract.py`: copies a game's finish screen into `GAME.html` (generated), which the page shows in an `<iframe>`. A copy is retaken when its game is rebuilt. Each picture card in a copy (one robot, one plane, ...) is numbered: `/catalog/#robot-3` opens the page at the third robot, and the video's `scroll_to` finds `#robot-3` too.
