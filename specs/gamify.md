# Gamifying the base game

This page helps an AI model turn the multiply.by times-tables base game into a GAMIFIED version
from a short prompt.

This page is complete: three more files follow this guide, each under its name, and nothing else
needs to be opened. GAMES-GRID is the grid of the site's games, ORDERS the order of its tiles, and
BASE-PROMPT the base build instructions ("the base file"), which fully describe the base game.

## G1. The steps

If the prompt asks only for the base game, skip the customization and build BASE-PROMPT exactly as
written (with GAMES-GRID and ORDERS, which it refers to). Otherwise:

1. DESIGN: turn the prompt into a CUSTOMIZATION section (see G2). Write it out in full before any
   code: it is the design, and a game built from a vague design comes out plain. Where the prompt
   leaves something open, make a sensible choice and write it into the section.
2. BUILD (the usual result): one standalone `index.html`, built from the base build instructions
   with the CUSTOMIZATION section applied. Where they conflict, the section wins; everything the
   section doesn't mention follows the base file exactly (the deck, the wrong-answer rules, saved
   progress, the iOS sound fixes, the site frame). Also:
   - STANDALONE MEANS ONE FILE, NOT CUT OFF FROM THE SITE. Everything the game needs to PLAY is in
     the file (its pictures embedded), so it plays offline. Its links to multiply.by stay exactly
     as this guide and the games grid give them, even though they need the internet: SOURCE
     `https://multiply.by/build-it/`, the menu's links, and the games grid's tiles with their full
     `https://multiply.by/thumbnails/...` pictures. Never remove them, replace them with something
     inside the page, or make the navigation "self-contained": a game page without them is a
     broken page on the site.
   - Set `CONFIG.GAME` to the new game's short name (letters, digits, `-` and `_`), e.g.
     `pirates`. The game saves the player's progress under this name. Without a name of its own,
     it would share, and overwrite, the original game's progress. A game that is in the games
     grid's list (GAMES-GRID, "The games") uses ITS OWN row's Storage name, e.g. `friendly-monster`
     for Monster; a new game takes a name that no row uses. WHICH IT IS (CRITICAL): you are often
     building one of the listed games again, and nobody tells you so: compare the prompt with the
     rows. When it asks for the same thing as a row, it IS that game: a certificate or award is
     Reward (`certificate`), the Great Wall or China is Chinese (`wall`), arrays of dots are Dot
     Array (`dots`), a test with a number pad is Test (`test`), blocks are Block Craft
     (`blockcraft`), and so on. Take that row's Storage name exactly. Never another row's name, even for a
     game that looks alike (Monster and Evolution both ask "2 x ? = 4"): the two would read and
     overwrite each other's progress.
   - SOURCE opens THIS game's card on Build it yourself (its prompt, model and build time), for
     example https://multiply.by/build-it/#trains. Keep the base file's SOURCE link exactly as it
     is, `<a href="https://multiply.by/build-it/">`, and the site frame's script unchanged: the
     script adds `#` and the game's folder, which it reads from the page's own address, so the
     game never needs to know its folder. CRITICAL: SOURCE never points to /gamify/, gamify.md,
     `prompt/` or a prompt.txt, and never has `#` and a name of your own choosing. CRITICAL:
     SOURCE is a PLAIN LINK that the browser follows: a tap leaves the game and opens Build it
     yourself. No script handles its tap (no click listener, no `preventDefault`), and it never
     opens a popup, dialog, panel or "About this build" box inside the game, even one that shows
     the prompt or links to it.
   - NO SHARING (CRITICAL): a game has NO share icon, share menu or share button, as in the base
     file (it leaves out the SHARE slot of SITE FRAME CODE): children play here. Don't add one,
     and no "Share my results" button.
   - A sandbox without internet shows the games grid's pictures blank and can't open the links;
     that is expected and never a reason to change them (see STANDALONE above).
3. BUILD INSTRUCTIONS INSTEAD (only when the person asks for the build instructions, or the
   spec, rather than the game): one complete new `prompt.txt`, as a file named so.
   Copy the base file EXACTLY, word for word, with only these changes:
   - At the very top of the file, insert the line "Where this section conflicts with the rest
     of this file, this section wins.", then the CUSTOMIZATION section and one blank line.
   - Change the one line that starts with `- GAME: ` to the new game's short name.
   - At the very end, add GAMES-GRID and ORDERS, copied word for word from this page under their
     names: the base file refers to them, and the new file must be complete by itself.
   Don't rewrite, shorten, reorder or "fix" anything else, even the parts the section replaces: a
   dropped paragraph is a broken game. If you can run code, make the file with code instead of
   retyping the base text.

## G2. Writing the CUSTOMIZATION section

Start with this banner and an opening paragraph that says what the game is and what stays the same:

