# Gamifying the base game

This page helps an AI model turn the multiply.by times-tables base game into a GAMIFIED version
from a short prompt.

The base game itself is fully described by its Base Build Instructions, which follow this guide.

## G1. The steps

1. DESIGN: turn the prompt into a CUSTOMIZATION section (see G2). Write it out in full before any
   code: it is the design, and a game built from a vague design comes out plain. Where the prompt
   leaves something open, make a sensible choice and write it into the section.
2. BUILD (the usual result): one standalone `index.html`, built from the base build instructions
   with the CUSTOMIZATION section applied. Where they conflict, the section wins; everything the
   section doesn't mention follows the base file exactly (the deck, the wrong-answer rules, saved
   progress, the iOS sound fixes, the site frame). Also:
   - Set `CONFIG.GAME` to the new game's short name (letters, digits, `-` and `_`), e.g.
     `monster`. The game saves the player's progress under this name. Without a name of its own,
     it would share, and overwrite, the original game's progress.
   - SOURCE opens THIS game's own prompt: the page `prompt/` published next to the game's
     `index.html` (it shows the game's prompt.txt). Use exactly the relative link
     `<a href="prompt/">`, which works wherever the game is published. CRITICAL: SOURCE never
     points to /gamify/, gamify.md or the base game's `https://multiply.by/base/prompt/`, even
     though those are the files you were given. (If the base file already points SOURCE to an
     address ending in `/prompt/` inside a game's folder, such as
     `https://multiply.by/trains/prompt/`, keep that address.) CRITICAL: SOURCE is a PLAIN LINK
     that the browser follows: a tap leaves the game and opens the prompt page. No script handles
     its tap (no click listener, no `preventDefault`), and it never opens a popup, dialog, panel or
     "About this build" box inside the game, even one that shows the prompt or links to it.
   - SHARING: never write the game's own address into the page; you don't know where it will be
     published. The share icon in the title band shares https://multiply.by/build-it/ with the
     site's message, the same on every page (SHARE THE SITE): keep it exactly. There is no
     "Share my results" button: don't add one.
3. BUILD INSTRUCTIONS INSTEAD (only when the person asks for the build instructions, or the
   spec, rather than the game): one complete new `prompt.txt`, as a file named so.
   Copy the base file EXACTLY, word for word, with only these changes:
   - At the very top of the file, insert the line "Where this section conflicts with the rest
     of this file, this section wins.", then the CUSTOMIZATION section and one blank line.
   - Change the one line that starts with `- GAME: ` to the new game's short name.
   - Change the one SOURCE link, `https://multiply.by/base/prompt/`, to the relative link
     `prompt/` (the game's own prompt page, published next to its `index.html`).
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
  replaces the whole WRONG ANSWERS rule ...)" or "SETS (replaces the three modes)".
- Always cover the NAMES: `<title>`, meta description, the title band's tagline (its text only:
  the tagline always links to the main game, https://multiply.by/), and the menu items. Not the share links or the share icon's message: they stay as the base
  file has them (SHARING, above).
- End with a `CHECKS` section of extra acceptance checks. These are added to section 11
  (ACCEPTANCE CHECKS) of the base file.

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
  answer, a wrong answer, a fact learned, a streak, a win.
- What shows progress? A path, map or collection that fills as facts are learned. It can replace
  the progress bar and some indicators.
- What do mistakes do? For young players, keep them gentle: no lost points, a friendly face, and
  a picture that teaches (rows of dots for 3 x 6).
- What replaces things that don't fit? For example, stars from the number of mistakes instead of
  a clock for children who shouldn't be timed.
- What is dropped? Say it: "No mistakes line", "No clock". The menu is never
  changed (see "Menu" in G4: the same items as the base game).
- The look: a palette (hex colors), a font stack, the background, the mascot. Draw every picture
  as inline SVG, CSS or emoji, giving its shapes and colors and the face for each state, unless
  the prompt asks for photo-realistic pictures (see "Photo-realistic pictures" below).
- The sound: see "Sounds that match the stages" below.

### Sounds that match the stages

(CRITICAL, unless the game's prompt asks for its own sounds: see THE PROMPT'S OWN SOUNDS below)
No background music, no ambient or looping sound, and no new kinds of sound effects
(no engine noise, horns, whooshes, animal calls, voices or noise-based sounds). The game's only
sounds are the base build instructions' own: the STREAK CHIME, sequences of rising tones played
with `playSound(name, semitones)` from the `SOUNDS` table, plus the base wrong-answer "uh-oh" and
win tune, unchanged. Keep `playSound()`, `isMutedNow()` and the iOS sound fixes exactly as the base
file gives them.

THE PROMPT'S OWN SOUNDS (the one exception): when the game's prompt asks for particular sounds
(e.g. a gulp, slurp or crunch for a right answer, or speech), make those sounds as asked, in
place of the chimes they replace, even when they are noise-based or new kinds of sound: the
prompt wins over this section. Make them in Web Audio through `getAudioCtx()` (oscillators, a
short noise buffer, filters and gain envelopes; no audio files, nothing downloaded), keep each
under 0.6 s and no louder than the base sounds, and play them only where `playSound` would, so
they too check `isMutedNow()` and keep the iOS sound fixes. Everything the prompt does not
replace stays as this section says. Write each new sound into the design, and add a check for it.

What may change is how those rising sequences fit the game's STAGES:
- Divide the game into STAGES that the player can see change, tied to progress (at most 8).
  For example, Train has 4 stages, one train each (steam, diesel, high-speed rail, maglev): each
  time another quarter of the facts is learned, the picture changes to the next train, and its
  stage name and chime change with it.
- Adjust the NUMBER and LENGTH of the rising sequences to the stages. The base game climbs 12
  semitones, then switches between the three-note ('correct') and four-note ('correct2') chime.
  A gamified game may, for example, give each stage a chime of its own (more notes, or a higher
  starting pitch, for a later stage), or set the length of a climb to match a stage. Every chime is
  still a short rising run of tones (`triangle` or `sine` notes, under 0.4 s), as in the base table.
- The chime changes at the same moment as the picture: the first right answer of a new stage plays
  the new stage's chime. Write the new `SOUNDS` entries out in full, as the base file does.
- Not louder than the base sounds; a chime must not run into the next question's.

### Photo-realistic pictures

This section applies ONLY when the prompt asks for photo-realistic (or "as real as possible")
pictures. Otherwise every picture is inline SVG, CSS or emoji (see "The look" above), and no
photos are made. The result must be one index.html with every picture inside it. How the
photo-realistic pictures are made depends on the builder:
- A builder that can make images itself (CRITICAL; for example ChatGPT, or a coding agent with an
  image model) makes REAL photo-realistic images with its image tool and embeds them as data URIs.
  SVG is NOT allowed for these pictures: no SVG drawings, no SVG "photos", no SVG stand-ins in their
  place. If an image can't be made, make it again; never fall back to SVG.
- PHOTO SIZE: each photo at most 960px across and 80 KB (WebP, or JPEG), each embedded once (reuse
  it from JavaScript, never a second copy), all photos together at most 450 KB, the whole page at
  most 600 KB. Each `<img>` has `alt` text.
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
- Animation stays in CSS or SVG on top: steam puffs, a rising pantograph, speed lines, a moving
  background. Parts that must line up with the picture are positioned in % of the picture box.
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

The base screen is made for practice: a large question card, a progress bar, and a column of five
indicators (Score, Streak, Learned, Mistakes, Time) on the right of the top row, above the four
answer buttons. A gamified game needs room for its mascot or world, and most of the indicators mean
little to a young player. Rearrange the screen, and state the new layout exactly (flex sizes,
heights, gaps), because the building model otherwise keeps the base layout. What Monster does:

- DROP THE INDICATOR COLUMN. Show at most one number, such as the score as "Points", under the
  mascot. Keep the other indicator blocks in the page with `display: none`, so `update()` works
  unchanged. Replace what they told the player with pictures: a path or map for Learned, stars
  for Mistakes, nothing for Time (children shouldn't be timed; the clock still runs for the best
  score).
- USE THE SPACE RIGHT OF THE QUESTION for the mascot or the scene. The question card does not need
  the whole width: shrink it to half the row and give the other half to the mascot or the scene
  (both `flex: 1 1 0; min-width: 0`), with a 0.75rem gap. CRITICAL: the question card is AT LEAST
  HALF the width of the game area at every screen size, phones and phones held sideways included,
  and its question is the largest text on the screen; never a small line above or beside a
  picture. The question ("7 x 8") still fits in half, also on a 360px phone, because its font size
  comes from the card. (Monster gives the question about 60%: question card `flex: 1`, MONSTER
  BOX `flex: 0 0 40%`.) The mascot box is a
  centered column with the mascot, as large as fits (`flex: 1; min-height: 0; width: 100%`), and
  the Points under it.
- NAME THE MAIN PICTURE: the one element that shows the game's main picture (the mascot, the
  vehicle, the scene: an <img>, <svg> or <div>) has `id="main-picture"`, in every build. The site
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
- GIVE FLOATING THINGS A PLACE: the floating points ("+13") rise from just right of the Points
  number (`position: absolute; left: 100%`), not over it; words and toasts pop above the mascot
  or the path, never over the question or the answers.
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
- Check the layout at every size in G6: the mascot must shrink, not push the answers off a
  360x640 phone or a phone held sideways (640x360).
