# grid: the games grid of Multiply.by

A grid of the site's games, one tile per game, for a child to pick the next game to play. It is
used in two places, described at the end:

- the **finish screen** of every game (under the stage pictures): every game as a small picture
  alone (no names), 4 columns on phones and 6 on wider screens;
- the **games page**, the site's front page, the game board (https://multiply.by/): every game,
  with big pictures (the icons).

Build the grid exactly as this file describes. The page that uses it says which of the two it is.

## The tile

- The whole tile is ONE link to the game: `<a class="game-tile" href="GAME ADDRESS">`, no
  underline, no other links or buttons inside it.
- White, a 1px #e5e7eb border, 12px rounded corners, a soft shadow (`0 1px 3px
  rgba(0,0,0,0.1)`), `padding: 6px`, a flex column with `gap: 6px`. On hover and focus it lifts
  slightly (`transform: translateY(-2px)`, a stronger shadow, 0.15s; none when the user prefers
  reduced motion), and it has a clear focus outline for the keyboard.
- Inside, from top to bottom:
  1. NAME (on the games page; on the finish screen a tile has NO text, see there): the game's
     SHORT NAME from the games list below, exactly as written, centered, bold, #111827,
     `line-height: 1.25`, one line (`white-space: nowrap; overflow: hidden; text-overflow:
     ellipsis`). It is the tile's ONLY text: no second label ("Open game", "Play", "Go"), and no
     text over or inside the picture.
  2. PICTURE: an `<img>` with `alt=""` (the name is already the tile's text, or on the finish
     screen its link's `aria-label`), `display: block;
     width: 100%; height: auto; aspect-ratio: 5 / 4; object-fit: cover;`, 8px rounded corners.
     Which picture (thumbnail or icon) depends on where the grid is used, see below. Both
     are 5:4. CRITICAL: the picture FILLS its 5:4 box edge to edge, as wide as the tile: no fixed
     height on the `<img>` or on a box around it (CRITICAL: `height: auto` in the CSS, or the
     `height` attribute below makes the box that many pixels tall, a narrow portrait strip that
     cuts off both sides of the picture), never `object-fit: contain`, and no band of
     the tile's or a box's background above, below or beside the picture. The image keeps its 5:4 space while it loads; if it fails to load (offline, for
     example) it is hidden (`onerror` sets its `visibility: hidden`), and the tile and its name
     stay. Its `src` is the FULL address from the list below (https://multiply.by/...), so it
     loads also in a page opened from a downloaded file. Every tile has its picture: NEVER put
     emoji, symbols, drawings or text-only links in place of the pictures.
     PICTURES THAT DO NOT LOAD WHERE YOU TEST (CRITICAL): a chatbot's preview, a sandbox or a
     test browser without internet may block https://multiply.by, so the pictures stay blank
     there. That is expected: they load on the site and in a downloaded file opened in a
     browser. Build the tiles exactly as described anyway, and never change them because a
     picture did not load: no name, placeholder or colored box in the picture's place, no added
     label, no emoji, no embedded copy.
- The names are written into the page from the games list below (with `textContent` when the
  script makes the tiles): the page reads nothing from the games (no fetch). The pictures are the
  only files the grid loads.
- LAST GAME: a tap on a tile (a `click` listener on each tile; the link opens the game as usual)
  saves the game's KEY in localStorage under `multiply_last_game` (in try/catch: if storage fails,
  the link still opens the game).

## The games

| Short name     | Key       | Storage name         | Game address                   | Thumbnail (200 x 160)                                  | Icon (412 x 330)                                 |
|----------------|-----------|----------------------|--------------------------------|--------------------------------------------------------|--------------------------------------------------|
| Monster        | monster   | friendly-monster     | https://multiply.by/monster/   | https://multiply.by/thumbnails/monster-thumbnail.png   | https://multiply.by/build-it/monster-icon.webp   |
| Trains         | trains    | multiply-express     | https://multiply.by/trains/    | https://multiply.by/thumbnails/trains-thumbnail.png    | https://multiply.by/build-it/trains-icon.webp    |
| Dinosaurs      | dino      | dino                 | https://multiply.by/dino/      | https://multiply.by/thumbnails/dino-thumbnail.png      | https://multiply.by/build-it/dino.svg            |
| Robot Workshop | robot     | robot                | https://multiply.by/robot/     | https://multiply.by/thumbnails/robot-thumbnail.png     | https://multiply.by/build-it/robot-icon.webp     |
| Planes         | planes    | flight-history       | https://multiply.by/planes/    | https://multiply.by/thumbnails/planes-thumbnail.png    | https://multiply.by/build-it/planes-icon.webp    |
| Reward         | reward    | certificate          | https://multiply.by/reward/    | https://multiply.by/thumbnails/reward-thumbnail.png    | https://multiply.by/build-it/reward-icon.webp    |
| Chinese        | chinese   | wall                 | https://multiply.by/chinese/   | https://multiply.by/thumbnails/chinese-thumbnail.png   | https://multiply.by/build-it/chinese-icon.webp   |
| Block Craft    | blocks    | blockcraft           | https://multiply.by/blocks/    | https://multiply.by/thumbnails/blocks-thumbnail.png    | https://multiply.by/build-it/blocks-icon.webp    |
| Evolution      | evolution | evolution-missing-factor | https://multiply.by/evolution/ | https://multiply.by/thumbnails/evolution-thumbnail.png | https://multiply.by/build-it/evolution-icon.webp |
| Test           | test      | test                 | https://multiply.by/test/      | https://multiply.by/thumbnails/test-thumbnail.png      | https://multiply.by/build-it/test-icon.webp      |
| Dot Array      | dots      | dots                 | https://multiply.by/dots/      | https://multiply.by/thumbnails/dots-thumbnail.png      | https://multiply.by/build-it/dots-icon.webp      |
| Base Game      | base      | Multiply             | https://multiply.by/base/      | https://multiply.by/thumbnails/base-thumbnail.png      | https://multiply.by/build-it/base-icon.webp      |

COPY THE ADDRESSES WHOLE (CRITICAL): every tile's link and picture are the Game address and
the Thumbnail or Icon of its row, copied character for character. Never build an address from a
name or a key you made up: the Trains game is `trains`, the Planes game `planes` (plural), and
`/train/`, `/plane/` or any other spelling is a page that does not exist. If the script makes the
tiles from a list, the list holds the full addresses from the table.

Twelve games. The ICON is the thumbnail's picture, big: the game's main picture alone (the
mascot, locomotive, plane, ...), with no question, no progress bar, no answers. The Dinosaurs icon
is the game's own ANIMATED T. rex (an SVG file, 5:4 like the others); it goes in the same `<img>`
and moves by itself, no script needed. The other icons are still pictures (Base Game, with no
picture of its own, has its question card). Base Game is the plain game all the others are built
from. The STORAGE NAME is the
game's `CONFIG.GAME`: it saves its best score (in the 2 to 9 mode) in localStorage under
`'openlang_Math_' + STORAGE NAME + '_best_score'`, for example `openlang_Math_dots_best_score`.

## On the finish screen of a game

- Near the END of the finish screen, after everything already on it (the stage pictures, the
  results line, a practice button ("Practice hard ones", in a gamified game "Practice your
  mistakes") if the game has one, and the lines under them): the grid, with NO heading or label
  over it (no "Games", no "More games", no "Play another game", no "Pick a game": the pictures
  speak for themselves), and after it NO "More games" link (the grid already shows every game).
  The only thing that may follow the grid is the game's own block, when the game's prompt asks for
  one at the bottom of the page (e.g. "Plane Facts"; THE GAME'S OWN BLOCK in gamify.md): it MUST
  then be there, after the grid.
  The same after "Practice done!".
- TILES: ALL TWELVE games of the list, THIS game included, as PICTURES ONLY: no name, label,
  score or any other text on a tile (the pictures speak for themselves; the game board and Build
  It show the names). The picture is the game's address in the THUMBNAIL column of the
  list (under `https://multiply.by/thumbnails/`), never the Icon column (under
  `https://multiply.by/build-it/`: the game board's big pictures). Each tile is the link with
  its thumbnail and nothing else:
  `<a class="game-tile" href="GAME ADDRESS" aria-label="SHORT NAME" title="SHORT NAME"><img
  src="THUMBNAIL" alt="" width="200" height="160" loading="lazy"></a>` (the name is for screen
  readers and the mouse's tooltip only). The tile: no padding, `overflow: hidden`, 8px rounded
  corners, a 1px #e5e7eb border, the soft shadow and the hover lift above; the picture fills it
  (5:4, PICTURE above).
- THIS GAME'S TILE (the one whose address is this page's address, compared by
  `location.pathname`): a 2px #2563eb outline (`outline-offset: 1px`) and, on the top right
  corner of its picture, a small REPLAY BADGE: a 20px #16a34a circle with a white circular arrow,
  inline SVG (never an emoji or a text character). Its `aria-label` and `title` are "Play again",
  and a tap on it starts this game over with the game's own start-over code (START OVER in the
  base build instructions: the game has no separate Play Again button). On the "Your score so
  far" screen (opened with the "Game details" button at the end of the game's How to Play:
  PAUSE in the base build instructions) they are "Keep playing" instead, with the same badge, and a tap continues the
  game where it stopped (`keepPlaying()`), never starts it over. On a page that is none of them,
  such as a game built elsewhere, all twelve with no badge and no outline.