```
-------------
CUSTOMIZATION
-------------
This is <NAME>, <one sentence: what it is, for whom>, served at <address>.
It is the same game as the rest of this file (<list what is kept>) with the changes below:
<one-line list of the changes>.
```

Then:
- One section per change, each with an UPPERCASE heading. Say whether it ADDS to a rule or
  REPLACES it, naming the rule as the base file names it. For example, "WRONG ANSWERS (CRITICAL:
  replaces the whole WRONG ANSWERS rule ...)" or "SETS (replaces the four modes)".
- Always cover the NAMES: `<title>`, meta description, the title band's tagline (its text only:
  the tagline always links to the main game, https://multiply.by/), and the menu items.
- No CHECKS or test section: the site tests every build itself.

### From a short prompt to a full design

A one-line prompt leaves almost everything open. Work out a complete, concrete design before
writing, and write all of it down: the model that builds the game sees only the file.
- EVERYTHING THE PROMPT ASKS FOR (CRITICAL): list each thing the prompt asks for, in its own
  words, and design each one concretely: what is drawn, where it moves, how long it takes, what
  sound it makes. For "every right answer flies into its mouth": a copy of the tapped answer's
  number flies along a curve from the button to the mascot's mouth in about 0.5 s, the mouth
  opens as it comes and closes on it with a chomp. A game that leaves out one of the prompt's
  asks is a failed build, however good the rest is (a build skipped exactly this flight).
- Who plays? The age decides the reading level of every word on screen, button sizes and how
  loud the celebrations are. It does NOT change the table sets (see "Modes" in G4).
- What is the core reward loop? Every right answer should visibly DO something (feed a monster,
  move a rocket, grow a garden, fill a stone on a path). Tie it to the game's own events: a right
  answer, a wrong answer, a fact learned, a win. There is no streak (right answers in a row):
  young players don't follow it, and it takes their mind off the facts.
- What shows progress? A path, map or collection that fills as facts are learned. It can replace
  the progress bar and some indicators.
- What do mistakes do? For young players, keep them gentle: a friendly face, and a
  picture that teaches (rows of dots for 3 x 6). The points stay the base game's (a wrong answer
  costs 5), as How to Play says.
- What replaces things that don't fit? For example, stars from the number of mistakes instead of
  a clock for children who shouldn't be timed.
- What is dropped? Say it: "No mistakes line", "No clock". The menu is never
  changed (see "Menu" in G4: the same items as the base game).
- The look: a palette (hex colors), a font stack, the background, the mascot. Draw every picture
  as inline SVG or CSS, never emoji, giving its shapes and colors and the face for each state,
  unless the prompt asks for photo-realistic pictures (see "Photo-realistic pictures" below).
- The sound: see "Sounds that match the stages" below.

### Sounds that match the stages

(CRITICAL, unless the game's prompt asks for its own sounds: see THE PROMPT'S OWN SOUNDS below)
No background music, no ambient or looping sound, and no new kinds of sound effects
(no engine noise, horns, whooshes, animal calls, voices or noise-based sounds). The game's only
sounds are the base build instructions' own, played with `playSound(name)` from the `SOUNDS`
table: the right-answer chime (a short rising run of tones), the wrong-answer "uh-oh" and the win
tune. Keep `playSound()`, `isMutedNow()` and the iOS sound fixes exactly as the base
file gives them.

THE PROMPT'S OWN SOUNDS (the one exception): when the game's prompt asks for particular sounds
(e.g. a gulp, slurp or crunch for a right answer, or speech), make those sounds as asked, in
place of the chimes they replace, even when they are noise-based or new kinds of sound: the
prompt wins over this section. Make them in Web Audio through `getAudioCtx()` (oscillators, a
short noise buffer, filters and gain envelopes; no audio files, nothing downloaded), keep each
under 0.6 s and no louder than the base sounds, and play them only where `playSound` would, so
they too check `isMutedNow()` and keep the iOS sound fixes. Everything the prompt does not
replace stays as this section says. Write each new sound into the design.

What may change is the right-answer chime, to fit the game's STAGES:
- Divide the game into STAGES that the player can see change, tied to progress (at most 8).
  For example, Train has 4 stages, one train each (steam, diesel, high-speed rail, maglev): each
  time another quarter of the facts is learned, the picture changes to the next train, and its
  stage name and chime change with it.
- The base game plays the same chime ('correct') for every right answer. A gamified game may give
  each stage a chime of its own (more notes, or a higher starting pitch, for a later stage); within
  a stage every right answer plays the same chime. Every chime is still a short rising run of tones
  (`triangle` or `sine` notes, under 0.4 s), as in the base table.
- The chime changes at the same moment as the picture: the first right answer of a new stage plays
  the new stage's chime. Write the new `SOUNDS` entries out in full, as the base file does.
