# grid: the games grid of Multiply.by

A grid of the site's games, one tile per game, for a child to pick the next game to play. It is
used in two places, described at the end:

- the **finish screen** of every game (under the stage pictures): every game, with small
  pictures, in ONE ROW that scrolls sideways (the games strip);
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
  1. NAME: the game's SHORT NAME from the games list below, exactly as written (on the
     finish screen, this game's tile says "Play again" instead), centered, bold, #111827, `line-height: 1.25`,
     one line (`white-space: nowrap; overflow: hidden; text-overflow: ellipsis`).
  2. PICTURE: an `<img>` with `alt=""` (the name is already the tile's text), `display: block;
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
- The names are written into the page from the games list below (with `textContent` when the
  script makes the tiles): the page reads nothing from the games (no fetch). The pictures are the
  only files the grid loads.
- LAST GAME: a tap on a tile (a `click` listener on each tile; the link opens the game as usual)
  saves the game's KEY in localStorage under `multiply_last_game` (in try/catch: if storage fails,
  the link still opens the game).

## The games

| Short name     | Key       | Storage name         | Game address                   | Thumbnail (200 x 160)                                  | Icon (412 x 330)                                 |
|----------------|-----------|----------------------|--------------------------------|--------------------------------------------------------|--------------------------------------------------|
| Monster        | monster   | monster              | https://multiply.by/monster/   | https://multiply.by/thumbnails/monster-thumbnail.png   | https://multiply.by/build-it/monster-icon.webp   |
| Trains         | trains    | multiply-express     | https://multiply.by/trains/    | https://multiply.by/thumbnails/trains-thumbnail.png    | https://multiply.by/build-it/trains-icon.webp    |
| Dinosaurs      | dino      | dino                 | https://multiply.by/dino/      | https://multiply.by/thumbnails/dino-thumbnail.png      | https://multiply.by/build-it/dino.svg            |
| Robot Workshop | robot     | robot                | https://multiply.by/robot/     | https://multiply.by/thumbnails/robot-thumbnail.png     | https://multiply.by/build-it/robot-icon.webp     |
| Planes         | planes    | flight               | https://multiply.by/planes/    | https://multiply.by/thumbnails/planes-thumbnail.png    | https://multiply.by/build-it/planes-icon.webp    |
| Planets        | planets   | starhop              | https://multiply.by/planets/   | https://multiply.by/thumbnails/planets-thumbnail.png   | https://multiply.by/build-it/planets-icon.webp   |
| Chinese        | chinese   | wall                 | https://multiply.by/chinese/   | https://multiply.by/thumbnails/chinese-thumbnail.png   | https://multiply.by/build-it/chinese-icon.webp   |
| Block Craft    | blocks    | blockcraft           | https://multiply.by/blocks/    | https://multiply.by/thumbnails/blocks-thumbnail.png    | https://multiply.by/build-it/blocks-icon.webp    |
| Evolution      | evolution | evolution            | https://multiply.by/evolution/ | https://multiply.by/thumbnails/evolution-thumbnail.png | https://multiply.by/build-it/evolution-icon.webp |
| Test           | test      | test                 | https://multiply.by/test/      | https://multiply.by/thumbnails/test-thumbnail.png      | https://multiply.by/build-it/test-icon.webp      |
| Dot Array      | dots      | dots                 | https://multiply.by/dots/      | https://multiply.by/thumbnails/dots-thumbnail.png      | https://multiply.by/build-it/dots-icon.webp      |
| Base Game      | base      | Multiply             | https://multiply.by/base/      | https://multiply.by/thumbnails/base-thumbnail.png      | https://multiply.by/build-it/base-icon.webp      |

Twelve games. The ICON is the thumbnail's picture, big: the game's main picture alone (the
mascot, locomotive, plane, ...), with no question, no progress bar, no answers. The Dinosaurs icon
is the game's own ANIMATED T. rex (an SVG file, 5:4 like the others); it goes in the same `<img>`
and moves by itself, no script needed. The other icons are still pictures (Base Game, with no
picture of its own, has its question card). Base Game is the plain game all the others are built
from. The STORAGE NAME is the
game's `CONFIG.GAME`: it saves its best score (in the 2 to 9 mode) in localStorage under
`'openlang_Math_' + STORAGE NAME + '_best_score'`, for example `openlang_Math_dots_best_score`.

## On the finish screen of a game

