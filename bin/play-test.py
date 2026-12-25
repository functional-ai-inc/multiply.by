#!/usr/bin/env python3
"""Play a live game page from start to the finish screen and fail on anything that goes wrong.

Usage: play-test.py URL [URL ...]      (e.g. play-test.py https://multiply.by/ https://multiply.by/blocks/)
Options: --size WxH (default 360x640), --wrong 0.25 (share of wrong answers), --seed 1,
         --max 200 (moves before giving up on reaching the end),
         --min-font 9 (smallest text allowed, in px; 0 turns the check off),
         --max-page 600 (largest page allowed, in KB; 0 turns the size checks off),
         --no-final (no you-won-WxH.png in the game's folder)

Each question is read from #question or #question-text ("7 x 8", or "56 ÷ 8" in the division game), the answer from
the #answers buttons. About a quarter of the answers are wrong on purpose (mistakes take other code
paths: corrections, retries, "Almost!" pictures). TINY TEXT: once the page has loaded and again
on its end screen, every visible piece of text must be at least --min-font px (gamify.md: NO TINY
TEXT); the page fails with the smallest offenders listed. SIZE (gamify.md: PHOTO SIZE): the page
file at most --max-page KB, each embedded image at most 80 KB, all of them together at most
330 KB, and no image embedded twice (the same data URI in two places). MENU PANEL: on a page with the site's
menu button (#menu-toggle, shown on phones), the test first opens the panel and taps an answer:
that tap must ONLY close the panel (the question and the answers stay as they were). The open panel
must be a dropdown under the bar, and the bar's GAMES, BUILD IT, SOURCE and menu button stay on screen. MENU ITEMS
(game.txt, gamify.md): the menu bar (#menu-bar, its panel included) has NO HOME and NO RESET item (the logo
and title band open the front page; RESET is the "Start this set again" button in the Rules popup), and the
page has that button outside the menu bar. SOURCE (gamify.md): a tap on #source-link (or the link worded SOURCE; href
https://multiply.by/build-it/#FOLDER, or prompt/ on games built before 2026-12-21) must leave the game
for that page, not open a popup in it. After every tap the page must move on (the
question or the answers change) within 10 s; a solved sum shown for a moment after an answer
("6 x 9 = 54") is not taken for the next question (the test waits up to 10 s for that). The page passes when it reaches its end screen (the
page shows "You Won!" (games built before 2026-12-25) or "Play again", the tile's label included) with no console errors and no uncaught exceptions during the
WHOLE game. A layout check after a rebuild is not enough: each build is a fresh page written by the
model, and a game can break on its second question (a kimi front page did). Exit status 1 if any
page fails. Prints the move, question and answers where it stopped; a screenshot is saved as
/tmp/play-test-<n>.png.
PAUSE (game.txt PAUSE): after the third answer, the "Game details" button (#pause-btn; it read
"Pause" before) must be at the end of How to Play (RULES; since 2026-12-14, a page built before
has it on the game screen, outside #answers); a tap opens the finish screen as
the finish screen with a visible "Keep playing" button and no "Finished!" or "You Won!" (its heading in the
game's own words: "Your score so far", "Test in progress", ...; owner, 2026-12-08), and saves no
best score; "Keep playing" brings back the same question;
after a second tap on it a reload opens the game on a question, not the finish screen; then the
game is played on to the end. A page built before the spec had the button passes with a note.
END SCREEN PICTURE: when a page reaches its end screen, a screenshot of it (the finish screen) is saved
in the game's own folder on this server as you-won-WxH.png (e.g. /var/www/multiply.by/monster/
you-won-360x640.png for https://multiply.by/monster/), one per screen size; --no-final skips it.
Pages that are not in a folder here (another host) get none.
"""
import build_python  # first: the venv's Python when this one lacks the build's packages
import argparse, os, random, re, sys, urllib.parse
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("urls", nargs="+")
ap.add_argument("--size", default="360x640")
ap.add_argument("--wrong", type=float, default=0.25)
ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--max", type=int, default=200)
ap.add_argument("--min-font", type=float, default=9)
ap.add_argument("--max-page", type=float, default=600)
ap.add_argument("--no-final", action="store_true")
args = ap.parse_args()
SITE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the site folder, above bin/