- Not louder than the base sounds; a chime must not run into the next question's.

### A picture built from 36 squares

This section applies ONLY when the prompt asks for a picture divided into 36 squares (e.g.
"divide the certificate into 36 squares and add a square for every right answer"). Every other
game builds its pictures in its own way (bricks laid on a wall, a robot put together, blocks
placed) and does not use this section. The picture is the reward: the finish screen shows it
whole.
- ONE SQUARE PER FACT: 36 squares (6 x 6) in 2 to 9, which has 36 facts, so the picture is
  complete exactly when the game is won. A mode with more facts gets one square per fact (64,
  8 x 8, in both ways; otherwise `Math.ceil(Math.sqrt(FACTS.length))` columns, the last row may
  be short).
- IT FOLLOWS THE PROGRESS BAR: the number of squares shown is the learned fraction F of the base
  game's progress bar times the number of squares, rounded, so it grows by one square with each
  right answer that learns a fact, stays put on a wrong answer, and drops back and refills
  exactly as the bar does (START OVER, RESET, a practice, a change of mode). After a reload the
  same squares show again, from the saved progress; nothing new is stored.
- THE PICTURE IS ALWAYS WHOLE UNDERNEATH: draw the finished picture once (inline SVG, or one
  photo when photo-realistic pictures are asked for) and cover it with a grid of blank tiles
  (a light paper color with a thin dashed outline, so the player sees how many are left); a
  square appears by removing its tile, with a short pop-in (under 400 ms; none under
  `prefers-reduced-motion`). Never draw the squares as separate pictures. The squares appear in a
  FIXED order, the same in every game (row by row, left to right), so the picture grows
  in a way the player can follow.
- WHERE IT GOES: the picture is the game's main picture (`#main-picture`), next to the
  question; its own grid replaces the progress picture, so there is no separate path or bar
  row. It keeps its aspect ratio and shrinks to fit at every screen size; at 360x640 a square
  may be only a few pixels across, which is fine.
- STAGES: the squares still form STAGES (at most 8, see "Sounds that match the stages"), by
  default 4, one per quarter of the squares, each with a short name ("A quarter", "Half way",
  "Almost there", "Complete!") and its own chime. THE JOURNEY on the finish screen shows the
  picture as it was at the end of each stage (a quarter, half, three quarters and all of its
  squares), made from the same picture and tiles, not new drawings.
- A NAME ON IT: when the picture carries a person's name (a certificate), use the name the
  prompt gives; a prompt that gives none gets a plain sample name, not a famous person's.
  Show it in one line that fits (shrink the font for a long name, never wrap or cut it).

### Photo-realistic pictures

This section applies ONLY when the prompt asks for photo-realistic (or "as real as possible")
pictures. Otherwise every picture is inline SVG or CSS, never emoji (see "The look" above), and
no photos are made. The result must be one index.html with every picture inside it, except the
games grid's thumbnails, which are loaded from https://multiply.by/thumbnails/ (see GAMES-GRID). How the
photo-realistic pictures are made depends on the builder:
- A builder that can make images itself (CRITICAL; for example ChatGPT, or a coding agent with an
  image model) makes REAL photo-realistic images with its image tool and embeds them as data URIs.
  SVG is NOT allowed for these pictures: no SVG drawings, no SVG "photos", no SVG stand-ins in their
  place. If an image can't be made, make it again; never fall back to SVG.
- PHOTO SIZE: each photo at most 960px across and 80 KB (WebP, or JPEG), each embedded once (reuse
  it from JavaScript, never a second copy), all photos together at most 330 KB, the whole page at
  most 600 KB. These are the sizes of the photo files: as base64 text in the page they grow by a third,
  so 330 KB of photos takes 440 KB of the page and leaves 160 KB for the game. Five photos can be about
  65 KB each, eight about 40 KB. Each `<img>` has `alt` text.
- THE GAME STARTS BEFORE THE PHOTOS ARRIVE (CRITICAL): on a slow connection a page shows only
  what has arrived, so photos placed before the game's script keep the screen an empty board
  until every photo has downloaded (over 10 seconds at 256 kbps). So the photo data comes LAST. THE ORDER at
  the end of the `<body>`: the game's own `<script>`, the site frame's `<script>`, then the photos,
  just before `</body>`: one small `<script>` per photo, in stage
  order, each storing its data URI (e.g. `STAGES[2].image = "data:image/webp;base64,..."`) and,
  if that stage is the one on screen, putting it into its `<img>`. Nothing before them holds
  photo data, and the game's script never waits for a photo: it shows the question and the
  answers at once, with the picture box empty until its photo arrives (the box keeps its size),
  and it reads a stage's photo only when it shows it (the finish screen too).
