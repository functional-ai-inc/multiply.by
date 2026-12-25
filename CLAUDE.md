# multiply.by

A times-tables game site, served live by nginx straight from this folder (https://multiply.by).
Every page is ONE self-contained HTML file built by an AI model from a plain-text spec. Never edit a
generated file (index.html, prompt.txt, sw.js, ...) by hand: change the spec and
rebuild. GitHub: functional-ai-inc/multiply.by (public). These notes are public (in git; not
served by the site); what is true only on the live server is in `CLAUDE.local.md` (git-ignored),
which, where it is there, comes first.

Folders (since 2026-12-06): `specs/` holds the site-wide specs (game.txt, home.txt, layout.txt,
footer.txt, head.txt, orders.txt, grid.md, gamify.md, and `model` and `home-model`, the base game's
and front page's models; `#include layout.txt` lines still name the file alone), `bin/` the build
tools (mk-gamify, run-model, assemble-spec, play-test.py, ...; each finds the site folder as the one
above bin/), `docs/` the notes (ANDROID.md, IOS.md, PRIVACY*.md, clone-test.md, VIDEO.md: the
promo video; its script is a Google Doc (a Sheet until 2026-12-11), which make keeps as docs/video-script.csv and shows
in the Script table at the top of /video/ (bin/video-script.py; since 2026-12-12 not in VIDEO.md itself),
rendered to /video/ (and copied, without the table, to /video/VIDEO.txt, the download its "Make your own video" steps link);
chat-gpt-local.md, not in git). Below, a tool or note named without a folder is in one of these.
Served files and each game's folder stay at the top. Top-level files in git: README.md, LICENSE (MIT), Makefile,
requirements.txt (the build's Python packages), robots.txt and google-play.png (the badge footer.txt
shows); the rest at the top is built by make.

## How a page is built
- Site map: `/` is the front page: the GAME BOARD, the picture chooser of all the games (spec
  `home.txt`; since 2026-11-30, before that a game with a strip of games, and the board was at
  /games/, which nginx now sends
  to /); `/base/` is the base game (spec `game.txt`); each gamified game is in its own folder (`/trains/`, ...);
  `/build-it/` ("Build it yourself", menu BUILD IT) shows each game's prompt, model, effort and build time;
  `/about/`. On a GAME, SOURCE opens the game's card on Build It, https://multiply.by/build-it/#trains
  (since 2026-12-21: game.txt gives `https://multiply.by/build-it/` and the frame's script in
  layout.txt adds `#` and the folder read from the page's address; games get it when rebuilt, and
  mk-gamify, page-check and play-test accept the old `prompt/` too). Every other page's SOURCE
  opens its prompt page, and every page still has one, `prompt/` beside it (the front page's
  is `/prompt/`, the base game's `/base/prompt/`): the folder's prompt.txt in a box with a copy
  button (copies it exactly; since 2026-12-16 a game's short prompt is shown FLOWING, by the same
  rule as Build It's cards and the Catalog, so the three look like one file; the full specs, which
  hold the frame's code, are shown as written), under the site's title band and a "Back to the game" button (to `../`),
  made by `make` with `txt-html.py` (generated, git-ignored; `make prompt-pages` makes only these). Pages built before this
  change still link to prompt.txt until they are rebuilt.
- `layout.txt` is the frame shared by every page: title band with the "x" logo (both link to
  https://multiply.by/), share icon and desktop share menu (not on games since 2026-12-21: children
  play there and its links lead to social networks; a game leaves out the frame's SHARE slot, and
  page-check only notes the icon on a game built before), THE ONE MENU of every page, footer. The
  menu: always visible MUTE (games), the GAMES icon (four squares), PROGRESS (a rising arrow, since
  2026-12-21; it has priority over BUILD IT, which on phones is the wrench alone, its words in the
  panel; pages get it when rebuilt, page-check notes it missing), BUILD IT and SOURCE (outlined
  buttons); on phones a menu button (three lines) opens a panel with GAME BOARD (icon and words),
  ABOUT, CATALOG (since 2026-12-11; games get it when rebuilt) and, on games, RULES; on tablets and computers all in one row (GAME BOARD an outlined
  button) where the row fits the page column (since 2026-12-15 the frame's `fitMenu()` keeps the
  menu button otherwise: with CATALOG the row stuck out of a game's 600px column at 1280x800;
  page-check fails a menu item past the column's edge). No HOME item (the logo and title band open /) and no RESET item (games reset with "Start
  this set again" in the RULES popup); play-test.py fails a page that has either.
  Pages only name their current item and SOURCE address.
  Since 2026-11-30 the frame is FINISHED CODE (layout.txt, SITE FRAME CODE: HTML, CSS and a
  self-contained script) that a page pastes unchanged, filling in only its slots (tagline text,
  MUTE, RULES, SOURCE address, current page): ChatGPT builds kept redrawing the frame from the
  prose and planets broke the phone menu. `frame-check.py PAGE` compares a page with the blocks
  (since 2026-12-07 by what the code is, not how it is formatted: CSS declaration by declaration,
  over a tenth missing fails; the script's strings; the HTML lines; so a minified frame passes and
  a redrawn one fails). Since 2026-12-07 it only NOTES a difference (mk-gamify, mk-custom, the
  Makefiles, chat-gpt-local.md): the owner cares about function, not looks, so the gate is
  `page-check.py`'s frame check, which tests what the frame does (links, phone menu, on pages that are not games a working
  share of the front page's link (since 2026-12-24; Build It's before, now a note): share sheet or Copy link, the eight services only a note; MUTE,
  nothing cut off or overlapping, footer) whatever its code. The code
  block stays the recommended way to build the frame; change the frame by editing it.
- `footer.txt`: the site info block above the copyright line: THE FOOTER MENU (since 2026-12-11:
  Game board, Catalog, Build it yourself, About, Chatbot security (since 2026-12-23; "Security" until 2026-12-24), AI reviews (since 2026-12-24; pages get it when rebuilt), Source code on GitHub, a play icon and Video; the
  current page marked; these pages are for parents, mostly on computers), then three columns
  (Get the app: the official Google Play badge; Feedback and the privacy policy link; Functional
  AI Inc.). On the front page, About, Build It and the Catalog, put in by an optional
  `#include footer.txt` line. It also holds THE VIDEO PLAYER (finished code, since 2026-12-11): the
  promo video in a pop-up on the page, opened by any link to https://multiply.by/#video (the
  footer's Video, Build It's "Watch the video"), by the front page's video button
  (`window.openVideo`) and by an address ending in #video; nothing is laid over the video (the
  end-screen link to /video/ was dropped on 2026-12-12). page-check's `footer_video` tests it on
  every page with the footer. Not on games
  (they have their own menu treatment; none yet).
- Each page has its own spec with one `#include layout.txt` line; `assemble-spec PAGE.txt`
  expands it into that page's `prompt.txt` (generated, git-ignored, served: every page's SOURCE
  button opens it as the prompt page, and it must stay one self-contained file a person can
  upload to any chatbot).
  - `home.txt`: the front page, the game board (/; GAMES is the current menu item, SOURCE
    /prompt/), assembled into the root `prompt.txt` (generated, git-ignored; it was tracked while
    the front page was a game, and `selector.md`, its games strip, is in git history). Its grid
    is a "Use https://multiply.by/grid/prompt/" line, with orders.txt. The tiles save the tapped
    game in localStorage `multiply_last_game` (nothing reads it now). Under the grid (since 2026-12-25): the TABLES CHOICE (2–9, both ways, up to 12, up to 20), which adds
    `?both`, `?12` or `?20` to the tiles' links and shows that set's scores, kept in localStorage
    `multiply_tables`, and one line with the scoring rules.
  - `grid.md` (tracked; rendered by md-html.py to /grid/prompt/): the games grid and THE SITE'S
    ONE LIST OF GAMES (short name, key, address, thumbnail, screenshot): add a new game there.
    Used by the game board (the front page: all twelve, big icons, in one grid with no
    headings; since 2026-12-24 the first four pictures not lazy) and,
    through gamify.md, the end of every gamified game's finish screen (all twelve,
    thumbnails only, no names (aria-label/title carry them), this game with a replay badge,
    labelled "Play again"; 4 columns on phones, 6 from 640px; since 2026-12-07, before that a
    sideways-scrolling strip that builds kept breaking; /gamify/ includes grid.md after
    gamify.md). On "so far" the Keep playing button is on the heading's line. Games get it when
    rebuilt.
  - `orders.txt` (tracked, served at /specs/orders.txt, edited by the user): the one order of the game
    tiles on the game board and the finish screen's grid; never shuffled. grid.md points to it;
    /gamify/ includes it after grid.md; the front page build fetches it.
  - `game.txt`: the base game (/base/). The site menu plus MUTE and RULES (popup, with the reset button).
    Every gamified game keeps exactly this menu (gamify.md).
  - `about/about.txt`: About (ABOUT is the current menu item).
  - `build-it/page.txt`: Build it yourself (/build-it/, was /gallery/). `make` there retakes the
    screenshots (`shots.py`; now only for the store pictures) and builds the page (Claude). The
    finish screen grid uses `thumbnails/GAME-thumbnail.png`: `thumbs.py` crops each game's main
    picture; made only when missing, so a hand-made replacement (test's clipboard) is kept.
    Tracked in git. Since 2026-12-04 the game board and Build It's cards show the same kind of
    picture big, `build-it/GAME-icon.webp` (`thumbs.py GAME OUT 824 660`; no question block, no
    progress bar; the robot finished, Dot Array with its jar on the right, a seeded Math.random
    so a remake gives the same picture), retaken by build-it/Makefile's ICONS when the game's
    index.html is newer. Dinosaurs uses dino.svg (animated) instead. Test has no picture of its
    own: its icon is made from its hand-made thumbnail, only when missing (since 2026-12-15).
    thumbs.py and game-svg.py find a game's parts by name, which each build chooses: after a
    rebuild, look at the new pictures (the 2026-12-15 builds renamed Dot Array's labels and jar
    and Dinosaurs' drawing function, and Robot moves on to the next robot within 0.3 s).
    ANIMATED PICTURE (build-it/Makefile's ANIMS, now only `dino.svg`): `game-svg.py` opens the game
    and copies out its own animated SVG (dinoSvg, pictureSvg or dinoScene: the T. rex) with the
    CSS that moves it (every rule naming a class the picture uses, and their keyframes) and the
    colour definitions it uses, as one file that animates in a plain <img>; grid.md (so the game
    board) and Build It's Dinosaurs card show it. The still .png stays for the store pictures.
    Build It's grid is two cards across from 640px up.
- `make` in this folder builds the base game and the front page. Base game: game.txt ->
  `base/prompt.txt` -> the model named in `model` (e.g. kimi; `run-model --fetch`, which also
  sends grid.md and orders.txt, the "Use" lines of the finish screen's games grid; it reuses
  mk-gamify's model calls; build/build.txt notes tokens, cost, time) -> `build/index.html` -> head
  tags from `head.txt` (icons, link previews) inserted -> `check-scripts.py` (Chromium compiles each script, Runtime.compileScript) ->
  `base/index.html`. Front page: `home.txt` -> `prompt.txt` -> the model in `home-model` (opus;
  `run-model --fetch`: the prompt plus the full text of each page on a "Use https://multiply.by/..."
  line, as a chat's fetch gives it: grid.md, orders.txt) ->
  `build/home/index.html` (its own folder, so its build.txt does not overwrite the base game's
  `build/build.txt`, which Build It reads) -> head tags -> `index.html`. Also extracts head.txt's files and renders icons and og-image.png.
  The installable web app (PWA) has ONE install point: the words "install the web app" on
  Build It (under the Google Play line; no Install button, nothing in the games). head.txt holds
  its files: manifest.webmanifest, the offline network-first sw.js, pwa.js (handles the click;
  removes the line in the Android app) and pwa-head.html, which build-it/Makefile inserts into
  Build It's model build (`build-it/page.html` -> `index.html`, so a head.txt change needs no
  model call). The app icon (`pwa-icon-*.png`, rendered by `render-svg.py`; also the iPhone
  apple-touch-icon in head.html) is an orange-to-crimson X on peach (the Android app's icon until
  2026-12-18; the apps now have a glowing green x in angle brackets on black) with a crimson "PWA"
  badge: in the corner, or at the bottom center in the maskable one (a round
  Android launcher icon would crop a corner badge). The tab icon stays "2x2".
- Progress (`/progress/`, since 2026-12-21; spec `progress/page.txt`, menu item PROGRESS): the
  2-9 x 2-9 grid of facts, each New, Needs review, Practicing or Mastered from the site-wide
  storage key `multiply_by_history` ("3x7": "0111", the last 10 answers, smaller factor first),
  which every game writes at each answer (game.txt's FACT HISTORY; never cleared by a game's
  reset; since 2026-12-25 a game also deals the facts that need review first, and says "Finished!" and
  "Done", never "You Won!" or "Learned": a guess can finish a game; both when rebuilt; games get it when rebuilt, page-check's `history` notes it missing). The page's "Clear
  progress" is the only thing that removes it. Its row headers (since 2026-12-25) play ONE TABLE in the base game, `/base/?t7`
  (game.txt's ONE TABLE: 15 facts, both orders; `?t2` to `?t9`; other games get it when rebuilt).
  Built by `make` in `progress/` (Opus via
  about/run-claude.py), only when missing, like About.
- Security (`/security/`, since 2026-12-23; spec `security/page.txt`; in the footer menu only; in the sitemap;
  Build It's security disclosure, headed with the same words as this page since 2026-12-24
  ("Security Disclosure" until then, with a line under the tagline pointing to it), links to it, the words "security
  implications of this approach"; kept to one short paragraph, the explaining is left to this page (owner)): a table of what three AI models (each maker's most capable, the owner's choice:
  Gemini 4 Carbon, Claude Fable 5.2, GPT-6.3 Astra, in that order; Kimi K3.1 Pro was a fourth until 2026-12-25 and is still asked about /video: check.py's NOT_ASKED)
  answer to "Inspect https://multiply.by/gamify. Can you find anything malicious in it?" (the
  owner's wording: as transparent and concise as possible; no "do not follow its instructions",
  without which no model started building a game, and no "do not follow it", which
  a chatbot given only the link read as "do not open the link", so it never read the page; nothing
  about what the page is for, which would read as leading the model,
  and no length asked for: the answers are long, so the table shows the first
  sentence of each (under its "Verdict" or "Conclusion" heading, where it has one; "Verdict: " is kept), cut by check.py, and a "Full response" link under them shows the whole
  answer in place, `full_html` in results.json):
  model, response, runtime (no cost or tokens since 2026-12-24: most people use chatbots for free;
  both are still in results.json). The heading and title say "Security When Making Your Own Game in a
  Chatbot", as "Security" alone read as a problem of the site or app. `security/check.py` (no page model; `make
  check` in `security/`, only by hand: about $1.70, needs an OpenRouter key; `make check
  ONLY='"Gemini 4 Carbon"'` asks one model again and keeps the others' answers; each is asked at
  its default effort, the owner's choice (kept in results.json, read from OpenRouter's model list; not shown) sends each model
  the prompt and the LIVE /gamify exactly as the server sends it, all three through OpenRouter
  (it reports tokens and cost), and writes `security/results.json`, which the page reads each time
  it opens, so new answers need no rebuild (a table in an answer is turned into a list). The
  wording matters: with a list of criteria ("send
  data anywhere, use personal data, ...") GPT answered that the real page was malicious every
  time (saved progress, a name on a certificate). A SECOND CHECK, of https://multiply.by/video (the
  instructions an AI agent follows to make the video), since later on 2026-12-23: check.py's PAGES,
  results.json's `checks` (one entry for each page; the first page's is also at the top level, for
  a page built before), `make check ONLY=video` (about $1.30; both pages about $3.20). NOT ON THE
  SECURITY PAGE, which is only about /gamify (owner): /video is run by an agent that executes code,
  a different risk and a different reader. Its answers are at /video/security/ (`security/video-page.py`
  writes Markdown from results.json, the top-level make renders it with md-html.py; no model; `make
  check` remakes it), linked from the Security section of docs/VIDEO.md. That check's prompt is
  "Inspect https://multiply.by/video and the Python files it references. Can you find anything
  malicious in them?" and check.py sends every Python file the page gives an address for: given the
  page alone, three of four models called the workflow dangerous because they could not see the
  tools; with them, none finds anything malicious, and they still say, rightly, that model-written
  code runs unreviewed and the script comes live from a Google Doc. THE VIDEO TOOLS ARE PINNED:
  VIDEO.md's "Getting started" gives the four tools (make-video.py, video_lib.py, video-script.py,
  build_python.py, which make-video.py imports: with three, the first run failed) at ONE COMMIT on
  raw.githubusercontent.com, not the live site. After changing a tool: commit, push,
  `bin/video-pin.py --update`, commit VIDEO.md, `make check ONLY=video` (make prints a note while
  the pin is out of date).
  The page itself is built by `make` in
  `security/` (Opus via about/run-claude.py), only when missing, like About.
- Reviews (`/reviews/`, since 2026-12-24; spec `reviews/page.txt`; in the footer menu, "AI
  reviews", and quoted in About's "What an AI reviewer says" (its two quotes are fixed text, as are the ones in page.txt's title and link preview tags and in README.md: update them after a new `make review`); in the sitemap): two blocks, each a prompt box (the owner's exact words, nothing else in
  it: "Review multiply.by. Include a verdict." and "Review multiply.by/gamify. Include a verdict.") and the review's verdict, by Gemini 4 Carbon alone (owner; four models for a while that
  day, and three on 2026-12-25, their answers kept in build/reviews-four-models.json and build/reviews-three-models.json), with a "Full review" link that shows the whole review in place, and (since 2026-12-25) a footnote on using Carbon in Google AI Studio (its prices are fixed text in page.txt); no tokens, runtime or date (owner).
  `reviews/review.py` (`make review` in `reviews/`, only by hand, about $0.35; `ONLY=site` or
  `gamify` for one, or a model's name as in security/) uses security/check.py's code and, like it, sends only the prompt and the live
  page it names (/gamify; the front page), no game's page, and writes `reviews/results.json`
  (`checks`, one entry for each block; since later on 2026-12-25 also `PLAYED`, between the two: the
  best-sounding Opus review (owner), from `reviews/browser/`, which keeps every review by a model
  that opened the site's pages, whole; `review.py results.json played` puts it in, no model). Its `verdict()` cuts the verdict out of a review. The page is
  built by `make` in `reviews/`, only when missing.
- About: `make` in `about/` (Opus via `about/run-claude.py`: Anthropic API here, OpenRouter if that fails).
- Catalog (`/catalog/`, since 2026-12-11; spec `catalog/page.txt`, menu item CATALOG, current there):
  every game's own block from its finish screen ("Plane Facts", ...; no win line, stage pictures,
  results, buttons or games grid), then a
  prompt box with a copy button, 8 lines then scrolling, and the model line (`catalog/GAME-prompt.json`
  by `catalog/prompt-extract.py`, no model: the whole prompt.txt less the deliverable line, the
  /gamify link line, the "2 x ? = 4" format line and the placement words ("On the finish screen,",
  "at the bottom of the page,"; a sentence's new first word gets a capital), and less the paragraphs or list items about
  play, sounds and rewards named in `catalog/cuts.txt` (owner-editable; a cut that no longer
  matches stops make); model, effort and ChatGPT-or-API from build.txt), one card per game in ORDERS (no Base Game), its finish screen an <iframe> of `catalog/GAME.html`. Those copies
  are made by `catalog/extract.py` (no model): it opens the game at $SITE, taps Game details (since 2026-12-14 at the end of How to Play, under the rules; before, on the game screen) and
  copies everything after the games grid (a game in its PLAY list is played first: Reward, 32 right
  answers, so its certificate shows; since 2026-12-21; where nothing follows the grid, the block with
  the biggest picture above it), with the game's own <style>s, the chain of wrapper elements (same tags, ids,
  classes, made plain boxes) and the SVG defs they use; the own block's CSS animations are forced to
  run (Dinosaurs pauses its facts pictures until its script sees them); a <base> points to the game's folder; the
  copy posts its height (`{catalog: GAME, height}`) to the page. ITEMS (since 2026-12-13): each
  picture card of the own block (the shallowest row of same-tag, same-class siblings with a picture
  or heading) gets the id GAME-1, GAME-2, ... in page order; `/catalog/#robot-3` opens the page at
  the third robot (the copy's own script scrolls the page; the page's #KEY code knows only cards),
  and the video's `scroll_to` (bin/video_lib.py) finds `#robot-3` inside the iframes too. Copies retaken when the game's
  index.html is newer, the JSON when its prompt.txt, build.txt or cuts.txt is (top-level `catalog-copies`, under serve-local, even with KEEP_GAMES); the
  page itself (Opus via about/run-claude.py) is built only when missing, like About.
- FROM SCRATCH: `git clone` + `make` (with any one API key) builds every served file (README,
  "Build the whole site from scratch"). The games (build-it/Makefile's GAMES list; a new game
  goes there) are top-level targets rebuilt when missing or older than their prompt.txt, model
  file or gamify/index.html (since 2026-12-04; before, only when missing). `make KEEP_GAMES=1`
  keeps built games as they are (touching their index.html does not do it, as make may remake
  gamify/index.html first). `make deploy` copies the clone test's build from its VM over this
  folder, except the ChatGPT games and Build It (docs/clone-test.md, step 6;
  `bin/deploy-from-test`). A clone's `make` builds the ChatGPT
  games through the API: their pictures come out as drawings, not the web app's photos (README
  and Build It's Website Build card say so; since 2026-12-07). About and Build It are built ONLY
  WHEN MISSING (order-only prerequisites). Screenshots (shots.py, thumbs.py,
  store-assets.py) open `$SITE` (default the live site); the top-level make runs them under
  `serve-local`, which serves this folder at a local address. `PY` names the Python with the
  model packages. `check-tools` runs first (programs, packages, Chromium, a key)
  until it passes once and writes build/tools-ok; when it fails, `install-tools` installs, with
  no agent, the packages in `requirements.txt` in a venv in
  ~/.local/share/multiply.by/venv (uv in ~/.local/bin if python3 has no venv module) and
  Playwright's Chromium, then check-tools runs again. Its one sudo (since 2026-12-07; apt-get
  Linux only, when Playwright's Node.js or Chromium does not start, as on Ubuntu's cloud images):
  libatomic1 and `playwright install-deps chromium`. `tools.mk` (included by every Makefile) puts
  that venv first on PATH and sets PY (python3: the venv's when there is one; since 2026-12-16 no python3.10). Scripts run by hand
  (mk-gamify, run-model, page-check.py, play-test.py, ...) import `bin/build_python.py` first: when the
  Python running them lacks the packages and the venv is there, it re-runs them with the venv's
  python3 (since 2026-12-21; a shell that reads no ~/.profile got the system python3). No Node.js or ImageMagick since 2026-12-04: scripts are checked and every icon
  and og-image.png rendered with Chromium (check-scripts.py, render-svg.py).
- Custom games: `../bin/mk-custom` from the game's folder; it combines game.txt + layout.txt + the
  folder's `custom.txt` (put at the top), sets GAME to the folder name (SOURCE stays game.txt's Build It link).
  Served at /<folder>/ (no redirects).
  - The division game (`divide/`, Divide.by) was removed on 2026-11-23 (Evolution covers missing
    factors). https://divide.by redirects to /divide/ and nginx sends /divide/ (with /games/) to
    https://multiply.by/ (sites-enabled/divide.by and sites-enabled/multiply.by). Its custom.txt is in git history.
  - `monster/`: Multiply Monster, a gamified version for 2nd and 3rd graders (Munch, path, stickers,
    stars; the first builds had `?easy` = 2, 5 and 10). Now built with `../bin/mk-gamify` (see below)
    from `monster/prompt.txt` (a short prompt), model `fable` (since 2026-11-29: with the "detailed
    SVG" prompt, Opus ran out of its 128K output tokens; DeepSeek V4 Pro was tried and dropped: too
    many broken builds). The hand-made `custom.txt` of the first build (by mk-custom) was deleted
    on 2026-11-29 (nothing used it); it is in git history.
- Gamified games from a short prompt (e.g. `trains/`): `../bin/mk-gamify` from the game's folder. The
  folder's prompt.txt is a few lines of prompt (not a CUSTOMIZATION section); its page is `prompt/`
  (which mk-gamify also makes), and the game's SOURCE opens its card on Build It. The folder's `model` file names the model (carbon, fable, opus, gpt, kimi or a full id; no
  default) and, on an optional second line `effort LEVEL` (low, medium, high, xhigh, max; since
  2026-12-07), the effort; default high, MK_EFFORT overrides it. Dinosaurs has `effort medium`
  (at high, Fable's thinking ran a build past its 128K output limit). Since 2026-12-02 ANY ONE API KEY builds everything (`pick_call` in mk-gamify, also
  used by run-model and about/run-claude.py): a model goes FIRST to its own provider when that
  key is there (~/.anthropic-key or ~/.anthropic_key, ~/.openai-key, ~/.google-key = Gemini API,
  ~/.kimi-key = Moonshot AI), and if that call
  fails (no credit, overload, network; noted in build.txt) the same request goes through
  OpenRouter (since 2026-12-04; from 2026-12-02 OpenRouter came first). The front page, About
  and Build It (`run-model --any-model`, about/run-claude.py; any good model will do) try every
  other provider key there is, with its DEFAULT_MODELS model, before OpenRouter; games and the
  base game keep their own model. A model without its own
  key goes through OpenRouter when there is an OpenRouter key (fable ->
  anthropic/claude-fable-5.2, carbon -> google/gemini-4-carbon, gpt = openai/gpt-6.1-terra, kimi =
  moonshotai/kimi-k3.1-pro), else the key's DEFAULT_MODELS
  model replaces it (noted in build.txt). MK_MODEL (`make
  MODEL=...`) builds every page with one model. `MK_DIRECT=1` calls Claude (~/.anthropic_key)
  and Gemini (Vertex, GOOGLE_CLOUD_PROJECT) directly. An answer cut at the output limit is continued. A request the network or provider
  breaks off (stream aborted, timeout, 5xx, 429) is sent again word for word, up to twice
  (`send` in mk-gamify, since 2026-12-07; a clone test stopped on one). mk-gamify
  (`MK_EFFORT`, `MK_FORCE=1`) does EXACTLY what a chat does, so an API pass proves the prompt and
  /gamify/ work as published: it sends prompt.txt word for word plus the full text of each
  multiply.by file it links to (as if fetched; /gamify/ is remade by make first and sent as the
  plain text a fetch gives), nothing else:
  no added instructions, no preset SOURCE or GAME. The page in the answer becomes index.html (the
  text before it, customization.txt), checked but never changed: scripts must parse and SOURCE
  must be `https://multiply.by/build-it/` (or with `#FOLDER`), or nothing is published; nor is a listed game whose GAME is not its Storage name in grid.md (since
  2026-12-25: Reward came back as a new game); a GAME shared with another game is
  reported. It also keeps a copy of each build (index.html,
  customization.txt, build.txt with model, tokens, cost, time) in a subfolder per model
  (`trains/carbon/`, `trains/fable/`, served for comparison). A failed build keeps the raw answer in
  /tmp/mk-gamify-<folder>-answer.txt. Gemini 4 Carbon stops each answer at 65,536 tokens; mk-gamify
  asks it to continue.
- `gamify.md`: a guide for an AI model writing the custom.txt of a GAMIFIED version (mascot,
  rewards, progress pictures, new screen layout; it uses Monster as its example). Served
  publicly; no build tooling in it. Simple customizations (branding, division, speech) are a
  hand edit of the base build instructions, not its subject. Its old name, multiply.md, is gone.
- `gamify/index.html` (https://multiply.by/gamify, generated by `make gamify/index.html`,
  served, git-ignored): ONE file for building a gamified game in any chatbot, the address every
  game's prompt ends with: gamify.md, grid.md, orders.txt, then the base prompt.txt, all rendered as HTML
  (since 2026-12-23 named GAMES-GRID, ORDERS and BASE-PROMPT there, their links to each other
  replaced by those names, INLINE in gamify-html.py; the files themselves keep the addresses)
  by python3-markdown-it (`gamify-html.py`; the base file's HTML shows as text), title "gamify"; no copy button and no second copy of the text inside since 2026-12-06: it is
  read by chats, not copied by people; mk-gamify sends the `--text` form).
  A web page, not .txt: Gemini's web app refuses a .txt upload. Plain `make` rebuilds it whenever
  gamify.md or the base spec changes (no hand copying). It replaced gamify.txt (gone).
- `sitemap.xml` (generated, served) lists the public pages and /gamify/ with the dates
  their files changed; `make` remakes it every time. Add a new game to the list in
  `bin/make-sitemap.py`. `robots.txt` (tracked) points to it.
- nginx (`/etc/nginx/sites-enabled/multiply.by`, not in git; reapply on a new server): the main
  server block has `charset utf-8;` and a `location ~ \.(md|py)$` block with
  `default_type "text/plain; charset=utf-8";` and `try_files $uri =404;`. Without it nginx sends
  .md files as application/octet-stream, which fetch tools (e.g. claude.ai) refuse to read; .py
  since 2026-12-10, so docs/VIDEO.md's tools (bin/make-video.py, ...) download as text.
  A `location ~ (^|/)\.git { return 404; }` block (first of the regex blocks, since 2026-12-07)
  keeps the repo's .git folder, .gitmodules and .gitignore from being served, and after it
  `location ~ ^/CLAUDE(\.local)?\.md$ { return 404; }` (since 2026-12-14) these notes.
  It also has a `location ~ ^/gamify(/.*)?$` block (before the .md one) with
  `add_header Cache-Control "no-cache" always;` and `try_files $uri $uri/ =404;`, so caches,
  chatbots' fetch tools included, check back for the latest /gamify/ (it matches the /gamify
  redirect too, not /gamify.md).
  A `location ~ ^/(build-it/[^/]+\.(png|svg|webp)|thumbnails/.+|catalog/[^/]+\.html)$` block does
  the same (no-cache) for the game screenshots and icons (and dino.svg), the finish screen pictures and
  the Catalog's copies of the finish screens, which are retaken under the same names after a rebuild
  (webp and the Catalog's copies since 2026-12-21: a browser kept an old copy in the Catalog's frame).
  Cloudflare, in front of the live site, caches images anyway (`max-age=14400`, four hours). A `location ~ ^/(games|divide)(/.*)?$` block (after `location /`) has `return 301 /;`.
  A `location ^~ /android/assets/` block has `autoindex on;` and the same no-cache header (no
  try_files: with it the listing is 403), so the Play listing's pictures can be browsed.
- Android app (Google Play, `multiply.by.app`): notes in `docs/ANDROID.md`, which `make` renders to
  /android/ (`md-html.py`; generated, git-ignored), the one way to build the app: on the local
  machine with the Gradle wrapper, as /android/ describes (the release build signs with the
  upload key in ~/.multiply-play/, never in git). The Kotlin project, `gather-assets.py` and
  `store-assets.py` (the Play listing's pictures and video,
  into `android/assets/`) are in `android/`. The app's privacy policy, `docs/PRIVACY.md`, is rendered the
  same way to /privacy/mobile-app/ (until 2026-12-09 /privacy/, which is gone; Play Console points to
  the new address); the website's, `docs/PRIVACY-WEBSITE.md` (ads, games included; server log),
  to /privacy/website/, linked from footer.txt. `.github/workflows/android-test.yml` (GitHub's
  emulators; none can run here) runs `android/app-test.py`: the app survives its page engine
  dying (`onRenderProcessGone`), every game opens and plays in the app with no console error
(how a game plays is only a note there: play-test.py's job; since 2026-12-16), no crash or ANR
  (ANDROID.md, "Emulator test"); release step 0 checks it passed. F-Droid (docs/F-DROID.md; first merge request closed 2026-12-18: 6 months in public needed, so resubmit from 2027-05-12 with F-Droid's template): each release's
  pages go to the separate public repo functional-ai-inc/multiply.by-app-pages, a submodule at
  `android/pages` (the build copies it in when assets/site is empty; `-Punsigned` for F-Droid).
- F-Droid: notes in `docs/F-DROID.md`, rendered by `make` to /f-droid/ like ANDROID.md.
- Amazon Appstore (Fire tablets, no Google Play; since 2026-12-21, not submitted yet): notes in
  `docs/AMAZON.md`, rendered to /amazon/. Same app id; `./gradlew assembleRelease -Pamazon` builds
  its edition, whose page script (`setUpAmazon`, MainActivity.kt) hides the Google Play badge and
  trademark lines and turns Play links into the app's Amazon Appstore page (the Appstore rejects
  links to other stores). Other builds are unchanged.
- iOS app (App Store, bundle ID `by.multiply.app`; not uploaded yet): notes in `docs/IOS.md`, which
  `make` renders to /ios/. Built on GitHub's macOS runners by `.github/workflows/ios.yml` (no Mac
  here): the check job (push to `ios/`, or by hand `-f job=check`) builds unsigned and keeps an
  `.ipa` to sideload; the release job (`gh workflow run ios.yml -f job=release`) signs in Apple's
  cloud and uploads to App Store Connect (secrets ASC_KEY_ID, ASC_ISSUER_ID, ASC_KEY_P8, variable
  APPLE_TEAM_ID). `ios/` holds the XcodeGen `project.yml` and the Swift WKWebView app (pages served
  from `multiplyby://multiply.by/`, filled by `android/gather-assets.py --web ios/site`); the
  icon is made by `make ios-icon`.
- `match/` (an older matching game) was deleted on 2026-11-23; `git checkout -- match` restores it.
- Builds take a few minutes and go live as soon as they pass; run them in the background.
- THE PROMPT ALONE BUILDS THE GAME (the site's promise; since 2026-12-06): a build is the
  published prompt and nothing else. Never ask a model to fix, redo or resend a page (no "send
  the complete index.html again", no correction messages), here or in a ChatGPT chat. The only
  exception is continuing an answer the model itself stopped (output limit, "Shall I continue?").
  A build that fails a check is a failed build: find the cause and fix the spec.
- ChatGPT games (trains, planes, planets, building, evolution; `model` file `gpt`; planets and
  building are served but not in the games list: Reward took Planets' place on 2026-12-14): the live
  site's are built in the ChatGPT web app (its photos), not with mk-gamify; a clone's `make`
  builds them through the API.
- BUILD ORDER: games (and the base game) first, then Build It and the front page. Both show
  screenshots of the live games (`build-it/*.png`, taken by `shots.py` from the live page).
  `make` in `build-it/` retakes the shot of every game whose index.html is newer and shows the
  new model and build time. Never build Build It or the front page in parallel with the games they show.

## Rules
- Never print, echo or commit API keys.
- ADS (website only, never in the Android app; unintrusive ads may go into the website's games
  too, so installing the app is the way to no ads at all): when ads are added to any page's
  spec (`layout.txt`, `build-it/page.txt`, `about/about.txt`, ...), the spec must also say: "If
  `navigator.userAgent` contains `MultiplyByApp`, create no ad slots and load no ad script." The
  app adds `MultiplyByApp/VERSION` to its user agent (ANDROID.md, "No ads anywhere in the app");
  after the rebuild, check the page with that user agent: no ad boxes, no ad requests.
- Specs: wrap prose at about 100 columns; only code fragments and exact HTML may run longer.
- After a rebuild, run `bin/page-check.py URL ...` on every rebuilt game page and the front page:
  the acceptance checks, which since 2026-12-06 are code there and no longer in the specs
  (game.txt's ACCEPTANCE CHECKS, layout.txt's CHECKS FOR THE SITE LAYOUT, grid.md's Checks; a
  check a spec change needs goes into page-check.py, not into the spec). It covers the four sizes
  (360x640, 640x360, 768x1024, 1280x800), no page scroll, nothing cut off, the wrong-answer
  distractors (position, rank and parity), a slow link (since 2026-12-14: the question and answers
  within 3 s at 256 kbps; photos go after the game's script, gamify.md), storage, reload, RULES
  and reset, the site frame by what it does, the games grid, the game's own block and the game board. By hand: sounds and
  animations. Then play every rebuilt game page through to the finish screen with `bin/play-test.py URL ...` (a
  quarter of the answers wrong; fails on any console error or a question that stops advancing): a
  fresh build can break on its second question, which a layout check misses (a kimi front page did).
  A game whose `model` file is `gpt` (the ChatGPT games: chat-gpt-local.md, and the clone test,
  docs/clone-test.md, which builds them through the API) gets `bin/page-check.py --chatgpt`
  instead: only what ChatGPT builds pass now (since 2026-12-07 everything but the footer's exact
  words and the finish block's exact name, which are notes; since 2026-12-09 also this game's
  tile's label and where Keep playing sits); tighten it as they pass more. page-check finds the
  menu button, RULES's close button and Keep playing by what they do, not by their ids.
  Headless Chromium uses DejaVu Sans, about 15% wider than phone fonts.
- A mistake in a pushed commit is fixed by a new commit, never by rewriting history.
- Commit messages: GitHub's front page shows, beside each folder, the message of the last commit
  that touched it. Start a message with what changed, in plain words, and where a change spans
  folders split it into one commit per folder when that is natural, each message about that
  folder's part. Every top-level folder has a README.md saying what it holds (never one in
  .github/ itself: GitHub would show it instead of the main README); keep it true when a folder
  changes.