- ORDER: the order of ORDERS (https://multiply.by/specs/orders.txt), never shuffled; this game's
  tile stays where the order puts it.
- COLUMNS (pure CSS, no script): `<nav class="games-grid" aria-label="Games">` with `display: grid;
  grid-template-columns: repeat(4, 1fr); gap: 8px;`: 4 columns in 3 rows on phones (tiles about
  75px wide at 360px), and 6 columns in 2 rows from 640px (`@media (min-width: 640px)`), at most
  720px wide and centered. It never scrolls sideways and is never wider than the panel.
- The finish screen is OPAQUE (a solid background, e.g. white): nothing of the game shows
  through it, at any size.
- The finish screen may now be taller than the screen: it scrolls inside itself
  (`overflow-y: auto; max-height: 100%`, `overscroll-behavior: contain`), the page behind it
  still never scrolls. The panel opens scrolled to its top (its heading and the stage pictures).
- The thumbnails are the only files the game loads from the server, and only when the finish screen
  opens (`loading="lazy"`); the game itself still needs nothing from the server.

## On the games page

- TILES: all twelve games, in the order of ORDERS (https://multiply.by/specs/orders.txt), in two
  groups, each its own grid with the same columns, gaps and tiles:
  1. THE GAMES: every game except Base Game and Test, `<nav class="games-grid"
     aria-label="Games">`, with no heading of its own.
  2. FOR BUILDERS: Base Game and Test, the plain game and the trial game, which are there for people
     who build their own: 24px below the games, the heading `<h2>For builders</h2>` (1rem, bold,
     muted gray #6b7280, left-aligned with the grid, 8px above its tiles), then `<nav
     class="games-grid" aria-label="For builders">`. The tiles are the same size and work the same
     as the others.
- SCORE LINE: under the picture, ONE line with the game's best score and the current game's
  mistakes, centered, `white-space: nowrap; overflow: hidden; text-overflow: ellipsis`, 0.7rem on
  phones (narrower than 640px), 0.8rem on tablets (640px to 1023px), 0.9rem on laptops and wider:
  "Best: 990 · Mistakes: 3". It is two spans with " · "
  between them (#9ca3af), each set with `textContent`, read when the page opens with the page's
  safe storage, in try/catch:
  - BEST: "Best: 990" (bold, #15803d), from the game's best score key (see STORAGE NAME above).
    A game with no best score yet (no game finished: the key is missing or not a number) shows,
    in its place, "Correct: N" (#6b7280, normal weight; never "Best: –"): N is the number of
    questions answered right in the saved progress, the length of its `learnedIds` array (0 if
    it is not an array).
  - MISTAKES: "Mistakes: 3" (#6b7280), the `mistakes` field of the game's saved progress,
    `'openlang_Math_' + STORAGE NAME + '_progress'` (JSON, `JSON.parse` in try/catch): the game
    being played, or the last one finished (starting over clears it). No saved progress, or
    `mistakes` not a number: "Mistakes: 0".
  NOT PLAYED: a game with neither a best score nor saved progress (both keys missing or not
  usable) leaves the line EMPTY: no text at all (no "No results", no dash, no " · "). Every tile
  has the line, empty or not, at the same height (`min-height` of one line), so the tiles stay
  the same height.
- PICTURES: the icons, `<img src="ICON" alt="" width="412" height="330">` (the game's main picture
  alone, the thumbnail's picture made big: no question, no progress bar). The first four tiles'
  pictures, on the screen when the page opens, have no `loading` attribute, so they load at once;
  all the others have `loading="lazy"`.
  Names 1.05rem (1.2rem on laptops).
- COLUMNS: CSS grid with 12px gaps and 12px of space at the sides: two columns on phones
  (narrower than 640px), three on tablets (640px to 1023px), four on laptops and wider
  (`@media (min-width: 1024px)`).