- A photo's frame fits the photo (CRITICAL): the box that holds it (e.g. `#main-picture`) has
  no background, border or shadow of its own and centers the photo (`display: flex;
  align-items: center; justify-content: center`); the `<img>` has `width: auto; height: auto;
  max-width: 100%; max-height: 100%`, and the rounded corners, border and shadow go on the
  `<img>`. So the frame is always exactly the photo's size, with no empty bands around it.
- Only a builder with no image tool (a plain chat model, for example in Google AI Studio) draws
  them in DETAILED inline SVG instead, as close to a photograph as SVG allows, as below.

SVG pictures (only for a builder with no image tool):
- Real proportions and details of the real thing (for a train: wheel arrangement, boiler, cab,
  pantograph, liveries of real eras), seen from one angle (e.g. a side view) and at one scale and
  ground line for all the pictures of the game.
- Light and depth: linear and radial gradients for curved metal and glass, a highlight and a
  shadow on every main shape, a soft shadow on the ground, a background with depth (sky gradient,
  distant hills or a city, a track that recedes).
- State each picture's shapes, colors (hex) and gradients in the design, so the building model
  doesn't fall back to a cartoon. Reuse shapes with `<defs>` and `<use>` to keep the file small.
- Parts that must line up with the picture are positioned in % of the picture box.
- No placeholders that need a later step.

Style (the house style of every multiply.by spec):
- Plain text, prose wrapped at about 100 columns. Only code fragments and exact HTML run longer.
- Bullets start with `- `. Mark rules that models tend to get wrong with `(CRITICAL)`.
- Give exact strings, exact HTML, exact colors (hex), sizes (rem/px) and timings (ms). A model
  fills any gap with defaults: a link with no stated style comes out with a blue underline. State
  link styles and the spacing between stacked lines.
- Where the logic is subtle, give the actual JavaScript line in backticks, e.g.
  `state.question = { ...fact, text: ..., answer: ... };`

## G3. The screen of a gamified game

The base screen is made for practice: a large question card, a progress bar, and a column of four
indicators (Score, Done, Mistakes, Time) on the right of the top row, above the four
answer buttons. A gamified game needs room for its mascot or world, and most of the indicators mean
little to a young player. Rearrange the screen, and state the new layout exactly (flex sizes,
heights, gaps), because the building model otherwise keeps the base layout. The answers stay the
last row of the game screen: the Game details button is not on it, but at the end of How to Play
(PAUSE: PLACE, below). What Monster does:

- DROP THE INDICATOR COLUMN. Show at most one number, such as the score as "Points", under the
  mascot. Keep the other indicator blocks in the page with `display: none`, so `update()` works
  unchanged. Replace what they told the player with pictures: a path or map for Done, stars
  for Mistakes, nothing for Time (children shouldn't be timed; the clock still runs, for the
  results line).
- USE THE SPACE RIGHT OF THE QUESTION for the mascot or the scene. The question card does not need
  the whole width: shrink it to half the row and give the other half to the mascot or the scene
  (both `flex: 1 1 0; min-width: 0`), with a 0.75rem gap. CRITICAL: the question card is EXACTLY
  HALF the width of the top row at every screen size, phones and phones held sideways included:
  never more (no `flex: 0 0 40%` or other fixed share for the picture, no `flex: 2`, no
  `min-width` on the card or its text that lets it grow), never less. Its question is the
  largest text on the screen; never a small line above or beside a picture. The question
  ("7 x 8") still fits in half, also on a 360px phone, because its font size comes from the card:
  the card is the container (`container-type: size`) and the text is in a CHILD of the card (e.g.
  `<span id="question-text">`) whose font size is in `cqw`/`cqh` (e.g. `min(22cqw, 50cqh)`).
  NEVER put the `cqw` font size on the card itself: an element's own `cqw` and `cqh` measure the
  nearest container ABOVE it (the game area), not the element, so the text came out twice too big
  and ran off both sides of the card (a build did exactly this). The mascot box is a
  centered column with the mascot, as large as fits (`flex: 1; min-height: 0; width: 100%`), and
  the Points under it.
