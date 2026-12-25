#!/usr/bin/env python3
"""Make the front page's strip picture for a game: open it on a 412 x 732 phone screen, answer sixteen
questions right (as shots.py), then take a picture of the game's MAIN PICTURE only (the locomotive,
the monster, ...), fit it to 5:4 and save it at 200 x 160, or at the size given (the big
icons of the game board and Build It, GAME-icon.webp: 824 x 660, the same picture).
The Makefile makes a thumbnail only when thumbnails/GAME-thumbnail.png is missing, so a hand-made
one put there is kept; delete a file to make it again.
Usage: thumbs.py GAME OUT.png [WIDTH HEIGHT]"""
import io, os, re, sys
from PIL import Image
from playwright.sync_api import sync_playwright

# The main picture of each game (a CSS selector), chosen by looking at each live page; how it
# fits 5:4 ("cover": cropped around its centre; "contain": whole, the sides filled with the colour
# of its top-left corner; "trim": only its dark marks, e.g. Dot Array's dots, on white); and how
# many right answers come first. A game listed here uses its entry even if it has #main-picture.
MAIN = {
    # The photo alone (not its box, which leaves white above and below), at the last stage: the
    # maglev (29 of the 36 facts learned; the game ends at 36).
    "trains": ("#train-img", "cover", 30),
    # Munch as the Professor, the last stage (27 of the 36 facts learned): the 2026-12-08 build
    # draws the Reader's satchel strap (16 answers) as a red line across the face.
    "monster": ("#main-picture", "contain", 30),
    "dino": ("#top-row svg", "cover", 16),
    # the robot whole: the 18th right answer finishes the third robot; the 2026-12-15 build shows
    # the next robot's outline within 0.3 s, so the picture is taken at once (NO_WAIT)
    "robot": ("#main-picture", "contain", 18),
    "planes": ("#aircraft-photo", "contain", 16),
    "planets": ("#planet-image", "cover", 16),
    "reward": ("#main-picture", "contain", 32),  # the certificate, 32 of its 36 squares
    "chinese": ("#wall-svg", "cover", 30),
    "blocks": ("#world-svg", "cover", 16),
    "base": ("#top-row", "contain", 16),  # the question box and the indicator column
    "dots": ("#main-picture", "trim", 1),  # the dots and both labels, the jar hidden
}
# Pictured straight after the last answer, without the usual pauses (the game moves on fast).
NO_WAIT = {"robot"}
SEED = int(os.environ.get("THUMB_SEED", "1"))
# Parts that float over the main picture but belong to it (kept when the floats are hidden).
KEEP = {"dots": "#split-labels, #block-labels"}  # the 2026-12-15 build: #block-labels
# Parts of the main picture to hide first (dark marks that "trim" would keep).
HIDE = {"dots": "#jar-layer, #shelf, #drain-layer, #pipe-layer, #main-picture .pool, #main-picture .jar-slot,"
                " #jar-wrap, #jar-slot, #pipe, #pipe-flow, .pipe, .pipe-flow, #sparkles,"
                " #jar-svg > rect:first-of-type"}  # (the pipe of the 2026-12-25 build)
# The board's frame (dark, so "trim" would keep it), drawn without its outline.
NO_STROKE = {"dots": "#main-picture > rect:first-child"}
# The same frame when it is the CSS border of the box around the picture (the 2026-12-23 build):
# its colour and rounded corners taken off (the border stays, so nothing moves).
NO_BORDER = {"dots": "#array-box, .array-box, #main-picture"}
game, out = sys.argv[1], sys.argv[2]
W, H = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (200, 160)
if W > 200:
    # The big icon of Dot Array has the jar on the right of the dots (JAR: taken on its own).
    # Each build names it its own way (the 2026-12-07 build: #jar-wrap beside the dots; the
    # 2026-12-15 build: #jar in #jar-side; the 2026-12-23 build: an svg #jar in #jar-slot): the first the page has is taken.
    JAR = {"dots": [".jar-slot .main-jar", "#jar-wrap svg", "#jar .jar-svg", "svg#jar", "svg.jar", "#jar-svg"]}
    # The plane's photo alone, without its card; the base game's question card alone (it has no
    # other picture), without the indicator column.
    MAIN["planes"] = ("#main-picture img", "cover", 16)
    # The photo alone in these too, filling the picture (without its border and rounded corners).
    MAIN["trains"] = ("#main-picture img", "cover", 30)
    MAIN["evolution"] = ("#main-picture img", "cover", 16)
    MAIN["base"] = ("#question", "contain", 16)
else:
    JAR = {}