- At the END of the finish screen, after everything already on it (the stage pictures, the
  results line, a practice button ("Practice hard ones", in a gamified game "Practice your
  mistakes") if the game has one, and the lines under them): the grid, with NO heading over it
  (no "Play another game", no "More games": the pictures speak for themselves), and nothing after
  it: NO "More games" link (the grid already shows every game).
  The same after "Practice done!".
- TILES: ALL TWELVE games of the list, THIS game included. This game's tile (the one whose
  address is this page's address, compared by `location.pathname`) has a small green check badge
  (#16a34a, white check, 20px circle) on the top right corner of its PICTURE, never over the name,
  and the name "Play again"; a tap on it starts this game over with the game's own start-over code
  (START OVER in the base build instructions: the game has no separate Play Again button).
  On the "Your score so far" screen (opened with the game's "Game details" button: PAUSE in the
  base build instructions) this tile is named "Keep playing" instead, with the same check badge,
  and a tap continues the game where it stopped (`keepPlaying()`), never starts it over.
  On a page that is none of them, such as a game built elsewhere, all twelve with no badge.
- ORDER: the order of ORDERS (https://multiply.by/specs/orders.txt), never shuffled; this game's
  tile stays where the order puts it.
- ONE ROW (the games strip): the tiles in a single row that never wraps and scrolls sideways
  INSIDE ITSELF when they do not fit (a phone shows about three and a half tiles, the half tile
  saying there is more): a `<nav class="games-strip" aria-label="More games">`, `display: flex;
  gap: 8px; overflow-x: auto; overflow-y: hidden; overscroll-behavior-x: contain;
  scrollbar-width: none;` (and `.games-strip::-webkit-scrollbar { display: none; }`), `padding: 4px
  2px 8px` (room for the hover lift and the focus outline), never wider than the panel: the
  panel and the page never scroll sideways. On every screen size the same one row (no columns, no
  second row).
- TILES in the strip: `flex: 0 0 var(--tile)`, where `--tile` is a CSS variable on the strip:
  88px, and 108px on wide screens (`@media (min-width: 768px)`). The tile is the one described
  above, made smaller: `padding: 4px`, `gap: 3px`, 10px rounded corners, names 12px (14px on wide
  screens), the picture with 6px rounded corners. All tiles the same height.
- WITH A MOUSE (inside `@media (hover: hover)`): the strip shows a thin scrollbar
  (`scrollbar-width: thin`, and for WebKit `.games-strip::-webkit-scrollbar { display: block;
  height: 6px; }` with a #d1d5db rounded thumb), and the mouse wheel scrolls it sideways: a
  `wheel` listener on the strip (`{ passive: false }`) that, when the wheel moves up or down
  (`Math.abs(e.deltaY) > Math.abs(e.deltaX)`) and the strip can still scroll that way, adds
  `e.deltaY` to its `scrollLeft` and calls `e.preventDefault()`; at either end the wheel scrolls
  the panel as usual.
- THIS GAME IN VIEW: each time the finish screen opens (after it is shown, so the strip has its
  width), set the strip's `scrollLeft` (never `scrollIntoView`, which would also scroll the panel)
  so this game's tile is whole on screen, centered when the strip can scroll that far:
  `strip.scrollLeft = tile.offsetLeft - strip.offsetLeft - (strip.clientWidth -
  tile.offsetWidth) / 2` (the browser clamps it). No animation. With no tile of this game, the
  strip opens at its start.
- PICTURES: the thumbnails, `<img src="THUMBNAIL" alt="" width="200" height="160"
  loading="lazy">`.
- The finish screen is OPAQUE (a solid background, e.g. white): nothing of the game shows
  through it, at any size.
- The finish screen may now be taller than the screen: it scrolls inside itself
  (`overflow-y: auto; max-height: 100%`, `overscroll-behavior: contain`), the page behind it
  still never scrolls. The panel opens scrolled to its top (its heading and the stage pictures).
- The thumbnails are the only files the game loads from the server, and only when the finish screen
  opens (`loading="lazy"`); the game itself still needs nothing from the server.

## On the games page

- TILES: all twelve games, in the order of ORDERS (https://multiply.by/specs/orders.txt).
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
- PICTURES: the icons, `<img src="ICON" alt="" width="412" height="330" loading="lazy">` (the
  game's main picture alone, the thumbnail's picture made big: no question, no progress bar).
  Names 1.05rem (1.2rem on laptops).
- COLUMNS: CSS grid with 12px gaps and 12px of space at the sides: two columns on phones
  (narrower than 640px), three on tablets (640px to 1023px), four on laptops and wider
  (`@media (min-width: 1024px)`).

## Checks

- The finish screen at 360x640, 640x360, 768x1024 and 1280x800: the stage pictures and the
  results line as before, then (no heading) ONE ROW of twelve tiles that scrolls sideways inside
  itself (about three and a half tiles show at 360px), this game's tile (check badge, "Play again")
  whole on screen when the screen opens, and no "More games" link after it; the strip is never
  wider than the panel, and neither the panel nor the page scrolls sideways; the page itself does
  not scroll.
- On a computer, the mouse wheel over the strip scrolls it sideways to its last tile, then scrolls
  the panel.
- Games page: twelve tiles, two columns at 360px, three at 768px, four at 1280px, no sideways
  scroll at any width, nothing cut off.
- A tap anywhere on a tile opens its game and saves its key under `multiply_last_game`.
- Games page: with Dot Array won with 990 points and its saved progress at 3 mistakes, its tile says
  "Best: 990 · Mistakes: 3" on one line; a game with no best score and no saved progress has an
  empty line (no text), its tile as tall as the others; one with saved progress (8 questions right, 2 mistakes) and no best score says
  "Correct: 8 · Mistakes: 2", never "Best: –". At 360px
  and 640px "Best: 1260 · Mistakes: 10" fits on the line, not cut off.
- With the pictures missing, each tile keeps its 5:4 space and its name.
- Each picture fills its tile's width, and its box is exactly 5:4 (height = width x 0.8, within
  1px): no stripes of background above, below or beside it, on the finish screen and on the games
  page.
- On the finish screen at 360px, "Play again" shows in full, its check badge on the picture; nothing
  of the game shows through the panel.