def final_picture(pg, url):
    """Save the end screen in the game's folder here, as you-won-WxH.png; return its path."""
    u = urllib.parse.urlparse(url)
    if args.no_final or u.hostname not in ("multiply.by", "www.multiply.by"):
        return None
    folder = os.path.join(SITE_ROOT, u.path.strip("/"))
    if not u.path.strip("/") or not os.path.isfile(os.path.join(folder, "index.html")):
        return None
    path = os.path.join(folder, f"you-won-{args.size}.png")
    pg.screenshot(path=path)
    return path

W, H = map(int, args.size.split("x"))

# The question as its SUM alone ("7 x 8", "2 x ? = 4", "56 ÷ 8"), else its whole text: a build may
# change a line beside the sum the moment an answer is tapped (Evolution's "Choose the missing
# number." becomes "The missing number is 7.", 2026-12-21), which is not the next question.
QSUM_JS = ("(e => { const t = e ? e.innerText.trim() : ''; "
           "const m = t.match(/\\d+\\s*[x×÷]\\s*(?:\\d+|\\?|_+)(?:\\s*=\\s*(?:\\d+|\\?|_+))?/); return m ? m[0] : t; })"
           "(document.querySelector('#question, #question-text'))")

STATE = """() => {
  const q = document.querySelector('#question, #question-text');
  const b = [...document.querySelectorAll('#answers button')];
  // The answer is the button's last line, leaving out its key number (1-4), which a build may
  // show above or below the answer.
  const ans = (x, i) => {
    let l = x.innerText.trim().split(String.fromCharCode(10)).map(t => t.trim()).filter(Boolean);
    if (l.length > 1) {
      const k = l.lastIndexOf(String(i + 1));  // remove ONE key line: the answer may equal it
      if (k >= 0) l.splice(k, 1);
    }
    return (l.pop() || '').trim();
  };
  return {q: QSUM, a: b.map(ans),
          enabled: b.filter(x => !x.disabled).length,
          won: (/you won|play again/i.test(document.body.innerText) || [...document.querySelectorAll('[aria-label]')].some(a => a.offsetParent && /play again/i.test(a.getAttribute('aria-label'))))};
}""".replace("QSUM", QSUM_JS)


# Visible text smaller than MIN px: elements with text of their own, shown (not display: none,
# visibility: hidden or fully transparent), with a box on the page. Returns [size, text] samples.
TINY = """min => {
  const out = [], seen = new Set();
  for (const el of document.body.querySelectorAll('*')) {
    if (['SCRIPT', 'STYLE', 'NOSCRIPT', 'TITLE'].includes(el.tagName)) continue;
    const own = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.data).join('').trim();
    if (!own) continue;
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    let shown = true;
    for (let e = el; e && e !== document.documentElement; e = e.parentElement) {
      const c = getComputedStyle(e);
      if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0) { shown = false; break; }
    }
    if (!shown) continue;
    const px = parseFloat(getComputedStyle(el).fontSize);
    const key = px + '|' + own.slice(0, 40);
    if (px < min - 0.01 && !seen.has(key)) { seen.add(key); out.push([px, own.slice(0, 40)]); }
  }
  return out.sort((a, b) => a[0] - b[0]);
}"""


def tiny(pg, where):
    if not args.min_font:
        return None
    t = pg.evaluate(TINY, args.min_font)
    if not t:
        return None
    shown = ", ".join(f"{px:g}px {txt!r}" for px, txt in t[:5])
    return f"{len(t)} text(s) under {args.min_font:g}px {where}: {shown}"


def size_check(html):
    """gamify.md's PHOTO SIZE: page, each embedded image, all images, no image twice."""
    if not args.max_page:
        return None
    import base64, collections
    out = []
    kb = len(html) / 1024
    if kb > args.max_page:
        out.append(f"page {kb:.0f} KB (limit {args.max_page:g})")
    uris = re.findall(rb"data:image/[a-z+]+;base64,[A-Za-z0-9+/=]{200,}", html)
    sizes = [len(base64.b64decode(u.split(b",", 1)[1] + b"==")) / 1024 for u in set(uris)]
    big = sorted(round(x) for x in sizes if x > 80)
    if big:
        out.append(f"{len(big)} image(s) over 80 KB: {big} KB")
    if sum(sizes) > 330:
        out.append(f"images {sum(sizes):.0f} KB together (limit 330)")
    twice = sum(n - 1 for n in collections.Counter(uris).values() if n > 1)
    if twice:
        out.append(f"{twice} image(s) embedded more than once")
    return "; ".join(out) or None