# The strip picture of these games: only this part of the main picture (left, top, right, bottom,
# as fractions of it), so the small picture shows the subject big (Robot: the robot and its
# platform, not the whole workshop).
ZOOM = {"robot": (0.09, 0.22, 0.91, 0.84)} if W <= 200 else {}
with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 412, "height": 732}, device_scale_factor=3,
                              has_touch=True)
    pg = ctx.new_page()
    if W > 200:
        # The same questions every time (a seeded Math.random), so a big icon is the same picture
        # each time it is made (Dot Array: 5 x 5 and 5 x 2).
        pg.add_init_script("""(() => { let s = %d;
          Math.random = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); })()""" % SEED)
    site = os.environ.get("SITE", "https://multiply.by").rstrip("/")  # serve-local sets it
    pg.goto(f"{site}/{game}/", wait_until="networkidle")
    pg.wait_for_timeout(500)
    # A game not in MAIN names its picture as gamify.md asks: id="main-picture".
    selector, fit, answers = MAIN.get(game, ("#main-picture", "cover", 16))
    answers = int(os.environ.get("THUMB_ANSWERS", answers))
    for move in range(answers):
        q = pg.locator("#question, #question-text").first.inner_text().strip()
        # "7 x 8", or a missing factor ("9 x ? = 81", "? x 9 = 81", or with "__"), as play-test.py.
        mf = (re.search(r"(\d+)\s*[x×]\s*(?:_+|\?)\s*=\s*(\d+)", q)
              or re.search(r"(?:_+|\?)\s*[x×]\s*(\d+)\s*=\s*(\d+)", q))
        m = re.search(r"(\d+)\s*[x×]\s*(\d+)", q)
        if not (mf or m):
            sys.exit(f"{game}: move {move + 1}: no question found in {q!r}")
        answer = str(int(mf[2]) // int(mf[1])) if mf else str(int(m[1]) * int(m[2]))
        buttons = pg.locator("#answers button")
        # Each button's answer: its last line, without its key number (1-4), as play-test.py.
        texts = pg.evaluate("""() => [...document.querySelectorAll('#answers button')].map((x, i) => {
          let l = x.innerText.trim().split(String.fromCharCode(10)).map(t => t.trim()).filter(Boolean);
          if (l.length > 1) { const k = l.lastIndexOf(String(i + 1)); if (k >= 0) l.splice(k, 1); }
          return (l.pop() || '').trim(); })""")
        ok = r"ok|enter|go|next|finish|done|submit|check|✓|✔"
        if all(str(d) in texts for d in range(10)) and any(re.fullmatch(ok, t, re.I) for t in texts):
            # A number pad (Test): tap the answer's digits, then OK.
            for digit in answer:
                buttons.nth(texts.index(digit)).click()
            buttons.nth(next(i for i, t in enumerate(texts) if re.fullmatch(ok, t, re.I))).click()
        elif pg.locator("#pad, #keypad").count():
            pg.keyboard.type(answer)
            pg.keyboard.press("Enter")
        else:
            buttons.nth(texts.index(answer)).click()
        try:  # the same question can come twice in a row: then just answer it again
            pg.wait_for_function("q => (document.getElementById('question') || document.getElementById('question-text')).innerText.trim() !== q",
                                 arg=q, timeout=5000)
        except Exception:
            pass
        if not (game in NO_WAIT and move == answers - 1):
            pg.wait_for_timeout(700)
    if game not in NO_WAIT:
        pg.wait_for_timeout(3000 if game == "dots" else 1500)
    # A build made from the current gamify.md marks its main picture with id="main-picture".
    # A MAIN selector that the page no longer has (the game was rebuilt) gives way to it too.
    if (game not in MAIN or not pg.locator(selector).count()) and pg.locator("#main-picture").count():
        selector = "#main-picture"
    # Hide whatever floats over the picture (labels, badges, points), but not the picture itself,
    # what is inside it, or what it sits in.
    pg.evaluate("""([sel, keep]) => {
      const main = document.querySelector(sel), m = main.getBoundingClientRect();
      for (const e of document.body.querySelectorAll('*')) {
        if (e === main || main.contains(e) || e.contains(main)) continue;
        if (keep && e.closest(keep)) continue;
        const pos = getComputedStyle(e).position;
        if (pos !== 'absolute' && pos !== 'fixed' && pos !== 'sticky') continue;
        const r = e.getBoundingClientRect();
        if (r.right > m.left && r.left < m.right && r.bottom > m.top && r.top < m.bottom)
          e.style.visibility = 'hidden';
      }
    }""", [selector, KEEP.get(game, "")])
    if game in HIDE:
        pg.evaluate("s => document.querySelectorAll(s).forEach(e => e.style.visibility = 'hidden')",
                    HIDE[game])
    pg.wait_for_timeout(200)
    if game in NO_STROKE:
        pg.evaluate("s => document.querySelectorAll(s).forEach(e => e.style.stroke = 'none')",
                    NO_STROKE[game])
    if game in NO_BORDER:
        pg.evaluate("""s => document.querySelectorAll(s).forEach(e => {
          e.style.borderColor = 'transparent'; e.style.borderRadius = '0'; e.style.overflow = 'visible';
          e.style.background = '#fff'; e.style.boxShadow = 'none'; })""", NO_BORDER[game])
    pg.wait_for_timeout(200)
    if W > 200 and selector == "#main-picture img":
        pg.evaluate("""s => { const e = document.querySelector(s);
          e.style.borderRadius = '0'; e.style.border = '0'; e.style.boxShadow = 'none'; }""", selector)
    shot = Image.open(io.BytesIO(pg.locator(selector).first.screenshot())).convert("RGB")
    jar = None
    jar_sel = next((s for s in JAR.get(game, []) if pg.locator(s).count()), None)
    if jar_sel:
        # The jar alone, with its pink fill (the slot it sits in made visible again).
        pg.evaluate("s => { document.querySelectorAll(s).forEach(e => e.style.visibility = 'visible'); }",
                    "#main-picture .jar-slot, #jar-slot, #jar-wrap, #jar-side, #jar, " + jar_sel)
        jar = Image.open(io.BytesIO(pg.locator(jar_sel).first.screenshot())).convert("RGB")
        # Only the jar: the page's light background around it (its box is taller, for the
        # hidden part of the fill) becomes white, and the picture is cut to what is left.
        bg = jar.getpixel((jar.width - 1, jar.height - 1))
        jar = jar.point(lambda v: v)  # a copy
        px = jar.load()
        for y in range(jar.height):
            for x in range(jar.width):
                if max(abs(a - b) for a, b in zip(px[x, y], bg)) < 12 and min(px[x, y]) > 200:
                    px[x, y] = (255, 255, 255)
        box = jar.convert("L").point(lambda v: 255 if v < 245 else 0).getbbox()
        jar = jar.crop(box) if box else jar
    browser.close()

# (Off since the 2026-12-25 build, whose photo has clouds and mountains below the plane, not plain sky.)
if game == "planes" and W > 200 and fit == "contain":
    # The photo's rounded corners and border cut off, so the sky fills the sides above and below.
    i = round(0.05 * shot.height)
    shot = shot.crop((i, i, shot.width - i, shot.height - i))
    # The photo's top and bottom rows drawn out into 5:4 (sky above and below, no seam).
    w, h = shot.size
    nh = round(w * H / W)
    if nh > h:
        top = (nh - h) // 2
        canvas = Image.new("RGB", (w, nh))
        # (blurred sideways: one stretched row of pixels shows as streaks)
        soft = lambda row, bh: row.resize((max(1, w // 40), 1), Image.BOX).resize((w, bh), Image.BILINEAR)
        canvas.paste(soft(shot.crop((0, 0, w, 3)), top), (0, 0))
        canvas.paste(soft(shot.crop((0, h - 3, w, h)), nh - h - top), (0, top + h))
        canvas.paste(shot, (0, top))
        shot = canvas
    fit = "cover"
if game == "trains":
    # The photo's rounded corners and the light line along its top and bottom edges cut off.
    i = round(0.02 * shot.height)
    shot = shot.crop((i, i, shot.width - i, shot.height - i))
fill = None
w, h = shot.size
if game in ZOOM:
    l, t, r, b = ZOOM[game]
    shot = shot.crop((round(l * w), round(t * h), round(r * w), round(b * h)))
    w, h = shot.size
if fit == "trim":
    # Only the dark marks (the dots and their labels), with a margin, centred on white.
    box = shot.convert("L").point(lambda v: 255 if v < 90 else 0).getbbox()
    if box:
        m = round(0.12 * max(box[2] - box[0], box[3] - box[1]))
        marks = shot.crop(box)
        if jar:
            # The jar on the right of the dots, its bottom level with theirs, 60% of their height,
            # a margin apart.
            jh = round(0.6 * marks.height)
            jar = jar.resize((round(jar.width * jh / jar.height), jh), Image.LANCZOS)
            gap = round(0.15 * marks.width)
            both = Image.new("RGB", (marks.width + gap + jar.width, marks.height), "white")
            both.paste(marks, (0, 0))
            both.paste(jar, (marks.width + gap, marks.height - jar.height))
            marks = both
        shot = Image.new("RGB", (marks.width + 2 * m, marks.height + 2 * m), "white")
        shot.paste(marks, (m, m))
        w, h = shot.size
    fit = "contain"
if fit == "contain":
    # The whole picture, centred on a 5:4 canvas of its corner colour.
    cw, ch = max(w, round(h * W / H)), max(h, round(w * H / W))
    canvas = Image.new("RGB", (cw, ch), fill or shot.getpixel((2, 2)))
    canvas.paste(shot, ((cw - w) // 2, (ch - h) // 2))
    shot, w, h = canvas, cw, ch
# Crop to 5:4 around the centre (cover), then size to W x H. A game in LEFT is cropped from that
# fraction of its width instead (Trains: the maglev photo is very wide, and the centre cuts off the
# train's nose, which in the 2026-12-25 build's photo is at the left edge).
LEFT = {"trains": 0}
if w / h > W / H:
    nw = round(h * W / H)
    x = min(round(LEFT[game] * w), w - nw) if game in LEFT else (w - nw) // 2
    shot = shot.crop((x, 0, x + nw, h))
else:
    nh = round(w * H / W)
    shot = shot.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
shot = shot.resize((W, H), Image.LANCZOS)
if W > 200:  # a big icon: WebP (photographs keep their colours; a tenth of a PNG's size)
    shot.save(out, "WEBP", quality=80, method=6)
    print(f"{game}: {out}")
    sys.exit()
# 256 colours: half the size or less, no visible loss at this size.
shot.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(
    out, "PNG", optimize=True)
print(f"{game}: {out}")