- SHOW THE JOURNEY ON THE "YOU WON!" SCREEN: under "You Won!" and above the score, a row of
  small pictures, one per STAGE of the game, in order, so the player sees everything they went
  through (Train: a thumbnail of each train, steam to maglev; Monster: each form of the monster;
  Space: each planet). Use the game's own stage pictures, made smaller, not new ones (no extra
  size). Each picture about 56px tall (44px on short screens, `max-height: 500px`), the stage's
  short name under it in small text (at least 9.6px, see NO TINY TEXT), joined left to right by a
  thin line or small arrows; the last stage marked as reached (a check mark or a gold ring). Up to
  5 stages are one row. With 6 or more, on screens narrower than 600px, they are TWO ROWS, the
  first half of the stages on the top row and the rest under it, in order, left to right (an odd
  number puts the extra one on the top row); on wider screens one row. A row never wraps by itself
  and never makes the overlay wider than the screen: the pictures shrink to fit (`flex: 1 1 0;
  min-width: 0`) on a 360px phone; with two rows on a short screen (`max-height: 500px`) the
  pictures shrink further so the score and buttons stay on screen. After "Practice hard ones"
  ("Practice done!") the rows are the same.
- THE GAMES GRID ON THE "YOU WON!" SCREEN: at the end of the "You Won!" panel (and of "Practice
  done!"), after the stage pictures, the score, the buttons and their lines, the games grid
  exactly as "grid: the games grid of Multiply.by" describes it "On the 'You Won!' screen of a
  game" (that file comes right after this guide at https://multiply.by/gamify/, and is also at
  https://multiply.by/grid/prompt/): "Play another game", all twelve of the site's games with
  their thumbnails (this one marked "Play again"), three to a row, in the order of ORDERS
  (https://multiply.by/orders.txt, which comes after the grid file at https://multiply.by/gamify/),
  and NO "More games" link after it (the grid already shows every game). The panel scrolls inside
  itself when it is taller than the screen; the page never does.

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
  - `MODE` is 9, 12 or 20. `applyMode(mode)` sets MODE, GAME_NAME, FACTS, STORAGE_KEY, BEST_KEY and
    `document.title`. `switchMode(mode)` changes mode in place, with no page load.
  - The address picks the mode (`?both`, `?12`, `?20`). KEEP THE BASE GAME'S FOUR SETS AND ITS
    "Tables:" CHOICE EXACTLY (CRITICAL): 2–9, Both ways, Up to 12, Up to 20, with the base
    labels and note. Never drop, rename or replace them. Only when the prompt asks for another set
    (e.g. "an easy mode with 2, 5 and 10") add it as a fifth button whose label names its tables
    ("2, 5, 10", never a range such as "2–5" that it is not).
- Storage:
  - The progress key is `openlang_Math_<GAME_NAME>_progress`, where GAME_NAME is CONFIG.GAME, plus
    the mode for any mode other than the default. BEST_KEY holds the best score.
  - Everything goes through the SAFE STORAGE wrappers. A new store (e.g. a sticker collection)
    should follow the same pattern.
- State and rendering:
  - There is one `state` object: `state.deck`, `state.question`, `state.choices`,
    `state.learnedIds`, `state.score`, `state.streak`, `state.feedback`, `state.isWon`,
    `state.practice`, `state.answerLog`, and more.
  - The screen is always drawn from state by `update()`. New elements should be drawn there too.
- Flow:
  - `nextQuestion()` deals the next fact. `renderQuestion()` draws it.
  - The answer is checked against `state.choices[index]` (RIGHT ANSWER, WRONG ANSWER, MISSED
    QUESTIONS: a missed fact comes back at the end of the deck).
  - After a right answer, the next question comes 200ms later. Nothing may delay that.
- Wrong answers:
  - `wrongAnswers(fact)` returns three distractors. The rules: same parity as the answer, "SAME
    LAST DIGIT" when a factor is 10 or more, within the mode's range, and the right answer spread
    evenly over the four positions.
- Screen:
  - The top row holds the question card, the PROGRESS BAR and the INDICATORS: `#ind-score`,
    `#ind-streak`, `#ind-learned`, `#ind-mistakes` and `#ind-time`. KEEP ALL FIVE ELEMENTS
    (CRITICAL): hide the ones you don't show with `display: none`, never delete them, so
    `update()` keeps working. A build deleted them: `update()` threw on its first line that writes
    an indicator, and the game froze on its first question.
  - Below the top row, the four answer buttons are in `#answers`.
- Feedback:
  - FEEDBACK classes (green for right, red for wrong), ANIMATIONS (POP, FLOATING POINTS,
    `celebrateStreak()`), all checked against `REDUCED_MOTION`.
  - Sounds are tables of notes: `SOUNDS = { name: [wave, [[freq, start, dur], ...], volume] }`,
    played with `playSound(name, semitones)`, which checks `isMutedNow()`. Add a sound as one more
    entry, e.g. `nom: ['triangle', [[523, 0, 0.06], [392, 0.08, 0.1]], 0.25]`.
  - Speech uses `CONFIG.TARGET_LANGUAGE` / `LANGUAGE_CODE`, with the iOS fixes of section 7 of
    the base build instructions.
- Timer: `state.timerStart`, `pauseTimer()`, `resume()`, `currentPlayMs()`.
- End of a game:
  - The "You Won!" overlay: the score, best score, "Your time", the `win-buttons` (Play Again,
    "Practice hard ones"). It offers no other set: no next-level line and no
    "Next" button (to both ways, up to 12 or anything else); sets are chosen only in How to Play.
  - PRACTICE HARD ONES runs a short practice of the player's mistakes, or of the four hardest
    facts after a game with none (`weakFacts()`, ANSWER LOG), and ends with "Practice done!".
- Menu:
  - The base game has the site's menu: the logo in the title band; in the bar MUTE, the GAMES icon,
    BUILD IT and SOURCE (always visible) and, on phones, the menu button whose panel holds
    GAME BOARD (icon and words), ABOUT and RULES (a popup, which holds the reset button,
    "Start this set again"; RESET is not a menu item). CRITICAL: a gamified game keeps EXACTLY
    this menu, the same items in the same order, with the same ids and classes: it adds no item and
    drops none. A new panel (a sticker book, a garage, a map) opens from a button inside the game
    area, not from the menu bar.
  - Copy the menu's HTML and CSS from MENU BAR, PHONES and WIDER SCREENS in the SITE LAYOUT part
    of the base file (near its end): read that part in full before writing the menu, never rebuild
    the menu from this summary.
    Three things models get wrong (CRITICAL):
    - GAME BOARD is the panel's second item (`class="menu-item panel-only"`: the four blue squares
      and the words GAME BOARD) on phones. On tablets and computers the panel's items sit in the
      bar's row and this one is HIDDEN (`#menu-panel .panel-only { display: none; }`): a game's
      row reads MUTE, ABOUT, RULES, then the GAME BOARD button (icon and words, as WIDER SCREENS
      gives it), BUILD IT and SOURCE. There is no HOME item and no RESET item.
    - On tablets and computers the four squares and the words GAME BOARD are ONE outlined button,
      like BUILD IT and SOURCE (the `#games-link` CSS in WIDER SCREENS): never the icon and the
      words as plain text, which read as two separate items.
    - The logo (the red "x") and the GAMES icon (four rounded squares filled #3b82f6) are the exact
      SVGs given there, not redrawn; the menu button (three lines) is the LAST item of the bar, at
      its right end.
- Site frame (the SITE LAYOUT part of the file):
  - The TITLE BAND is `<h1><a id="tagline" href="https://multiply.by/"><strong>Multiply.by:</strong>
    ...</a></h1>`, sized to fit by `fitTagline()`, with the share icon and share menu. A gamified
    game changes the tagline's text, never its link: it always opens the main game,
    https://multiply.by/, not the gamified game itself.
  - Then the MENU BAR and the FOOTER.

## G5. Lessons learned

- Keep the game fast: celebrations run alongside play, never before the next question. Every added
  element gets `pointer-events: none` and is removed when done. Animate only `transform` and
  `opacity`. Respect REDUCED_MOTION.
- Everything the game needs stays in ONE file: nothing from any server except
  https://multiply.by/ (the base file's rule). Draw the game's own pictures with inline SVG, CSS
  and emoji (photo-realistic pictures: see G2). The games grid on "You Won!" loads its thumbnails
  from https://multiply.by/ (never emoji or drawings in their place), and the game works without
  them.
- No page scroll on the game, at any screen size. Give a rule for short screens (`max-height:
  500px`, phones held sideways). Things that take room (pictures, mascots, paths) must be able to
  shrink: `flex: 1; min-height: 0`.
- Floating or popping elements need a stated position, or they land on top of labels. For
  example: "+10 rises from just right of the Points number".
- Overlays should be stated as opaque, or the game shows through.
- When a feature of the base game doesn't fit, drop it explicitly, including its checks. When you
  drop the timer, say what replaces "Your time" (monster: stars from the number of mistakes).
- Name every element id that other rules or checks refer to. Otherwise ids may differ between
  builds (e.g. `win-overlay` / `won-overlay`).
- KEEP THE BASE AUDIO CODE EXACTLY (CRITICAL), including the start-up listener that wakes the
  sound on every `touchend`, `mousedown` and `keydown` (7. AUDIO SYSTEM). On an iPhone, sound can
  start only inside a `touchend` or `click`, not a `pointerdown`; the answers react on
  `pointerdown`, so without that listener an iPhone plays no sound at all (a build dropped it).
  New sounds go through `playSound` and `getAudioCtx`, never a second AudioContext.
- MENUS CLOSE ON `pointerdown`, NEVER ON `click` (CRITICAL): the share menu and the menu panel
  close on a press outside them through ONE `pointerdown` listener on `window` with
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

## G6. Checks to write into the CHECKS section

Write these into the CHECKS section as requirements for the finished page, and tell the building
model there, exactly: "These checks describe what the finished page must do. Do not run them or
test the page in a browser: deliver the file as soon as it is written. The site tests every page
itself." A chat model with a browser otherwise plays the whole game through before answering, and
can stall there.

- At phone (360x640), phone sideways (640x360), tablet (768x1024) and laptop (1280x800) sizes: no
  console errors, nothing cut off, no page scroll.
- A whole game can be played: right and wrong answers, the wrong-answer choices (their positions
  and parity), every new animation, the "You Won!" screen, and each mode or set.
- The game's main picture is the element with `id="main-picture"`, visible during play.
- Each thing the prompt asks for is in the page and can be seen during play, as designed (e.g.
  the right answer flying into the mascot's mouth).
- How to Play shows the base game's "Tables:" choice with its four sets: 2–9, Both ways, Up to
  12, Up to 20.
- After Close, the How to Play panel and every other popup are really gone (`hidden`), and the
  answers and the menu take taps again.
- No text smaller than 9.6px at any of the four sizes, during play or on the "You Won!" screen.
- No uncaught error at any point of a whole game. Nothing is assigned to a function call
  (`getAttribute(...) = ...`): attributes are set with `setAttribute`.
- The "You Won!" screen shows one small picture per stage, in order: one line at 360px for up to 5
  stages, two lines (top row first) for 6 or more; nothing cut off at 360x640 or 640x360, with the
  title band and menu still usable above it.
- At the end of the "You Won!" panel, the games grid: "Play another game", all twelve games
  (this one with a check badge and "Play again") three to a row (one sideways row at 640x360),
  and no "More games" link after them, reached by scrolling the panel; the page itself does not
  scroll.
- Each new feature has a check of its own, stated as something a tester can see, e.g. "after 12
  facts are learned, the first stage of the path is full and confetti falls".
- The page keeps the base game's `touchend` / `mousedown` / `keydown` audio listener, unchanged,
  so sound works on an iPhone.
- With the menu panel open, a press on an answer closes the panel and does nothing else: it
  does not answer and does not start the timer.
- The four answer buttons are white (#ffffff) during play, at every size; only a right (green)
  or wrong (red) answer colors them, and only while that shows.
- The only sounds are the rising chimes, the wrong-answer "uh-oh" and the win tune: no background
  music, no other sound. At each new stage the chime changes with the picture. MUTE silences all.
  The one exception: sounds the game's prompt asks for replace the ones they name (see "Sounds
  that match the stages"); MUTE silences them too.