def right_answer(q):
    """The right answer to question text q ("3 x 7", "3 x ? = 21", "21 ÷ 3"), or None."""
    mf = (re.search(r"(\d+)\s*[x×]\s*(?:_+|\?)\s*=\s*(\d+)", q)
          or re.search(r"(?:_+|\?)\s*[x×]\s*(\d+)\s*=\s*(\d+)", q))
    if mf:
        return str(int(mf[2]) // int(mf[1]))
    m = re.search(r"(\d+)\s*([x×÷])\s*(\d+)", q)
    if not m:
        return None
    a, op, c = int(m[1]), m[2], int(m[3])
    return str(a // c if op == "÷" else a * c)


# A solved sum ("6 x 9 = 54"): some games show it for a moment after an answer (Evolution since
# its 2026-12 rebuild). It is not the next question: wait for that.
SOLVED_GONE = """() => { const q = document.querySelector('#question, #question-text');
  return !/\\d+\\s*[x×÷]\\s*\\d+\\s*=\\s*\\d+/.test(q ? q.innerText : '')
    || /you won|play again/i.test(document.body.innerText) || [...document.querySelectorAll('[aria-label]')].some(a => a.offsetParent && /play again/i.test(a.getAttribute('aria-label'))); }"""


def settle(pg):
    """Waits (up to 10 s) while the question shows a solved sum; returns the problem or None."""
    try:
        pg.wait_for_function(SOLVED_GONE, timeout=10000)
        return None
    except Exception:
        q = pg.evaluate("() => (document.querySelector('#question, #question-text') || {}).innerText || ''").strip()
        return f"the solved sum {q!r} stayed on screen for 10 s (no next question)"


def menu_check(pg):
    """Open the menu panel, tap an answer: the tap must only close the panel."""
    toggle = pg.locator("#menu-toggle")
    if not toggle.count() or not toggle.first.is_visible():
        return None
    before = pg.evaluate(STATE)
    try:
        toggle.first.click(timeout=5000)
    except Exception:
        on_top = pg.evaluate("""() => { const r = document.getElementById('menu-toggle').getBoundingClientRect();
          const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
          return e ? (e.id ? '#' + e.id : e.tagName.toLowerCase() + '.' + e.className) : '?'; }""")
        return f"the menu button cannot be tapped: {on_top} covers it (a popup that does not hide?)"
    pg.wait_for_timeout(300)
    if not pg.locator("#menu-panel").first.is_visible():
        return "the menu button did not open #menu-panel"
    # The open panel is a dropdown UNDER the bar; the bar keeps its buttons on screen.
    where = pg.evaluate("""() => {
      // #menu-bar is the layout's id; a page without it: the bar that holds the menu button
      const bar = (document.getElementById('menu-bar')
        || document.getElementById('menu-toggle').closest('nav, header')
        || document.querySelector('nav')).getBoundingClientRect();
      const panel = document.getElementById('menu-panel').getBoundingClientRect();
      const off = ['#games-link', '#build-it-link', '#source-link', '#menu-toggle']
        .map(sel => document.querySelector(sel)).filter(e => e && e.getClientRects().length)
        .filter(e => e.getBoundingClientRect().right > innerWidth + 0.5).map(e => e.id);
      return {below: panel.top >= bar.bottom - 1, off};
    }""")
    if not where["below"]:
        return "the open menu panel is inside the menu bar, not a dropdown under it"
    if where["off"]:
        return f"with the menu panel open, {', '.join(where['off'])} went off the screen"
    # Tap the RIGHT answer: if the tap gets through, the question surely moves on (a wrong
    # answer can leave the same question showing, and the bug would pass unseen).
    # The open panel may cover part of the answers: tap a point of the button that is really on
    # top there (as a child would), and the right one if any of it shows, else the first that does.
    right = right_answer(before["q"])
    k = before["a"].index(right) if right in before["a"] else 0
    pt = pg.evaluate("""k => {
      const bs = [...document.querySelectorAll('#answers button')];
      const spot = b => { const r = b.getBoundingClientRect();
        for (const [fx, fy] of [[.5,.5],[.15,.5],[.85,.5],[.5,.15],[.5,.85],[.15,.15],[.15,.85]]) {
          const x = r.left + r.width * fx, y = r.top + r.height * fy;
          const e = document.elementFromPoint(x, y);
          if (e && b.contains(e)) return [x, y];
        } return null; };
      return spot(bs[k]) || bs.map(spot).find(Boolean) || null;
    }""", k)
    if not pt:
        return "with the menu panel open, every answer button is covered"
    pg.mouse.click(pt[0], pt[1])
    pg.wait_for_timeout(600)
    after = pg.evaluate(STATE)
    if pg.locator("#menu-panel").first.is_visible():
        return "a tap outside the open menu panel did not close it"
    if (after["q"], after["a"]) != (before["q"], before["a"]):
        return "a tap that closed the menu panel also answered the question"
    return None


def menu_items_check(pg):
    """No HOME or RESET in the menu; the reset button ("Start this set again") is in the Rules popup."""
    found = pg.evaluate("""() => {
      const bar = document.getElementById('menu-bar');
      if (!bar) return null;
      const items = [...bar.querySelectorAll('a, button')]
        .map(e => e.textContent.trim().toUpperCase())
        .filter(t => t === 'HOME' || t === 'RESET');
      const reset = [...document.querySelectorAll('button, a')]
        .some(e => !bar.contains(e) && /start this set again/i.test(e.textContent));
      return {items, reset};
    }""")
    if found is None:
        return None
    if found["items"]:
        return f"the menu has {' and '.join(sorted(set(found['items'])))} (the spec has no HOME or RESET item)"
    if not found["reset"]:
        return "no \"Start this set again\" button outside the menu bar (it belongs in the Rules popup)"
    return None


def source_check(browser, url):
    """A tap on SOURCE (#source-link) must open the game's card on Build It
    (https://multiply.by/build-it/#FOLDER; the prompt/ page on games built before 2026-12-21),
    not a popup in the game."""
    ctx = browser.new_context(viewport={"width": W, "height": H}, has_touch=True)
    pg = ctx.new_page()
    try:
        pg.goto(url, wait_until="networkidle")
        pg.wait_for_timeout(500)
        # By its id (layout.txt), or else by its word: ChatGPT builds have dropped the id.
        link = pg.locator("#source-link")
        if link.count() == 0:
            link = pg.locator("a, button").filter(has_text=re.compile(r"^\s*SOURCE\s*$", re.I))
        if link.count() == 0:
            return "no SOURCE link (#source-link, or a link worded SOURCE)"
        href = link.first.get_attribute("href") or ""
        folder = urllib.parse.urlparse(url).path.strip("/").split("/")[-1]
        card = re.compile(r"^https://multiply\.by/build-it/#" + re.escape(folder) + "$")
        if not (card.match(href) or re.search(r"(^|/)prompt(/|\.txt)$", href)):
            return f"SOURCE points to {href!r}, not https://multiply.by/build-it/#{folder}"
        link.first.click(timeout=5000)
        try:
            pg.wait_for_url(re.compile(r"/prompt(/|\.txt)$|/build-it/#"), timeout=5000)
        except Exception:
            return ("a tap on SOURCE stayed in the game (a script or popup took it); "
                    "it must open Build It (or the prompt page)")
        return None
    finally:
        ctx.close()


VISIBLE_JS = """el => { if (!el) return false; const r = el.getBoundingClientRect();
  if (!r.width || !r.height || r.bottom <= 0 || r.top >= innerHeight) return false;
  for (let e = el; e && e !== document.documentElement; e = e.parentElement) {
    const c = getComputedStyle(e);
    if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0) return false; }
  return true; }"""


# the visible "Keep playing" button of the paused finish screen (#keep-btn, or a button or link
# with those words), or null
KEEP_JS = """() => { const v = """ + VISIBLE_JS + """;
  const k = document.querySelector('#keep-btn');
  if (v(k)) return k;
  return [...document.querySelectorAll('button, a')].find(e => /keep playing/i.test(e.innerText) && v(e)) || null; }"""


def tap_details(pg):
    """Tap "Game details" (#pause-btn): on the game screen in a page built before 2026-12-14, else
    at the end of How to Play (RULES, in the phone menu's panel). Returns a problem or None."""
    btn = pg.query_selector("#pause-btn")
    if btn.evaluate(VISIBLE_JS):
        btn.click(timeout=5000)
        return None
    toggle = pg.locator("#menu-toggle:visible")
    if toggle.count():
        toggle.first.click(timeout=5000)
        pg.wait_for_timeout(400)
    rules = pg.locator("button:visible, a:visible", has_text=re.compile(r"^\s*rules\s*$", re.I))
    if not rules.count():
        return "no RULES item to reach the Game details button"
    rules.first.click(timeout=5000)
    pg.wait_for_timeout(400)
    btn.scroll_into_view_if_needed(timeout=5000)  # How to Play may scroll on a low screen
    if not btn.evaluate(VISIBLE_JS):
        return "no visible Game details button (#pause-btn) at the end of How to Play"
    btn.click(timeout=5000)
    return None


def pause_check(pg):
    """The Pause button (game.txt PAUSE). Returns (problem, note)."""
    btn = pg.query_selector("#pause-btn")
    if not btn:
        return None, "no Pause button (#pause-btn; built before the spec had it)"
    if pg.evaluate("() => !!document.querySelector('#answers #pause-btn')"):
        return "#pause-btn is inside #answers (it must be outside)", None
    q = lambda: pg.evaluate("() => " + QSUM_JS).strip()
    best = lambda: pg.evaluate("() => Object.keys(localStorage).filter(k => /_best_score$/.test(k))")
    before = q()
    problem = tap_details(pg)
    if problem:
        return problem, None
    try:
        pg.wait_for_function(KEEP_JS, timeout=5000)
    except Exception:
        return "after Pause no finish screen with a visible \"Keep playing\" button", None
    pg.wait_for_timeout(600)
    if re.search(r"you won|^\s*(finished|perfect)!\s*$", pg.evaluate("() => document.body.innerText"), re.I | re.M):
        return "Pause shows \"Finished!\" or \"You Won!\" (it must say how far the player got)", None
    if best():
        return f"Pause saved a best score ({best()[0]})", None
    keep = pg.evaluate_handle(KEEP_JS)
    keep.as_element().click(timeout=5000)
    pg.wait_for_timeout(500)
    if pg.evaluate(KEEP_JS) or q() != before:
        return f"Keep playing did not bring back the question {before!r} (now {q()!r})", None
    problem = tap_details(pg)
    if problem:
        return problem, None
    pg.wait_for_timeout(500)
    pg.reload(wait_until="networkidle")
    pg.wait_for_timeout(500)
    if pg.evaluate(KEEP_JS) or pg.evaluate(r"() => /you won|^\s*(finished|perfect)!\s*$/im.test(document.body.innerText)") or not q():
        return "a reload after Pause did not open the game on a question", None
    return None, None


def s_won_check(pg):
    return pg.evaluate("() => (/you won|play again/i.test(document.body.innerText) || [...document.querySelectorAll('[aria-label]')].some(a => a.offsetParent && /play again/i.test(a.getAttribute('aria-label'))))")


def play(browser, url, n):
    rnd = random.Random(args.seed)
    ctx = browser.new_context(viewport={"width": W, "height": H}, has_touch=True)
    pg = ctx.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(f"exception: {e}"))
    pg.on("console", lambda m: m.type == "error" and errors.append(f"console: {m.text}"))
    resp = pg.goto(url, wait_until="networkidle")
    pg.wait_for_timeout(500)
    sized = size_check(resp.body()) if resp else None
    wrongs = 0
    problem = None
    small = [tiny(pg, "at start")]
    problem = menu_items_check(pg) or menu_check(pg) or source_check(browser, url)
    move = 0
    note = None
    for move in range(1, (0 if problem else args.max) + 1):
        problem = settle(pg)
        if problem:
            break
        if move == 4:
            try:
                problem, note = pause_check(pg)
            except Exception as e:
                problem = f"Pause check: {str(e).splitlines()[0]}"
            if problem:
                break
        s = pg.evaluate(STATE)
        if s["won"]:
            break
        # A missing-factor question ("3 x ? = 21", "? x 7 = 21", or with "__") asks for the blank.
        mf = (re.search(r"(\d+)\s*[x×]\s*(?:_+|\?)\s*=\s*(\d+)", s["q"])
              or re.search(r"(?:_+|\?)\s*[x×]\s*(\d+)\s*=\s*(\d+)", s["q"]))
        m = re.search(r"(\d+)\s*([x×÷])\s*(\d+)", s["q"])
        if mf:
            right = str(int(mf[2]) // int(mf[1]))
        elif not m:
            problem = f"no question in #question / #question-text: {s['q']!r}"
            break
        else:
            a, op, c = int(m[1]), m[2], int(m[3])
            right = str(a // c if op == "÷" else a * c)
        # A number pad (the digits and an OK, Next or Finish button, e.g. Test) instead of answer buttons:
        # tap the answer's digits, then OK.
        pad = all(str(d) in s["a"] for d in range(10)) and any(
            re.fullmatch(r"ok|enter|go|next|finish|done|submit|check|✓|✔", t, re.I) for t in s["a"])
        if not pad and right not in s["a"]:
            problem = f"the answer {right} is not among the buttons {s['a']}"
            break
        wrong = rnd.random() < args.wrong

        def answer(value):
            if pad:
                ok = next(i for i, t in enumerate(s["a"]) if re.fullmatch(r"ok|enter|go|next|finish|done|submit|check|✓|✔", t, re.I))
                for digit in value:
                    pg.locator("#answers button").nth(s["a"].index(digit)).click(timeout=5000)
                pg.locator("#answers button").nth(ok).click(timeout=5000)
            else:
                pg.locator("#answers button").nth(s["a"].index(value)).click(timeout=5000)

        if pad:
            value = str(int(right) + 1) if wrong else right
        else:
            value = next(t for t in s["a"] if t != right) if wrong else right
        try:
            answer(value)
            pg.wait_for_function(
                """old => { const q = document.querySelector('#question, #question-text');
                  const a = [...document.querySelectorAll('#answers button')].map(x => x.innerText.trim().split(String.fromCharCode(10)).pop().trim()).join('|');
                  return QSUM !== old.q || a !== old.a.join('|')
                         || (/you won|play again/i.test(document.body.innerText) || [...document.querySelectorAll('[aria-label]')].some(a => a.offsetParent && /play again/i.test(a.getAttribute('aria-label')))); }""".replace("QSUM", QSUM_JS),
                arg=s, timeout=10000)
        except Exception as e:
            if move == 1:
                # A first tap that changes nothing is a bug (a child's first answer is lost),
                # not a repeated question: no question has been answered yet.
                problem = f"the FIRST tap was ignored: {s['q']!r} {s['a']} (the page did not react)"
                break
            # The same question with the answers in the same order can come again by chance:
            # answer it right once more before calling it a freeze.
            try:
                s = pg.evaluate(STATE)
                answer(right)
                pg.wait_for_function("old => " + QSUM_JS + " !== old.q"
                                     " || (/you won|play again/i.test(document.body.innerText) || [...document.querySelectorAll('[aria-label]')].some(a => a.offsetParent && /play again/i.test(a.getAttribute('aria-label'))))",
                                     arg=s, timeout=10000)
            except Exception:
                problem = (f"FROZE at move {move}: {s['q']!r} {s['a']} after a "
                           f"{'wrong' if wrong else 'right'} answer ({str(e).splitlines()[0]})")
                break
        wrongs += wrong
        pg.wait_for_timeout(250)
    else:
        if not problem:
            problem = f"no end screen after {args.max} moves"
    if s_won_check(pg):
        pg.wait_for_timeout(1200)  # let the end screen finish appearing
        small.append(tiny(pg, "on the end screen"))
        final = final_picture(pg, url)
        if final:
            print(f"     end screen: {final}")
    small = [x for x in small if x] + ([sized] if sized else [])
    if small:
        problem = (problem + "; " if problem else "") + "; ".join(small)
    if errors:
        problem = (problem + "; " if problem else "") + f"{len(errors)} error(s), first: {errors[0]}"
    if problem:
        pg.screenshot(path=f"/tmp/play-test-{n}.png")
    ctx.close()
    print(f"{'FAIL' if problem else 'OK  '} {url}: {move} moves, {wrongs} wrong"
          + (f" -- {problem} (screenshot /tmp/play-test-{n}.png)" if problem else ", reached the end")
          + (f" ({note})" if note else ""))
    return not problem


with sync_playwright() as p:
    browser = p.chromium.launch()
    results = [play(browser, url, n) for n, url in enumerate(args.urls, 1)]
    browser.close()
sys.exit(0 if all(results) else 1)