- NAME THE MAIN PICTURE: the one element that shows the game's main picture (the mascot, the
  vehicle, the scene: an <img>, <svg> or <div>) has `id="main-picture"`, in every build. (Only
  a game published on multiply.by needs it, but it does no harm in any other.) The site
  makes its small pictures of each game (the front page's strip, the Build It page) from that
  element, so the id must not change from one build to the next. It holds only the picture: no
  labels, points or buttons over it inside the element.
- KEEP THE TOP ROW SHORT, so the answers stay big: Monster's top row is `flex: 0 0 34%` of the game
  area (40% on short screens, `max-height: 500px`). The question text still fits: its size comes
  from the card, not from the screen.
- REPLACE THE PROGRESS BAR with a progress picture of fixed height between the top row and the
  answers: Monster's PATH row (`flex: 0 0 40px`, 32px on short screens) holds 12 stones and a
  landmark; stones are `flex: 1` and at most 22px across, so they fit a 360px phone.
- From top to bottom, then: the top row (question and mascot), the progress picture, the answers
  grid, which takes the rest.
- WHITE ANSWER BUTTONS (CRITICAL): the four answer buttons have a WHITE background (#ffffff) and
  dark text, in every gamified game, whatever the theme (on a dark game screen too). No color of
  their own, no gradient, no picture behind the number: the green flash of a right answer and the
  red of a wrong one are the strongest feedback the game gives, and they only stand out against
  white. They may look "pressable": rounded corners, a soft shadow, and a 4px bottom border in a
  light gray (#d1d5db); while a button shows green or red, its border takes a darker shade of
  that color.
- BIG ANSWER NUMBERS (CRITICAL): the answer numbers are as big and bold as in the base game:
  `font-size: min(clamp(1.5rem, 8vmin, 4rem), 28cqh)` (or larger), `font-weight` 600 or more.
  A general button rule must not undo this: a build had `#game button { font: inherit }`, whose
  id outweighs `.answer { font-size: ... }`, and its answers came out at 16px in normal weight.
  So set the size on `#answers .answer` (or put no `font` in a general button rule), and check
  the COMPUTED font size of an answer, not just the CSS written for it.
- GIVE FLOATING THINGS A PLACE: words and toasts pop above the mascot or the path, never over the
  question or the answers. No floating points ("+10"): the score changes in place.
- A background of the game's own (Monster: a sky gradient, `linear-gradient(#e0f2fe, #fef9c3)`) and
  a rounded font for the game area; the site frame (title band, menu, footer) keeps its own look.
- NO TINY TEXT (CRITICAL): every piece of text is at least 9.6px at every screen size, including
  labels under pictures, captions, path or stage names, footer lines and taglines, and numbers or
  letters inside small dots or badges (stage numbers on a route line); the question and the
  answers stay the largest text on the screen. This holds inside every media query too, the short
  screen one (`max-height: 500px`) included: no `font-size` below 9.6px anywhere in the file. Text
  that doesn't fit at 9.6px is shortened or left out on small screens, never shrunk; a dot too
  small for a 9.6px number is made bigger or shows no number. Text over a photo sits on a dark
  band or shadow so it stays readable.
- At every size (360x640, 640x360, 768x1024, 1280x800) the mascot must shrink, not push the
  answers off a phone or a phone held sideways.
- SHOW THE JOURNEY ON THE FINISH SCREEN: under the game's own win lines and above the score,
  a row of small pictures, one per STAGE of the game, in order, so the player sees everything they went
  through (Train: a thumbnail of each train, steam to maglev; Monster: each form of the monster;
  Space: each planet). Use the game's own stage pictures, made smaller, not new ones (no extra
  size). Each picture about 56px tall (44px on short screens, `max-height: 500px`), the stage's
  short name under it in small text (at least 9.6px, see NO TINY TEXT) on ONE line: the name only
  (no dates, eras, places or other details: they belong in the game, not here), short enough to
  fit under its picture on a 360px phone ("Maglev", "Steam"; shorten a long one rather than wrap
  it), with `white-space: nowrap` and `text-overflow: ellipsis` as a last resort. The pictures
  are joined left to right by a thin line or small arrows; the last stage marked as reached (a check
  mark or a gold ring). Up to 5 stages are one row. With 6 or more, on screens narrower than 600px,
  they are TWO ROWS, the first half of the stages on the top row and the rest under it, in order,
  left to right (an odd number puts the extra one on the top row); on wider screens one row. A row
  never wraps by itself and never makes the overlay wider than the screen: the pictures shrink to
  fit (`flex: 1 1 0; min-width: 0`) on a 360px phone; with two rows on a short screen (`max-height:
  500px`) the pictures shrink further so the results line stays on screen. After "Practice your
  mistakes" ("Practice done!") the rows are the same.
- THE GAMES GRID ON THE FINISH SCREEN: near the end of the finish screen (and of "Practice
  done!"), after the stage pictures, the results line and any button, the games grid
  exactly as GAMES-GRID (right after this guide) describes it "On the finish screen of a
  game": no heading, all twelve of the site's games as their
  thumbnails ONLY, no names or other text on the tiles (this one with a replay badge, labelled
  "Play again": a game that is not in the list has the base file's "Play again"
  button, #again-btn, instead), 4 columns on
  phones and 6 from 640px (pure CSS, nothing scrolls sideways), in the order of ORDERS
  (after GAMES-GRID), and NO "More games" link after it (the grid already shows every game). The
  panel scrolls inside itself when it is taller than the screen; the page never does.
- THE GAME'S OWN BLOCK (when the prompt asks for one "at the bottom of the page", e.g. "Plane
  Facts"; CRITICAL: never left out, whatever the grid rules say about the end of the finish
  screen): after the games grid, the last thing on the finish screen, also on "so far". ONE COLUMN at every screen
  size: one card per row, each as wide as the panel, never two or more cards side by side. A
  card's picture is the stage's own picture shown WHOLE (`object-fit: contain` or the picture's
  own aspect ratio; never cropped to a small square) at FULL SIZE: the full width of the card
  (`width: 100%`, height from the picture's aspect ratio), above the card's text, never a small
  picture beside it, even when the prompt says "thumbnail".

## G4. What the base game provides (names to refer to)

Use the base file's own names, so the building model ties your changes to its code:

- Config: `CONFIG.GAME`, `CONFIG.MUTED`, `CONFIG.TARGET_LANGUAGE`, `CONFIG.LANGUAGE_CODE`.
- Data:
  - `RAW_DATA` holds 120 facts with ids 1 to 120 and the fields `id | text ("7 x 8") | answer
    ("56")`.
  - Never renumber or reorder them: saved progress refers to the ids. Add new facts after them,
    starting at id 121 (e.g. 2 x 10 … 10 x 10, only when the prompt asks for the 10 times table).
  - `FACTS` is the current mode's set, built only in `applyMode`.
- Modes:
  - `MODE` is 9, `'both'`, 12, 20 or one table, `'t2'` to `'t9'` (15 facts). `applyMode(mode)` sets MODE, GAME_NAME, FACTS, STORAGE_KEY, BEST_KEY and
    `document.title`. `switchMode(mode)` changes mode in place, with no page load.
  - The address picks the mode (`?both`, `?12`, `?20`, `?t2` to `?t9`). KEEP THE BASE GAME'S FOUR SETS AND ITS
    "Tables:" CHOICE EXACTLY (CRITICAL): 2–9, Both ways, Up to 12, Up to 20, with the base
    labels and note. Never drop, rename or replace them. Only when the prompt asks for another set
    (e.g. "an easy mode with 2, 5 and 10") add it as a fifth button whose label names its tables
    ("2, 5, 10", never a range such as "2–5" that it is not).
- Storage:
  - The progress key is `openlang_Math_<GAME_NAME>_progress`, where GAME_NAME is CONFIG.GAME, plus
    the mode for any mode other than the default. BEST_KEY holds the best score.
  - Everything goes through the SAFE STORAGE wrappers. A new store (e.g. a sticker collection)
    should follow the same pattern.
  - `multiply_by_history` (FACT HISTORY) is the site's, shared by every game: keep recording every
    answer in it exactly as the base game does, and never clear it.
- State and rendering:
  - There is one `state` object: `state.deck`, `state.question`, `state.choices`,
    `state.learnedIds`, `state.score`, `state.feedback`, `state.isWon`,
    `state.practice`, `state.answerLog`, and more.
  - The screen is always drawn from state by `update()`. New elements should be drawn there too.
- Flow:
  - `nextQuestion()` deals the next fact. `renderQuestion()` draws it.
  - The answer is checked against `state.choices[index]` (RIGHT ANSWER, WRONG ANSWER, MISSED
    QUESTIONS: a missed fact comes back at the end of the deck).
  - After a right answer, the next question comes 200ms later. Nothing may delay that.
- Wrong answers:
  - `wrongAnswers(fact)` returns three distractors. The rules: same parity as the answer, "SAME
    LAST DIGIT" when a factor is 10 or more, and the right answer as likely to be
    the smallest as the largest of the four wherever the numbers allow it.
  - A MISSING FACTOR question ("3 x ? = 12"; CRITICAL): the answers are factors, small numbers, so the
    base rule's candidates don't fit and this replaces its steps 1 and 2. ans = the missing factor.
    Candidates: every whole number from 1 to 12 (to 16 in Up to 12, to 24 in Up to 20) except ans,
    in BELOW and ABOVE, nearest first. When the factor shown is odd, keep only those as odd or even as
    ans; when it is even, keep them all. Not SAME LAST DIGIT (2, 22 and 32 beside 12 give it away).
    Then steps 3 and 4 as they are. For "4 x ? = 28": BELOW 6, 5, 4 and ABOVE 8, 9, 10.
- Screen:
  - The top row holds the question card, the PROGRESS BAR and the INDICATORS: `#ind-score`,
    `#ind-learned`, `#ind-mistakes` and `#ind-time`. KEEP ALL FOUR ELEMENTS
    (CRITICAL): hide the ones you don't show with `display: none`, never delete them, so
    `update()` keeps working. A build deleted them: `update()` threw on its first line that writes
    an indicator, and the game froze on its first question.
  - Below the top row, the four answer buttons are in `#answers`.
- Feedback:
  - FEEDBACK classes (green for right, red for wrong), ANIMATIONS (POP, SLIDE IN), checked
    against `REDUCED_MOTION`. No streak: no bonus points, no streak sound or celebration.
  - Sounds are tables of notes: `SOUNDS = { name: [wave, [[freq, start, dur], ...], volume] }`,
    played with `playSound(name)`, which checks `isMutedNow()`. Add a sound as one more
    entry, e.g. `nom: ['triangle', [[392, 0, 0.06], [523, 0.08, 0.1]], 0.25]`.
  - Speech, only when the prompt asks for it, uses `CONFIG.TARGET_LANGUAGE` / `LANGUAGE_CODE`,
    with the iOS fixes of SPEECH in section 7 of the base build instructions; otherwise write no
    speech code.
- Timer: `state.timerStart`, `pauseTimer()`, `resume()`, `currentPlayMs()`.
- End of a game:
  - The finish screen (the base file's "Finished!" overlay) has NO "Finished!" or "Perfect!" heading: it opens with
    ONE short line of the game's own words in the game's theme, which says it is finished (e.g. "Mission
    complete!", "Final station reached!"), never that the player won or learned something (a guess
    finishes too; with 0 mistakes it may say so: "A perfect flight!"), as big as the base heading or smaller, on one line
    on a 360px phone. Nothing above or under it: no kicker with the game's name (the title band
    already shows it) and no subtitle sentence ("All eight planets explored."); the stage pictures
    say that. "Practice done!" stays as it is. This keeps the finish screen short: at 360x640,
    with mistakes, the games grid starts on the first screen.
    Then ONE results line "Score: X · Time: T · Mistakes: M" (no best score),
    then the base file's "Play again" button (`#again-btn`: keep it and its code; it shows only when
    no tile of the grid is this game's; in a listed game the "Play again" tile starts over), then "Practice
    your mistakes" only after mistakes. It offers no other set: no next-level line and no
    "Next" button (to both ways, up to 12 or anything else); sets are chosen only in How to Play.
  - PAUSE (CRITICAL): keep the base file's "Game details" button (`#pause-btn`, `pauseGame()`,
    `keepPlaying()`, `state.paused`) exactly as it works there, so a parent, reviewer or player can
    see the finish screen, with the game's details, at any point and pick another game or keep
    playing.
    PLACE (CRITICAL): exactly where the base file puts it: at the END OF THE RULES, in its own row
    (`#pause-row`) in the How to Play panel, under the list of points and above Close. NEVER on
    the game screen (not under the answers, not in a header or progress row, not beside the
    question or the picture), so the game screen holds only the game. It is a BUTTON, never a
    text link: the base file's look (white pill, thin border), small and quiet, at least 9.6px
    text. It keeps the base file's INFO ICON (an "i" in a circle) before the words "Game
    details", and "Keep playing" keeps its PLAY ICON (a triangle), both inline SVG in the text
    color, never emoji.
    How to Play is the same in every game: keep the base file's points word for word. In the "Your
    score so far" form the game's win line is replaced by ONE short line in the game's own words
    that says how far the player got, not that the game is won (e.g. "Your journey so far",
    "Stations so far");
    the "Keep playing" button is on that line, right after it (RESULTS SO FAR in the base file:
    it wraps to directly under the line on a narrow phone); the results line and "Done: P%"
    follow, then the games grid (this game's tile labelled "Keep playing"). THE JOURNEY shows ALL the stages, so the player sees what is ahead: the ones
    reached in full color, the stage the player is at marked as reached, the ones not reached yet
    faded (`opacity: 0.4`) but whole. Every other picture of the finish screen (a finished robot,
    a sticker book) shows the player's progress so far. No win sound, no confetti, no mascot
    celebration, and the game's own saved rewards change only as play earned them.
  - PRACTICE HARD ONES runs a short practice of the player's mistakes (`weakFacts()`, ANSWER
    LOG) and ends with "Practice done!". Its button is shown only when "Mistakes" is above 0.
    In a gamified game its text is "Practice your mistakes" (it replaces the base file's
    "Practice hard ones"; the id stays `practice-btn`).
- Menu:
  - The base game has the site's menu: the logo in the title band; in the bar MUTE, the GAMES and PROGRESS
    icons, BUILD IT and SOURCE (always visible) and, on phones, the menu button whose panel holds
    GAME BOARD, PROGRESS and BUILD IT (icon and words), ABOUT, CATALOG and RULES (a popup, which holds the reset button,
    "Start this set again", which resets at ONE tap: never behind `confirm()`, which in the
    Android app always answers "cancel"; see RESET in the base file; RESET is not a menu item).
    CRITICAL: a gamified game keeps EXACTLY this menu, the same items in the same order, with the same ids and classes: it adds no item and
    drops none. A new panel (a sticker book, a garage, a map) opens from a button inside the game
    area, not from the menu bar.
  - The menu is part of the site frame: see "Site frame" below. Never rebuild it from this
    summary.
- Site frame (the SITE LAYOUT part of the file):
  - PASTE SITE FRAME CODE UNCHANGED (CRITICAL): the title band, menu bar and footer are given
    there as finished HTML, CSS and JavaScript. Paste the three blocks as they are and fill
    in only their slots: the tagline's text, the game's MUTE and RULES buttons, the SHARE slot
    left out, SOURCE's address
    (`https://multiply.by/build-it/`, as in the base file). Never rewrite, shorten, minify or restyle them, and never merge them with the
    game's own CSS or script: the game's CSS never names the frame's ids and classes (a new look
    for the game area is fine; the frame keeps its own). Four builds redrew the frame from its
    descriptions, and one broke the phone and tablet menu. (For a game
    published on multiply.by only: the site tests the frame's links and menu first.)
  - The TITLE BAND is `<h1><a id="tagline" href="https://multiply.by/"><strong>Multiply.by:</strong>
    ...</a></h1>`, sized to fit by `fitTagline()` (no share icon on a game). A gamified
    game changes the tagline's text, never its link: it always opens the main game,
    https://multiply.by/, not the gamified game itself. The tagline's text is the game's own
    name, one to three words (e.g. "Block Craft"), nothing more, so the title band fits on a phone.
  - Then the MENU BAR and the FOOTER.

## G5. Lessons learned

- Keep the game fast: celebrations run alongside play, never before the next question. Every added
  element gets `pointer-events: none` and is removed when done. Animate only `transform` and
  `opacity`. Respect REDUCED_MOTION.
- Everything the game needs stays in ONE file: nothing from any server except
  https://multiply.by/ (the base file's rule). Draw the game's own pictures with inline SVG or
  CSS, never emoji (photo-realistic pictures: see G2). The games grid on the finish screen loads its
  thumbnails from https://multiply.by/ (never emoji or drawings in their place), and the game works
  without them.
- No page scroll on the game, at any screen size. Give a rule for short screens (`max-height:
  500px`, phones held sideways). Things that take room (pictures, mascots, paths) must be able to
  shrink: `flex: 1; min-height: 0`.
- Floating or popping elements need a stated position, or they land on top of labels. For
  example: "the sticker pops up above the path".
- Overlays should be stated as opaque, or the game shows through.
- When a feature of the base game doesn't fit, drop it explicitly. When you drop the timer, say
  what replaces "Time" in the results line (monster: stars from the number of mistakes).
- Name every element id that other rules refer to. Otherwise ids may differ between
  builds (e.g. `win-overlay` / `won-overlay`).
- KEEP THE BASE AUDIO CODE EXACTLY (CRITICAL), including the start-up listener that wakes the
  sound on every `touchend`, `mousedown` and `keydown` (7. AUDIO SYSTEM). On an iPhone, sound can
  start only inside a `touchend` or `click`, not a `pointerdown`; the answers react on
  `pointerdown`, so without that listener an iPhone plays no sound at all (a build dropped it).
  New sounds go through `playSound` and `getAudioCtx`, never a second AudioContext.
- MENUS CLOSE ON `pointerdown`, NEVER ON `click` (CRITICAL): the menu panel closes on a press
  outside it through ONE `pointerdown` listener on `window` with
  `{ capture: true }` that calls `e.stopPropagation()` (SITE LAYOUT in the base build
  instructions). Never a `click` listener on `document`: the answers act on `pointerdown` and
  are `disabled` while the feedback shows, and a disabled button fires no `click`, so the menu
  would stay open and the press would answer the question (a build did exactly this).
- HIDE POPUPS WITH `hidden` (CRITICAL): every panel or overlay the game adds (a sticker book, a
  stage picture, a reward popup) is hidden like the base game's How to Play panel: with the
  `hidden` property and the base rule `[hidden] { display: none !important; }` (HIDING in the
  base build instructions), never with a class that a later `display: flex` rule overrides. A
  build did that: its How to Play panel could not be closed and covered the whole game.
- The code must RUN, not just parse. An error inside `update()` fires after every answer and
  freezes the game on its first question. One that got through: setting an attribute by
  assigning to a call, `el.title = el.getAttribute('aria-label') = text` ("Invalid left-hand side
  in assignment" at run time). Set each attribute in a statement of its own, with
  `el.setAttribute('aria-label', text)`.
- Bigger, more visual reworkings come out better from the strongest models.
