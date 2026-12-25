#!/usr/bin/env python3
"""Check a built page against the site's acceptance checks, which are no longer in the prompts.

Usage: page-check.py URL [URL ...]   (a game: https://multiply.by/robot/; the game board: https://multiply.by/)
Options: --only NAME[,NAME]   run only these checks (names as printed)
         --chatgpt            the ChatGPT acceptance check (below)

Until 2026-12-06 the specs ended with check lists (game.txt "ACCEPTANCE CHECKS", layout.txt "CHECKS
FOR THE SITE LAYOUT", grid.md "Checks") that every model had to read and was told not to run. They
are here now, as code, and the prompts only say what to build. Run it after every rebuild, with
play-test.py (which plays a game to the end: console errors, a question that stops advancing, Game
details and Keep playing, the menu panel's closing tap, no HOME or RESET item, SOURCE, tiny text,
page size). frame-check.py only notes how far the frame's code differs from layout.txt.

THE SITE FRAME (every page; since 2026-12-07 the gate, while frame-check.py only notes how far the
frame's code differs from layout.txt): checked by what it does, whatever its ids or colours:
  frame      two links to https://multiply.by/ (logo/title, GAME BOARD), BUILD IT to /build-it/,
             every item of the open menu panel on the screen,
             PROGRESS to /progress/ in the bar (a note while missing),
             SOURCE to the page's prompt/ (on a game https://multiply.by/build-it/#FOLDER);
             at the four sizes nothing in the title band or menu
             bar cut off, past the page column's edge or overlapping, the title not cut; the footer "Copyright (c) YEAR by
             Functional AI Inc. Published under the MIT License."; on a phone the menu button
             shows ABOUT (and RULES on a game) and Escape closes it; MUTE changes on a tap; on a
             page that is not a game, the share button gives a working way to share
             https://multiply.by/ (until 2026-12-24 /build-it/: a note), on a computer and on a phone: the share sheet with it,
             or a Copy link that copies it (owner, 2026-12-07); no share sheet on a phone, or a
             share menu without WhatsApp .. Email, is only a note. A GAME has no share button
             (owner, 2026-12-21: children play there); a game built before with one: a note.

A GAME page (it has #answers) gets:
  layout     at 360x640, 640x360, 768x1024 and 1280x800: the page does not scroll either way; the
             question, the four answers and the footer are whole on screen, the question's text
             inside its card; the "Game details" button (#pause-btn) is the only one and is
             not on the game screen (since 2026-12-14 at the end of How to Play; a page built
             before, with it on the game screen: a note)
  requests   nothing is loaded from any host but multiply.by (data: and blob: are fine)
  offline    the file saved to disk and opened as file:// with the network cut: a question shows and
             a right answer moves on, no uncaught exceptions
  answers    60 questions with ?20: one right answer, four different ones, the right one equally
             often the smallest .. largest and in each of the four places, and all four ending in
             the same digit when a factor is 10 or more
  timing     the next question shows soon after a right answer (within 0.2 s, allowing 0.5 s);
             a wrong answer keeps the question about 2 s (still there at 1.5 s, gone by 3.5 s)
  wrong      a wrong answer: score -5 (below 0 too), mistakes +1, learned unchanged   [needs `state`]
  timer      no timer before the first touch                                          [needs `state`]
  modes      36 facts with no argument, 64 with ?both, 48 with ?12, 116 with ?20       [needs `state`]
  slow       on a slow link (256 kbps, 600 ms; a phone on a slow VPN) the question and the four
             answers show within 3 s of opening the page, before the photos have all arrived
             (gamify.md; Evolution took 11 s with its photos before its script, 2026-12-14)
  storage    with localStorage throwing, the game loads and plays with no errors
  history    a wrong answer adds "0", and a right answer "1", to its fact ("3x7", smaller factor
             first) in the site-wide key multiply_by_history (a note if missing)
  reload     score, learned facts and mistakes survive a reload                       [needs `state`]
  rules      RULES opens How to Play, with the Game details button (#pause-btn) at its end (a page
             built before the move: skipped); after its close button (Close, ×, Keep playing, OK, ...)
             an answer takes the tap again;
             "Start this set again" (#reset-btn) restarts the set: score, learned, mistakes 0
  details    (a page built before the button: a note) "Game details" (in How to Play, or on the
             game screen in a page built before 2026-12-14) opens the finish screen as
             "so far" (in the game's own words: a visible Keep playing and no "You Won!"; owner,
             2026-12-08) with the results line on one line at 360px, and the games grid as grid.md
             describes it (below)
A NUMBER PAD instead of the four answer buttons (Test: the digits 0-9 and an OK key): answers
are typed digit by digit and sent with the OK key; answers and the 2 s wrong-answer feedback of
timing are not checked (notes), nor the count of four answer buttons.
A page whose `state` is not a global (a game that wraps its code) skips the [needs `state`]
checks with a note.

THE GAMES GRID (grid.md, finish screen; since 2026-12-07, before that a sideways strip), at the
four sizes: 12 a.game-tile, 4 columns below 640px and 6 from 640px, nothing scrolls sideways,
every tile with an <img> from https://multiply.by/thumbnails/...-thumbnail.png (no emoji or
drawings instead), each picture box 5:4 and as wide as its tile, NO text on the tiles, each link's
aria-label the game's short name, this game's tile labelled "Keep playing", no heading over the
grid and no "More games" link; when the game's prompt.txt asks for a block "NAME", NAME is on the
finish screen. On "so far", the Keep playing button (#keep-btn, or any button or link that
says Keep playing) is on the heading's line (or, on a narrow phone, directly under it), above the
results line.

THE GAME BOARD (a page with .game-tile and no #answers): 12 tiles; 2 columns at 360px, 3 at 768px,
4 at 1280px; no sideways scroll; each picture box 5:4, from build-it/*-icon.webp or dino.svg; the
score line with seeded storage: Dot Array "Best: 990 · Mistakes: 3" whole on one line, a game with
progress and no best score "Correct: 8 · Mistakes: 2", an unplayed game an empty line at the same
height; a tap on a tile saves its key in multiply_last_game. Since 2026-12-24: Base Game and Test
last, all tiles in one grid with no heading between them; the first four pictures not lazy; the grid at least 850px at 1000x700.

THE CHATGPT CHECK (--chatgpt, since 2026-12-07): a game whose `model` file is `gpt`, built in the
ChatGPT web app (docs/chat-gpt-local.md) or through the API (the clone test, docs/clone-test.md),
is held to what the latest of them passes (evolution, 2026-12-07): every check above except
four, which are only notes: the footer's exact words (ChatGPT writes "Copyright (c) 2026 by
Functional AI Inc. MIT License."), the exact name of the prompt's block (it wrote "Evolution
Facts" for "Evolution Facts and Theories"), this game's tile's label and where the Keep
playing button sits (Planes, 2026-12-09: the tile "Planes", not "Keep playing"; the game's own
Keep playing and Play again buttons under the results). The slow check is a failure here too
(2026-12-14): the ChatGPT games are the ones with photos, so it is there for them. Tighten it (remove a line from CHATGPT_NOTES) when ChatGPT
builds pass more.

NOT CHECKED HERE (look by hand when they change): the sounds and the right-answer animations,
reduced motion, the installed app.
Exit status 1 if any page fails.
"""
import build_python  # first: the venv's Python when this one lacks the build's packages
import argparse, os, re, sys, tempfile, urllib.parse, urllib.request
from collections import Counter
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("urls", nargs="+")
ap.add_argument("--only", default="")
ap.add_argument("--chatgpt", action="store_true")
args = ap.parse_args()
# failures that --chatgpt reports as notes (see THE CHATGPT CHECK above)
CHATGPT_NOTES = [r"^frame: .*no footer \"Copyright", r"^details: .*the prompt's block .* is not on the finish screen",
                 r"^details: .*this game's tile is labelled",
                 r"^details: .*the Keep playing button is (not on the heading's line|below the results line)"]
ONLY = set(filter(None, args.only.split(",")))
SLOW_KBPS, SLOW_RTT, SLOW_LIMIT = 256, 600, 3  # the slow check: a slow phone VPN (2026-12-14)
SIZES = [(360, 640), (640, 360), (768, 1024), (1280, 800)]

# The question as its SUM alone ("7 x 8", "2 x ? = 4", "56 ÷ 8"), else its whole text: a build may
# change a line beside the sum the moment an answer is tapped (Evolution's "Choose the missing
# number." becomes "The missing number is 7.", 2026-12-21), which is not the next question.
QSUM_JS = ("(e => { const t = e ? e.innerText.trim() : ''; "
           "const m = t.match(/\\d+\\s*[x×÷]\\s*(?:\\d+|\\?|_+)(?:\\s*=\\s*(?:\\d+|\\?|_+))?/); return m ? m[0] : t; })"
           "(document.querySelector('#question, #question-text'))")

STATE_JS = """() => {
  const q = document.querySelector('#question, #question-text');
  const b = [...document.querySelectorAll('#answers button')];
  const ans = (x, i) => {
    let l = x.innerText.trim().split(String.fromCharCode(10)).map(t => t.trim()).filter(Boolean);
    if (l.length > 1) { const k = l.lastIndexOf(String(i + 1)); if (k >= 0) l.splice(k, 1); }
    return (l.pop() || '').trim();
  };
  let s = null;
  try { if (typeof state !== 'undefined') s = JSON.parse(JSON.stringify(state)); } catch (e) {}
  return {q: QSUM, a: b.map(ans), s};
}""".replace("QSUM", QSUM_JS)


# A NUMBER PAD (Test): the digits 0-9 and a key that sends the answer, instead of four answer
# buttons; an answer is typed digit by digit, then sent (as play-test.py does)
PAD_SEND = r"ok|enter|go|next|finish|done|submit|check|✓|✔"


def is_pad(s):
    return all(str(d) in s["a"] for d in range(10)) and any(re.fullmatch(PAD_SEND, t, re.I) for t in s["a"])


def right_answer(q):
    mf = (re.search(r"(\d+)\s*[x×]\s*(?:_+|\?)\s*=\s*(\d+)", q)
          or re.search(r"(?:_+|\?)\s*[x×]\s*(\d+)\s*=\s*(\d+)", q))
    if mf:
        return str(int(mf[2]) // int(mf[1]))
    m = re.search(r"(\d+)\s*[x×]\s*(\d+)", q)
    return str(int(m[1]) * int(m[2])) if m else None


def factors(q):
    m = re.search(r"(\d+)\s*[x×]\s*(\d+)", q)
    return (int(m[1]), int(m[2])) if m else None


def learned(s):
    return len(s.get("learnedIds") or []) if s else None


class Page:
    """One browser page with its console errors and outside requests."""

    def __init__(self, browser, w=360, h=640, init=None, offline=False, phone=False):
        extra = {"is_mobile": True, "has_touch": True} if phone else {}
        self.ctx = browser.new_context(viewport={"width": w, "height": h}, **extra)
        if init:
            self.ctx.add_init_script(init)
        if offline:
            self.ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith("file:") else r.abort())
        self.pg = self.ctx.new_page()
        self.errors, self.outside = [], set()
        self.pg.on("pageerror", lambda e: self.errors.append(f"exception: {e}"))
        self.pg.on("console", lambda m: m.type == "error" and "net::ERR" not in m.text
                   and "Failed to load resource" not in m.text and self.errors.append(m.text[:200]))
        self.pg.on("request", self._req)

    def _req(self, r):
        u = urllib.parse.urlparse(r.url)
        if u.scheme in ("http", "https") and u.hostname not in ("multiply.by", "www.multiply.by", "localhost", "127.0.0.1"):
            self.outside.add(u.hostname)

    def open(self, url):
        self.pg.goto(url, wait_until="load")
        self.pg.wait_for_timeout(400)
        return self

    def st(self):
        return self.pg.evaluate(STATE_JS)

    def tap(self, i, wait_change=True):
        before = self.st()
        self.pg.locator("#answers button").nth(i).click(timeout=5000)
        if not wait_change:
            return
        for _ in range(60):
            self.pg.wait_for_timeout(100)
            now = self.st()
            if (now["q"], now["a"]) != (before["q"], before["a"]):
                return now
        raise AssertionError(f"the question did not move on after a tap ({before['q']!r})")

    def key_for(self, value):
        """The index of the button that gives the answer value: its answer button; on a number pad,
        value's digits are typed first and the index is the key that sends them."""
        s = self.st()
        if not is_pad(s):
            if value not in s["a"]:
                raise AssertionError(f"no right answer to {s['q']!r} among {s['a']}")
            return s["a"].index(value)
        for d in value:
            self.pg.locator("#answers button").nth(s["a"].index(d)).click(timeout=5000)
        return next(i for i, t in enumerate(s["a"]) if re.fullmatch(PAD_SEND, t, re.I))

    def tap_right(self):
        return self.tap(self.key_for(right_answer(self.st()["q"])))

    def tap_wrong(self):
        """The index of a wrong answer's button (on a pad: a wrong answer typed, then its send key)."""
        s = self.st()
        r = right_answer(s["q"])
        if is_pad(s):
            return self.key_for(str(int(r) + 1))
        return [i for i, a in enumerate(s["a"]) if a != r][0]

    def visible_click(self, pattern):
        """Click the visible button or link whose text matches pattern; on phones open the menu panel first."""
        rx = re.compile(pattern, re.I)
        for attempt in range(2):
            for el in self.pg.locator("button, a, [role=button]").all():
                try:
                    if el.is_visible() and rx.fullmatch(el.inner_text().strip()):
                        el.click(timeout=3000)
                        self.pg.wait_for_timeout(400)
                        return True
                except Exception:
                    pass
            # The frame code's menu button, or (a redrawn frame) any button labelled as the menu,
            # as the frame check finds it: the frame is checked by what it does, not its ids.
            t = self.pg.locator("#menu-toggle:visible")
            if not t.count():
                t = self.pg.locator("button[aria-label*=menu i]:visible:not([aria-label*=share i])")
            if attempt == 0 and t.count() and t.first.is_visible():
                t.first.click()
                self.pg.wait_for_timeout(300)
        return False

    def close(self):
        self.ctx.close()


def boxes_inside(pg):
    return pg.evaluate("""() => {
      const out = [], W = innerWidth, H = innerHeight, se = document.scrollingElement;
      if (se.scrollHeight > H + 1) out.push('the page scrolls down (' + se.scrollHeight + ' > ' + H + ')');
      if (se.scrollWidth > W + 1) out.push('the page scrolls sideways (' + se.scrollWidth + ' > ' + W + ')');
      const whole = (e, name) => { if (!e) { out.push(name + ' missing'); return; }
        const r = e.getBoundingClientRect();
        if (r.top < -1 || r.left < -1 || r.bottom > H + 1 || r.right > W + 1 || !r.width)
          out.push(name + ' not whole on screen'); };
      const q = document.querySelector('#question, #question-text');
      whole(q, 'the question');
      if (q && q.textContent.trim()) {  // the text itself inside its card (a cqw size on the card
        const g = document.createRange(); g.selectNodeContents(q);  // measures the game area)
        const t = g.getBoundingClientRect(), c = q.getBoundingClientRect();
        const v = t.height / 4;  // the line box is taller than the digits: a quarter of it may stick out
        if (t.left < c.left - 1 || t.right > c.right + 1 || t.top < c.top - v || t.bottom > c.bottom + v)
          out.push('the question text runs out of its card (' + Math.round(t.width) + 'x' +
                   Math.round(t.height) + ' in ' + Math.round(c.width) + 'x' + Math.round(c.height) + ')');
      }
      const b = document.querySelectorAll('#answers button');
      const pad = [...'0123456789'].every(d => [...b].some(e => e.innerText.trim() === d));
      if (b.length !== 4 && !pad) out.push(b.length + ' answer buttons, not 4');
      b.forEach((e, i) => whole(e, 'answer ' + (i + 1)));
      whole(document.querySelector('#footer, footer'), 'the footer');
      return out;
    }""")


GRID_JS = """() => {
  // the tiles by what they are, whatever their class (ChatGPT's Trains, 2026-12-25: a.tile, and this
  // game's own a <button>): links or buttons with one of the games' thumbnails in them
  const out = []; let tiles = [...document.querySelectorAll('a.game-tile')];
  if (tiles.length < 12) tiles = [...document.querySelectorAll('a, button')].filter(e => e.querySelector('img[src*="/thumbnails/"]'));
  if (!tiles.length) return ['no games grid (no links with the site thumbnails)'];
  if (tiles.length !== 12) out.push(tiles.length + ' tiles, not 12');
  const grid = tiles[0].parentElement, gr = grid.getBoundingClientRect();
  const cols = new Set(tiles.map(t => Math.round(t.getBoundingClientRect().left))).size;
  const want = innerWidth < 640 ? 4 : 6;
  if (cols !== want) out.push(cols + ' columns, not ' + want + ' (4 below 640px, 6 from 640px)');
  if (grid.scrollWidth > grid.clientWidth + 1) out.push('the grid scrolls sideways');
  if (gr.width > grid.parentElement.getBoundingClientRect().width + 1) out.push('the grid is wider than its panel');
  if (document.scrollingElement.scrollWidth > innerWidth + 1) out.push('the page scrolls sideways');
  const NAMES = ['Monster', 'Trains', 'Dinosaurs', 'Robot Workshop', 'Planes', 'Planets', 'Chinese',
                 'Block Craft', 'Evolution', 'Test', 'Dot Array', 'Base Game', 'Reward'];
  const me = tiles.find(t => t.href ? new URL(t.href, location.href).pathname === location.pathname
    : (t.querySelector('img') || t).outerHTML.includes('/thumbnails/' + location.pathname.split('/')[1] + '-thumbnail'));
  let noPic = 0, badSrc = [], badBox = [], text = [], badLabel = [];
  tiles.forEach(t => {
    const img = t.querySelector('img');
    if (!img) { noPic++; return; }
    if (t !== me && !/^https:\\/\\/multiply\\.by\\/thumbnails\\/[a-z]+-thumbnail\\.png$/.test(img.getAttribute('src') || ''))
      badSrc.push((img.getAttribute('src') || '').slice(0, 60));
    const r = img.getBoundingClientRect(), tr = t.getBoundingClientRect();
    if (Math.abs(r.height - r.width * 0.8) > 1.5 || r.width < tr.width - 6) badBox.push(Math.round(r.width) + 'x' + Math.round(r.height));
    const own = t.innerText.replace(/\\s+/g, ' ').trim();
    if (own) text.push(own);
    const label = (t.getAttribute('aria-label') || '').trim();
    if (t !== me && !NAMES.includes(label)) badLabel.push(label || '(none)');  // this game's: below
  });
  if (noPic) out.push(noPic + ' tile(s) with no picture (emoji or drawings instead?)');
  if (badSrc.length) out.push('pictures not from multiply.by/thumbnails/: ' + badSrc.slice(0, 3).join(', '));
  if (badBox.length) out.push('picture boxes not 5:4 or not as wide as the tile: ' + badBox.slice(0, 3).join(', '));
  if (text.length) out.push('text on the tiles (pictures only): ' + text.slice(0, 3).map(x => JSON.stringify(x)).join(', '));
  if (badLabel.length) out.push("aria-labels not the games' short names: " + badLabel.slice(0, 3).map(x => JSON.stringify(x)).join(', '));
  if (/\\p{Extended_Pictographic}/u.test(grid.innerText)) out.push('emoji in the grid');
  if (!me) out.push('no tile for this game');
  else if (!/keep playing/i.test(me.getAttribute('aria-label') || '')) out.push("this game's tile is labelled " + JSON.stringify(me.getAttribute('aria-label')) + ", not 'Keep playing'");
  const prev = grid.previousElementSibling;
  if (prev && /^H[1-6]$/.test(prev.tagName)) out.push('a heading over the grid: ' + JSON.stringify(prev.innerText.trim()));
  const box = grid.closest('[id$=overlay], [role=dialog], section, div') || document.body;
  if ([...box.querySelectorAll('h1,h2,h3,h4,a')].some(e => e.offsetParent && /^\\s*more games\\s*$/i.test(e.innerText)))
    out.push("a 'More games' heading or link");
  // "Keep playing" on the heading's line (or directly under it on a narrow phone), above the results
  // #keep-btn, or (a build that named it otherwise) the visible button or link saying Keep playing,
  // outside the games grid: checked by what it does (owner, 2026-12-09)
  const vis = e => e && e.offsetParent;
  const kb = vis(document.getElementById('keep-btn')) ? document.getElementById('keep-btn')
    : [...document.querySelectorAll('button, a')].find(e => vis(e) && !grid.contains(e) && /^\\W*keep playing\\W*$/i.test(e.innerText.trim()));
  const head = [...document.querySelectorAll('h1,h2,h3')].find(e => e.offsetParent && /so far/i.test(e.innerText));
  const res = document.getElementById('win-results');
  if (!kb || !kb.offsetParent) out.push('no visible Keep playing button (#keep-btn) on the so-far screen');
  else if (head) {
    const k = kb.getBoundingClientRect(), hd = head.getBoundingClientRect();
    const beside = k.top < hd.bottom && k.bottom > hd.top, under = k.top >= hd.bottom - 1 && k.top - hd.bottom < 24;
    if (!(beside || (innerWidth < 640 && under))) out.push("the Keep playing button is not on the heading's line" + (innerWidth < 640 ? ' or directly under it' : ''));
    if (res && res.offsetParent && k.top > res.getBoundingClientRect().top) out.push('the Keep playing button is below the results line');
  }
  return out;
}"""


FRAME_JS = r"""top => {
  // The site frame by what it does (layout.txt), whatever its ids, colours or code: a redrawn
  // frame passes if it works (owner, 2026-12-07: function over cosmetics).
  const out = [], W = innerWidth, here = location.href;
  const shown = e => { const r = e.getBoundingClientRect(); if (!r.width || !r.height) return false;
    for (let x = e; x && x !== document.documentElement; x = x.parentElement) { const c = getComputedStyle(x);
      if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0) return false; } return true; };
  const abs = a => { try { return new URL(a.getAttribute('href'), here); } catch (e) { return null; } };
  const links = [...document.querySelectorAll('a[href]')].filter(shown);
  const to = test => links.filter(a => { const u = abs(a); return u && test(u); });
  // a code comment outside its <script> or <style> is page text, read aloud by screen readers (Test, 2026-12-25)
  const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = tw.nextNode());) if (!n.parentElement.closest('script,style,pre,code,textarea,template')
      && /\/\*|\*\/|SITE FRAME/.test(n.textContent)) out.push('code as page text: ' + n.textContent.trim().slice(0, 60));
  const site = u => /^(www\.)?multiply\.by$/.test(u.hostname);
  if (to(u => site(u) && u.pathname === '/').length < 2) out.push('no logo/title link and GAME BOARD link to https://multiply.by/ (two links to /)');
  if (!to(u => site(u) && u.pathname === '/build-it/').length) out.push('no visible BUILD IT link to https://multiply.by/build-it/');
  const dir = here.replace(/[?#].*$/, '').replace(/[^/]*$/, '');
  // SOURCE: the page's prompt/, or on a game its card on Build It (https://multiply.by/build-it/#FOLDER,
  // the frame's script adds the #FOLDER; since 2026-12-21).
  const folder = (new URL(dir).pathname.match(/^\/([^/]+)\/$/) || [])[1];
  if (!to(u => u.href.replace(/[?#].*$/, '') === dir + 'prompt/' || /\/prompt\/?$/.test(u.pathname) && u.pathname.startsWith(new URL(dir).pathname)
      || folder && site(u) && u.pathname === '/build-it/' && u.hash === '#' + folder).length)
    out.push("no visible SOURCE link to this page's prompt/ (or, on a game, to https://multiply.by/build-it/#FOLDER)");
  // the title band and menu bar: everything visible above the page's content
  const bar = [...document.querySelectorAll('a, button, h1')].filter(e => shown(e) && e.getBoundingClientRect().bottom <= top + 1);
  for (const e of bar) { const r = e.getBoundingClientRect();
    if (r.left < -1 || r.right > W + 1) out.push('cut off at the screen edge: ' + JSON.stringify((e.innerText || e.getAttribute('aria-label') || e.id).trim().slice(0, 30))); }
  const h1 = bar.find(e => e.tagName === 'H1');
  if (h1 && h1.scrollWidth > h1.clientWidth + 1) out.push('the title is cut off');
  // ... nor past the page column's edges (a game's column is narrower than a computer's screen:
  // the one-row menu stuck out of a 600px column at 1280x800, 2026-12-15). The column: the
  // title's outermost box below <body>.
  let col = h1;
  while (col && col.parentElement && col.parentElement !== document.body) col = col.parentElement;
  if (col) { const c = col.getBoundingClientRect();
    for (const e of bar) { const r = e.getBoundingClientRect();
      if (r.left < c.left - 1 || r.right > c.right + 1) out.push('past the page column\'s edge: ' + JSON.stringify((e.innerText || e.getAttribute('aria-label') || e.id).trim().slice(0, 30))); } }
  const items = bar.filter(e => e.tagName !== 'H1');
  for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
    const a = items[i], b = items[j]; if (a.contains(b) || b.contains(a)) continue;
    const r = a.getBoundingClientRect(), q = b.getBoundingClientRect();
    if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 2 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 2)
      out.push('overlapping: ' + [a, b].map(e => JSON.stringify((e.innerText || e.getAttribute('aria-label') || e.id).trim().slice(0, 20))).join(' and '));
  }
  const foot = (document.body.innerText || '').replace(/\s+/g, ' ');
  if (!/Copyright \(c\) 20\d\d by Functional AI Inc\. Published under the MIT License\./.test(foot)) out.push('no footer "Copyright (c) YEAR by Functional AI Inc. Published under the MIT License."');
  return [...new Set(out)];
}"""

CONTENT_TOP = """() => { const e = document.querySelector('#question, #question-text, a.game-tile, main');
  return e ? e.getBoundingClientRect().top : innerHeight; }"""
SHARE_NAMES = ["WhatsApp", "Facebook", "X", "Bluesky", "LinkedIn", "Reddit", "Email", "Copy link"]


def frame_checks(browser, url, game, notes=None):
    """The frame's behaviour: links, title band and menu bar at four sizes, phone menu, share, mute."""
    out = []
    notes = notes if notes is not None else []
    for w, h in SIZES:
        p = Page(browser, w, h).open(url)
        out += [f"{w}x{h}: {x}" for x in p.pg.evaluate(FRAME_JS, p.pg.evaluate(CONTENT_TOP))]
        # PROGRESS (layout.txt, since 2026-12-21): always in the bar. A page built before has
        # none: a note until it is rebuilt.
        if not p.pg.evaluate("""top => [...document.querySelectorAll('a[href]')].some(a => {
            const r = a.getBoundingClientRect(); return a.offsetParent && r.width && r.bottom <= top + 1
              && /\\/progress\\/?$/.test(new URL(a.getAttribute('href'), location.href).pathname); })""",
                p.pg.evaluate(CONTENT_TOP)):
            notes.append(f"{w}x{h}: no PROGRESS link in the menu bar (since 2026-12-21; a rebuild adds it)")
        p.close()
    # every item of the open menu panel on the screen (2026-12-21: with six items RULES was below
    # the bottom of a phone held sideways, 640x360, and could not be tapped)
    for w, h in SIZES:
        p = Page(browser, w, h).open(url)
        t = p.pg.locator("#menu-toggle:visible")
        if not t.count():
            t = p.pg.locator("button[aria-label*=menu i]:visible:not([aria-label*=share i])")
        if t.count():
            t.first.click()
            p.pg.wait_for_timeout(300)
            off = p.pg.evaluate("""() => { const panel = document.querySelector('#menu-panel') ||
                document.querySelector('[aria-expanded=true]') && document.getElementById(
                document.querySelector('[aria-expanded=true]').getAttribute('aria-controls'));
              if (!panel) return [];
              return [...panel.querySelectorAll('a, button')].filter(e => e.offsetParent).filter(e => {
                const r = e.getBoundingClientRect(), b = panel.getBoundingClientRect();
                return r.bottom > innerHeight + 1 && b.bottom > innerHeight + 1; })
                .map(e => e.innerText.trim()); }""")
            if off:
                out.append(f"{w}x{h}: menu panel items below the screen: {', '.join(off)}")
        p.close()
    # phone menu: the menu button opens ABOUT (and RULES on a game); Escape closes it
    p = Page(browser).open(url)
    pg = p.pg
    about = lambda: pg.evaluate("""() => [...document.querySelectorAll('a[href]')].some(a => a.offsetParent
        && /\\/about\\/?$/.test(new URL(a.getAttribute('href'), location.href).pathname))""")
    rules = lambda: pg.locator("button:visible, a:visible", has_text=re.compile(r"^\s*rules\s*$", re.I)).count() > 0
    tog = pg.locator("#menu-toggle:visible")
    if not tog.count():
        tog = pg.locator("button[aria-label*=menu i]:visible:not([aria-label*=share i])")
    if tog.count():
        tog.first.click()
        pg.wait_for_timeout(400)
        if not about():
            out.append("360x640: the menu button does not show ABOUT")
        if game and not rules():
            out.append("360x640: the menu button does not show RULES")
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(300)
        if about() and pg.locator("#menu-panel:visible").count():
            out.append("360x640: Escape does not close the menu panel")
    elif not about() or (game and not rules()):
        out.append("360x640: no menu button, and ABOUT/RULES are not in the bar")
    # mute (games): a tap changes the button (icon, label or pressed state)
    if game:
        m = pg.locator("#mute-btn:visible, button[aria-label*=mute i]:visible, button[aria-label*=sound i]:visible")
        if not m.count():
            out.append("360x640: no MUTE button")
        else:
            before = m.first.evaluate("e => e.outerHTML")
            m.first.click()
            pg.wait_for_timeout(300)
            if m.first.evaluate("e => e.outerHTML") == before:
                out.append("360x640: a tap on MUTE changes nothing")
    out += [f"360x640: {e}" for e in p.errors]
    p.close()
    share_btn = "#share-site:visible, button[aria-label*=share i]:visible, button[title*=share i]:visible"
    # NO SHARE ON A GAME (owner, 2026-12-21): children play there and the share menu leads to
    # social networks. A game built before still has the icon: a note until it is rebuilt.
    if game:
        p = Page(browser).open(url)
        if p.pg.locator(share_btn).count():
            notes.append("a share button on a game (none since 2026-12-21; a rebuild drops it)")
        p.close()
        return out
    # SHARE (owner, 2026-12-07): REQUIRED is a working way to share https://multiply.by/ (since
    # 2026-12-24; a page built before shares /build-it/, a note until it is rebuilt):
    # the phone's share sheet with it, or a Copy link that really puts it on the clipboard. The
    # eight services and the share sheet are layout.txt's recommended frame: their absence is a note.
    stub = """Object.defineProperty(navigator, 'share', {configurable: true, value: d => { window.__shared = d; return Promise.resolve(); }});"""
    for where, w, h, phone in (("1280x800", 1280, 800, False), ("phone", 360, 640, True)):
        p = Page(browser, w, h, init=stub if phone else None, phone=phone).open(url)
        pg = p.pg
        p.ctx.grant_permissions(["clipboard-read", "clipboard-write"])
        b = pg.locator(share_btn)
        if not b.count():
            out.append(f"{where}: no share button")
            p.close()
            continue
        b.first.click()
        pg.wait_for_timeout(400)
        link = re.compile(r"https://multiply\.by/(build-it/?)?(?![\w#?/-])")
        shared = link.search(pg.evaluate("() => Object.values(window.__shared || {}).join(' ')"))
        copied = False
        copy = pg.locator("a:visible, button:visible", has_text=re.compile(r"^\s*copy( the)? link\s*$", re.I))
        if copy.count():
            try:
                pg.evaluate("() => navigator.clipboard.writeText('')")
                copy.first.click()
                pg.wait_for_timeout(400)
                copied = link.search(pg.evaluate("() => navigator.clipboard.readText()") or "")
            except Exception:
                pass
        if not (shared or copied):
            out.append(f"{where}: the share button gives no way to share https://multiply.by/ "
                       "(no share sheet with it, no Copy link that copies it)")
        elif any(m and m.group(1) for m in (shared, copied)):
            notes.append(f"{where}: shares /build-it/, not the front page (since 2026-12-24; a rebuild changes it)")
        if phone and not shared:
            notes.append("phone: no share sheet (navigator.share); Copy link only")
        if not phone:
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(200)
            b.first.click() if not copy.count() or not copy.first.is_visible() else None
            pg.wait_for_timeout(300)
            services = [n for n in SHARE_NAMES if n != "Copy link"]  # its text may now read "Link copied"
            seen = [n for n in services if pg.locator("a, button", has_text=re.compile(r"^\s*" + re.escape(n) + r"\s*$", re.I)).count()]
            missing = [n for n in services if n not in seen]
            if missing:
                notes.append("1280x800: the share menu has no " + ", ".join(missing))
        p.close()
    return out

# the Game details button: one, and not on the game screen (since 2026-12-14 at the end of How to
# Play, game.txt PAUSE; a build from before has it under the answers). Returns [fails, on_screen].
PAUSE_PLACE_JS = """() => {
  const vis = e => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden';
  const p = document.querySelector('#pause-btn');
  const out = [];
  const more = [...document.querySelectorAll('button, a')].filter(e => e !== p && vis(e) &&
    /^\\s*(game details|score so far|pause)\\s*$/i.test(e.textContent));
  if (more.length) out.push(`a second Game details button: "${more[0].textContent.trim()}"`);
  return [out, !!p && !!vis(p)];
}"""


def check_game(browser, url):
    fails, notes = [], []
    q20 = url + ("&" if "?" in url else "?") + "20"

    def run(name, fn):
        if ONLY and name not in ONLY:
            return
        try:
            r = fn()
            if r:
                fails.extend(f"{name}: {x}" for x in (r if isinstance(r, list) else [r]))
            else:
                print(f"  ok   {name}")
        except Exception as e:
            fails.append(f"{name}: {str(e).splitlines()[0][:200]}")

    has_state = Page(browser).open(url)
    stateful = has_state.st()["s"] is not None
    has_state.close()
    if not stateful:
        notes.append("no global `state`: wrong, timer, modes and reload skipped")

    def layout():
        out = []
        for w, h in SIZES:
            p = Page(browser, w, h).open(url)
            out += [f"{w}x{h}: {x}" for x in boxes_inside(p.pg)]
            place, on_screen = p.pg.evaluate(PAUSE_PLACE_JS)
            out += [f"{w}x{h}: {x}" for x in place]
            if on_screen and w == 360:
                notes.append("the Game details button is on the game screen (built before it moved "
                             "to the end of How to Play, 2026-12-14)")
            p.tap_right()
            out += [f"{w}x{h} after an answer: {x}" for x in boxes_inside(p.pg)]
            out += [f"{w}x{h}: {e}" for e in p.errors]
            p.close()
        return out

    def requests():
        p = Page(browser).open(url)
        for _ in range(4):
            p.tap_right()
        out = [f"loads from {h}" for h in sorted(p.outside)]
        p.close()
        return out

    def offline():
        html = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "page-check"})).read()
        d = tempfile.mkdtemp(prefix="page-check-")
        f = os.path.join(d, "index.html")
        open(f, "wb").write(html)
        p = Page(browser, offline=True).open("file://" + f)
        out = []
        if not right_answer(p.st()["q"]):
            out.append("no question when opened from disk with no network")
        else:
            p.tap_right()
        out += [e for e in p.errors if e.startswith("exception")]
        p.close()
        return out

    def answers():
        p = Page(browser).open(q20)
        if is_pad(p.st()):
            p.close()
            notes.append("answers: a number pad, no answer choices to check")
            return None
        ranks, places, out, n = Counter(), Counter(), [], 0
        while n < 60:
            s = p.st()
            if not right_answer(s["q"]):
                break
            r, nums = right_answer(s["q"]), s["a"]
            if nums.count(r) != 1:
                out.append(f"{s['q']}: right answer {r} shown {nums.count(r)} times in {nums}")
            if len(set(nums)) != 4:
                out.append(f"{s['q']}: answers not all different: {nums}")
            try:
                v = sorted(int(x) for x in nums)
                ranks[v.index(int(r))] += 1
            except ValueError:
                pass
            places[nums.index(r) if r in nums else -1] += 1
            fa = factors(s["q"])
            if fa and max(fa) >= 10 and len({x[-1:] for x in nums}) != 1:
                out.append(f"{s['q']}: not all ending in the same digit: {nums}")
            p.tap_right()
            n += 1
        if n < 40:
            out.append(f"only {n} questions read")
        for name, c in (("the right answer's rank (smallest..largest)", ranks), ("the right answer's place", places)):
            low = [k for k in range(4) if c[k] < n / 4 * 0.35]
            if n >= 40 and low:
                out.append(f"{name} is lopsided: {dict(sorted(c.items()))} in {n} questions")
        p.close()
        return out[:8]

    def timing():
        p = Page(browser).open(url)
        out = []
        s = p.st()
        r = right_answer(s["q"])
        pad = is_pad(s)
        k = p.key_for(r)
        t = p.pg.evaluate("() => performance.now()")
        p.pg.locator("#answers button").nth(k).click()
        for _ in range(100):
            if (p.st()["q"], p.st()["a"]) != (s["q"], s["a"]):
                break
            p.pg.wait_for_timeout(25)
        dt = p.pg.evaluate("() => performance.now()") - t
        if dt > 700:
            out.append(f"the next question came {dt:.0f} ms after a right answer (200 ms)")
        s = p.st()
        p.pg.locator("#answers button").nth(p.tap_wrong()).click()
        p.pg.wait_for_timeout(1500)
        if pad:  # the game's prompt decides a pad's feedback (Test: none): it only has to move on
            notes.append("timing: a number pad, the 2 s wrong-answer feedback not checked")
        elif p.st()["q"] != s["q"]:
            out.append("a wrong answer's feedback was gone before 1.5 s (2 s)")
        p.pg.wait_for_timeout(2000)
        if (p.st()["q"], p.st()["a"]) == (s["q"], s["a"]):
            out.append("the question did not move on 3.5 s after a wrong answer (2 s)")
        p.close()
        return out

    def slow():
        """THE GAME STARTS BEFORE THE PHOTOS ARRIVE (gamify.md): on a slow link (SLOW_KBPS, SLOW_RTT
        ms) the question and the answers show within SLOW_LIMIT s of opening the page."""
        p = Page(browser)
        cdp = p.ctx.new_cdp_session(p.pg)
        cdp.send("Network.enable")
        cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
        cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": SLOW_RTT,
                 "downloadThroughput": SLOW_KBPS * 125, "uploadThroughput": SLOW_KBPS * 125})
        p.pg.goto(url, wait_until="commit", timeout=120000)
        shown = None   # seconds from the start of the page's load (its performance.now())
        for _ in range(600):
            try:
                if right_answer(p.st()["q"]) and p.pg.locator("#answers button:visible").count() >= 4:
                    shown = p.pg.evaluate("() => performance.now()") / 1000
                    break
            except Exception:
                pass
            p.pg.wait_for_timeout(100)
        if shown is None:
            p.close()
            return "no question and answers within 60 s on a slow link"
        p.pg.wait_for_load_state("load", timeout=120000)
        loaded = p.pg.evaluate("() => performance.timing.loadEventStart - performance.timing.navigationStart") / 1000
        p.close()
        if shown > SLOW_LIMIT:
            return (f"at {SLOW_KBPS} kbps the question and answers showed after {shown:.1f} s "
                    f"(page loaded {loaded:.1f} s; {SLOW_LIMIT} s): photo data before the game's script?")
        notes.append(f"slow: question and answers at {shown:.1f} s, whole page {loaded:.1f} s at {SLOW_KBPS} kbps")

    def wrong():
        p = Page(browser).open(url)
        a = p.st()["s"]
        p.pg.locator("#answers button").nth(p.tap_wrong()).click()
        p.pg.wait_for_timeout(300)
        b = p.st()["s"]
        out = []
        if b.get("score") != a.get("score", 0) - 5:
            out.append(f"score {a.get('score')} -> {b.get('score')} after a wrong first answer (-5, below 0 too)")
        if b.get("mistakes") != a.get("mistakes", 0) + 1:
            out.append(f"mistakes {a.get('mistakes')} -> {b.get('mistakes')} (+1)")
        if learned(b) != learned(a):
            out.append("learned facts changed after a wrong answer")
        p.close()
        return out

    def timer():
        p = Page(browser).open(url)
        p.pg.wait_for_timeout(1200)
        s = p.st()["s"]
        bad = s.get("timerActive") or (s.get("playMs") or 0) > 0
        p.close()
        return "the timer runs before the first touch" if bad else None

    def modes():
        out = []
        for arg, n in (("", 36), ("?both", 64), ("?12", 48), ("?20", 116)):
            p = Page(browser).open(url.split("?")[0] + arg)
            k = p.pg.evaluate("() => { try { return FACTS.length } catch (e) { return null } }")
            if k is None:
                s = p.st()["s"]
                k = len(s.get("deck") or []) + learned(s)
            if k != n:
                out.append(f"{arg or 'no argument'}: {k} facts, not {n}")
            p.close()
        # ONE TABLE (game.txt, since 2026-12-25): a note in a game built before.
        p = Page(browser).open(url.split("?")[0] + "?t7")
        k = p.pg.evaluate("() => { try { return FACTS.map(f => f.text).join() } catch (e) { return '' } }").split(",")
        if len(k) != 15 or not all("7" in f.split(" x ") for f in k):
            (out.append if "/base/" in url else notes.append)("?t7 is not the 15 facts of the 7 times table")
        p.close()
        return out

    def storage():
        init = """Object.defineProperty(window, 'localStorage', { get() { throw new Error('blocked'); } });"""
        p = Page(browser, init=init).open(url)
        out = []
        if not right_answer(p.st()["q"]):
            out.append("no question with storage blocked")
        else:
            for _ in range(3):
                p.tap_right()
        out += p.errors
        p.close()
        return out

    def reload():
        p = Page(browser).open(url)
        p.pg.locator("#answers button").nth(p.tap_wrong()).click()
        p.pg.wait_for_timeout(2600)
        for _ in range(3):
            p.tap_right()
        p.pg.wait_for_timeout(600)
        a = p.st()["s"]
        p.pg.reload()
        p.pg.wait_for_timeout(600)
        b = p.st()["s"]
        out = [f"{k} {a.get(k)} -> {b.get(k)} after a reload" for k in ("score", "mistakes") if a.get(k) != b.get(k)]
        if learned(a) != learned(b):
            out.append(f"learned {learned(a)} -> {learned(b)} after a reload")
        p.close()
        return out

    def history():
        # FACT HISTORY (game.txt, since 2026-12-21): every answer goes into the site-wide key
        # multiply_by_history, "AxB" (smaller first) -> "1"/"0" string, for /progress/.
        p = Page(browser).open(url)

        def key(q):
            a, b = factors(q) or (None, None)
            if b is None or re.search(r"[?_]", q):  # a missing factor: the answer is the other one
                m = re.search(r"(\d+)\s*[x×]", q) or re.search(r"[x×]\s*(\d+)", q)
                a, b = int(m[1]), int(right_answer(q))
            return f"{min(a, b)}x{max(a, b)}"

        def hist():
            return p.pg.evaluate("() => { try { return JSON.parse(localStorage.getItem('multiply_by_history')); } catch (e) { return 'broken'; } }")

        out = []
        # a miss sends the fact to the end of the deck, so the next question is another fact
        q1 = p.st()["q"]; k1 = key(q1)
        p.tap(p.tap_wrong())
        q2 = p.st()["q"]; k2 = key(q2)
        p.tap_right()
        p.pg.wait_for_timeout(300)
        h = hist()
        if h is None:
            notes.append("no multiply_by_history (FACT HISTORY, since 2026-12-21; a rebuild adds it)")
        elif not isinstance(h, dict):
            out.append(f"multiply_by_history is not an object: {h!r}"[:120])
        else:
            for q, k, end in ((q1, k1, "0"), (q2, k2, "1")):
                v = h.get(k)
                if not isinstance(v, str) or not v.endswith(end):
                    out.append(f"multiply_by_history after {'a wrong' if end == '0' else 'a right'} answer to {q!r}: {k} is {v!r}")
        out += p.errors
        p.close()
        return out

    def rules():
        p = Page(browser).open(url)
        out = []
        p.tap_right()
        on_screen = p.pg.evaluate(PAUSE_PLACE_JS)[1]
        if not p.visible_click(r"rules|how to play"):
            p.close()
            return "no RULES item to open How to Play"
        # the Game details button at the end of the rules (game.txt PAUSE, INFO), unless this
        # build still has it on the game screen (a note in layout)
        if not on_screen and not p.pg.locator("#pause-btn:visible").count():
            out.append("no Game details button (#pause-btn) at the end of How to Play")
        # its close button by what it does: Close, ×, or (a ChatGPT build) Keep playing, OK, ...
        if not p.visible_click(r"close|×|✕|keep playing|ok|got it|done|back to the game"):
            out.append("no Close button in How to Play")
        on_top = p.pg.evaluate("""() => { const b = document.querySelector('#answers button'), r = b.getBoundingClientRect();
          const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!e && b.parentElement.contains(e); }""")
        if not on_top:
            out.append("after Close, something still covers the answers")
        else:
            p.tap_right()
        if p.visible_click(r"rules|how to play"):
            rb = p.pg.locator("#reset-btn")
            if not rb.count() or not rb.first.is_visible():
                out.append("no visible #reset-btn ('Start this set again') in How to Play")
            else:
                rb.first.click()
                p.pg.wait_for_timeout(500)
                s = p.st()["s"]
                if s and (s.get("score") or s.get("mistakes") or learned(s)):
                    out.append(f"after 'Start this set again': score {s.get('score')}, mistakes {s.get('mistakes')}, learned {learned(s)}")
        out += p.errors
        p.close()
        return out

    # THE GAME'S OWN BLOCK (gamify.md): a prompt that asks for a block "NAME" at the bottom of the
    # page must get it on the finish screen (a ChatGPT build left "Plane Facts" out, 2026-12-07)
    own_block = None
    try:
        ptxt = urllib.request.urlopen(urllib.request.Request(url.split("?")[0].rstrip("/") + "/prompt.txt",
                                      headers={"User-Agent": "page-check"}), timeout=15).read().decode("utf-8", "replace")
        m = re.search(r'block\s+"([^"]+)"', ptxt)
        own_block = m[1].strip() if m else None
    except Exception:
        pass

    def details():
        out = []
        for w, h in SIZES:
            p = Page(browser, w, h).open(url)
            p.tap_right()
            # #pause-btn "Game details" since 2026-12-05; older builds: #finish-btn "End game", "Pause"
            b = p.pg.locator("#pause-btn:visible, #finish-btn:visible")
            if not b.count() and p.visible_click(r"rules|how to play"):
                # since 2026-12-14 at the end of How to Play
                b = p.pg.locator("#pause-btn:visible")
            if not b.count():
                b = p.pg.locator("button:visible", has_text=re.compile(r"^\s*(game details|end game|pause)\s*$", re.I))
            if not b.count():
                p.close()
                notes.append("no 'Game details' button (#pause-btn; built before it?): details and the games grid skipped")
                return None
            b.first.click()
            p.pg.wait_for_timeout(700)
            # "so far" in the game's own words (Test: "Test in progress"): the finish screen with a
            # visible Keep playing and no "You Won!" (owner, 2026-12-08)
            keep = p.pg.locator("#keep-btn:visible").count() or p.pg.locator(
                "button:visible, a:visible", has_text=re.compile(r"keep playing", re.I)).count()
            if not keep or re.search(r"you won|^\s*(finished|perfect)!\s*$", p.pg.inner_text("body"), re.I | re.M):
                out.append(f"{w}x{h}: Game details did not open the finish screen with Keep playing "
                           "and no 'Finished!' or 'You Won!'")
            if w == 360:
                lines = p.pg.evaluate("""() => { const e = document.getElementById('win-results'); if (!e) return 1;
                  return Math.round(e.getBoundingClientRect().height / parseFloat(getComputedStyle(e).lineHeight || 20)); }""")
                if lines > 1:
                    out.append("at 360px the results line takes more than one line")
            out += [f"{w}x{h}: {x}" for x in p.pg.evaluate(GRID_JS)]
            if own_block and own_block.lower() not in p.pg.inner_text("body").lower():
                out.append(f'{w}x{h}: the prompt\'s block "{own_block}" is not on the finish screen')
            elif own_block:
                # its pictures at FULL SIZE: the full width of the card, never thumbnails (2026-12-07)
                small = p.pg.evaluate(OWN_PICS_JS, own_block)
                if small:
                    out.append(f'{w}x{h}: "{own_block}" pictures are not full width ({small})')
            out += [f"{w}x{h}: {e}" for e in p.errors]
            p.close()
        return out

    run("frame", lambda: frame_checks(browser, url, True, notes))
    for name, fn in (("layout", layout), ("requests", requests), ("offline", offline),
                     ("answers", answers), ("timing", timing), ("slow", slow), ("storage", storage),
                     ("rules", rules), ("details", details), ("history", history)):
        run(name, fn)
    if stateful:
        for name, fn in (("wrong", wrong), ("timer", timer), ("modes", modes), ("reload", reload)):
            run(name, fn)
    return fails, notes


# the pictures of the game's own block: each at least 3/4 of the block's width
OWN_PICS_JS = """name => {
  const head = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6,summary,legend,[role=heading]')]
    .find(e => e.textContent.trim().toLowerCase().includes(name.toLowerCase()) && e.getClientRects().length);
  if (!head) return '';
  let box = head.parentElement;
  while (box && box !== document.body && !box.querySelector('img, svg, canvas')) box = box.parentElement;
  // a block with no pictures of its own: the climb reached the games grid's (Test's "Why a Test?")
  if (!box || box === document.body || box.querySelector('a.game-tile, a img[src*="/thumbnails/"]')) return '';
  const bw = box.getBoundingClientRect().width;
  const pics = [...box.querySelectorAll('img, svg, canvas')].filter(e => !e.parentElement.closest('svg'))
    .map(e => e.getBoundingClientRect()).filter(r => r.width > 0 && r.height > 24);
  const small = pics.filter(r => r.width < 0.75 * bw);
  return small.length ? small.length + ' of ' + pics.length + ', e.g. ' + Math.round(small[0].width) + 'px in a '
    + Math.round(bw) + 'px block' : '';
}"""


BOARD_SEED = """try {
  localStorage.setItem('openlang_Math_dots_best_score', '990');
  localStorage.setItem('openlang_Math_dots_progress', JSON.stringify({mistakes: 3, learnedIds: [1,2,3]}));
  localStorage.setItem('openlang_Math_robot_progress', JSON.stringify({mistakes: 2, learnedIds: [1,2,3,4,5,6,7,8]}));
  localStorage.removeItem('openlang_Math_friendly-monster_best_score'); localStorage.removeItem('openlang_Math_friendly-monster_progress');
} catch (e) {}"""


def board_video(pg, w):
    """THE VIDEO in home.txt: a "Watch the video" button at the end of the header's line opens a
    player of /video/promo.mp4 (nothing loaded before), which Escape closes."""
    out = []
    r = pg.evaluate("""() => {
      const head = [...document.querySelectorAll('h1,h2,header,[role=heading]')]
        .find(e => /^Play a game/.test(e.textContent.trim()) && e.getClientRects().length);
      const b = [...document.querySelectorAll('button')].find(e => /watch the video/i.test(
        (e.getAttribute('aria-label') || '') + ' ' + e.textContent) && e.getClientRects().length);
      if (!head) return {err: 'no "Play a game" header'};
      if (!b) return {err: 'no "Watch the video" button'};
      const hr = head.getBoundingClientRect(), br = b.getBoundingClientRect();
      // the header's text, not its box (a flex row's box may hold the button too)
      const rg = document.createRange(); rg.selectNodeContents(head);
      const tr = [...rg.getClientRects()];
      return {lines: new Set(tr.map(x => Math.round(x.top))).size, cut: head.scrollWidth > head.clientWidth + 1,
              rowOk: br.top < hr.bottom && br.bottom > hr.top, inside: br.right <= innerWidth && br.left >= 0,
              size: Math.round(br.width), videos: document.querySelectorAll('video').length,
              loaded: performance.getEntriesByType('resource').some(e => /promo\.(mp4|webm|jpg|vtt)/.test(e.name))};
    }""")
    if r.get("err"):
        return [r["err"]]
    if r["lines"] > 1 or r["cut"]:
        out.append("the header is not one line beside the button")
    if not r["rowOk"]:
        out.append("the button is not on the header's line")
    if not r["inside"]:
        out.append("the button is cut off")
    if r["videos"] or r["loaded"]:
        out.append("the video is there or loaded before the button is tapped")
    if w not in (360, 1280):
        return out
    return out + player_checks(pg, lambda: pg.get_by_role(
        "button", name=re.compile("watch the video", re.I)).first.click())


def board_tables(browser, url):
    """THE TABLES CHOICE in home.txt (since 2026-12-25): under the grid; it sets the tiles' links
    and score lines to a set, and is remembered."""
    out = []
    ctx = browser.new_context(viewport={"width": 360, "height": 640})
    pg = ctx.new_page()
    pg.goto(url, wait_until="networkidle")
    hrefs = lambda: pg.evaluate("() => [...document.querySelectorAll('a.game-tile')].map(a => new URL(a.href).search)")
    pick = lambda name: pg.get_by_role("radio", name=name).click()
    pg.evaluate("""() => { localStorage.setItem('openlang_Math_robot_best_score', '111');
      localStorage.setItem('openlang_Math_robot12_best_score', '222'); }""")
    pg.reload(wait_until="networkidle")
    if pg.get_by_role("radio", name="up to 12").count() != 1:
        ctx.close()
        return ["no Tables choice (2–9, both ways, up to 12, up to 20) under the grid"]
    place = pg.evaluate("""() => { const c = document.getElementById('tables-choice').getBoundingClientRect(),
      b = [...document.querySelectorAll('#tables-choice [role=radio]')].map(e => Math.round(e.getBoundingClientRect().top)),
      t = Math.max(...[...document.querySelectorAll('a.game-tile')].map(e => e.getBoundingClientRect().bottom));
      return {under: c.top >= t, line: new Set(b).size <= 2, inside: c.left >= 0 && c.right <= innerWidth}; }""")
    out += [f"the Tables choice is not {k}" for k, v in (("under the grid", place["under"]), ("in two lines at most", place["line"]),
                                                          ("inside the screen", place["inside"])) if not v]
    robot = lambda: pg.locator("a.game-tile[href*='/robot/']").inner_text()
    if set(hrefs()) != {""} or "111" not in robot():
        out.append("2–9 is not the set at first (plain links, its best scores)")
    if not pg.locator("#tables-choice a[href='https://multiply.by/progress/']").count():
        out.append('no "one table" link to Progress')
    scoring = lambda: pg.evaluate("() => (document.getElementById('scoring') || {innerText: ''}).innerText")
    if "360" not in scoring():
        out.append("no scoring line with the perfect score, 360")
    for name, q, best, perfect in (("both ways", "?both", None, "640"), ("up to 20", "?20", None, "1160"), ("up to 12", "?12", "222", "480")):
        pick(name)
        if perfect not in scoring():
            out.append(f"{name}: the scoring line does not say {perfect}")
        if set(hrefs()) != {q}:
            out.append(f"{name}: links end {sorted(set(hrefs()))}, not {q}")
        if (best and best not in robot()) or "111" in robot():
            out.append(f"{name}: the tile does not show that set's best score")
    pg.reload(wait_until="networkidle")
    if set(hrefs()) != {"?12"}:
        out.append("up to 12 is forgotten after a reload")
    pick("2–9")
    if set(hrefs()) != {""} or "111" not in robot():
        out.append("2–9 does not take the set away again")
    ctx.close()
    return out


LOADED_JS = """() => document.querySelectorAll('video').length > 0 ||
  performance.getEntriesByType('resource').some(e => /promo\\.(mp4|webm|jpg|vtt)/.test(e.name))"""


def player_checks(pg, open_it):
    """THE VIDEO PLAYER (footer.txt): opened on this page, it plays /video/promo.mp4 with its
    captions, fits the screen, lays nothing over the video (not at the end either), and Escape
    closes it."""
    out = []
    if pg.evaluate(LOADED_JS):
        return ["the video is there or loaded before the player is opened"]
    path = pg.evaluate("() => location.pathname")
    open_it()
    try:
        pg.wait_for_function("() => { const v = document.querySelector('dialog[open] video');"
                             " return v && v.getClientRects().length && v.currentSrc; }", timeout=8000)
    except Exception:
        return out + ["it opens no player on this page"]
    if pg.evaluate("() => location.pathname") != path:
        out.append("the player is not on the same page")
    v = pg.evaluate("""() => { const v = document.querySelector('dialog[open] video'), r = v.getBoundingClientRect();
      return {src: v.currentSrc, fits: r.left >= -1 && r.right <= innerWidth + 1 && r.top >= -1 && r.bottom <= innerHeight + 1,
              track: !!v.querySelector('track[src*="promo.vtt"]')}; }""")
    if not v["src"].endswith("/video/promo.mp4"):
        out.append("the player does not play /video/promo.mp4: " + v["src"][:80])
    if not v["fits"]:
        out.append("the player does not fit the screen")
    if not v["track"]:
        out.append("the player has no captions track (promo.vtt)")
    made = """() => { const d = document.querySelector('dialog[open]'); if (!d) return 'none';
      const a = [...d.querySelectorAll('a')].find(e => /\\/video\\/?$/.test(e.getAttribute('href') || '') && e.getClientRects().length);
      if (!a) return 'none'; const r = a.getBoundingClientRect(), vr = d.querySelector('video').getBoundingClientRect();
      return r.top >= vr.top - 1 && r.bottom <= vr.top + vr.height / 3 && r.left >= vr.left - 1 && r.right <= vr.right + 1 ? 'top' : 'elsewhere'; }"""
    if pg.evaluate(made) != "none":
        out.append("a link to /video/ is laid over the video")
    pg.evaluate("() => { const v = document.querySelector('dialog[open] video'); v.pause(); v.dispatchEvent(new Event('ended')); }")
    pg.wait_for_timeout(300)
    if pg.evaluate(made) != "none":
        out.append("a link to /video/ is laid over the video when it ends")
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(500)
    if pg.evaluate("() => !!document.querySelector('dialog[open]') || [...document.querySelectorAll('video')].some(v => v.getClientRects().length && !v.paused)"):
        out.append("Escape does not close the player")
    return out


def footer_video(browser, url):
    """On a page with the site info: its footer Video link and the #video address open the player."""
    out = []
    for w, h in ((360, 640), (1280, 800)):
        p = Page(browser, w, h).open(url)
        link = p.pg.locator("#site-info a.footer-video, #site-info a:has-text('Video')").first
        if not link.count():
            p.close()
            return ["no Video link in the footer menu"]
        def open_it():
            link.scroll_into_view_if_needed()
            link.click()
        out += [f"{w}x{h}: footer Video: {x}" for x in player_checks(p.pg, open_it)]
        out += [f"{w}x{h}: {e}" for e in p.errors]
        p.close()
    base = url.split("#")[0]
    p = Page(browser, 360, 640).open(base + "#video")
    try:
        p.pg.wait_for_function("() => { const v = document.querySelector('dialog[open] video');"
                               " return v && v.currentSrc; }", timeout=8000)
    except Exception:
        out.append("the address with #video does not open the player")
    p.close()
    return out


def check_board(browser, url):
    fails = []
    for (w, h), cols in zip([(360, 640), (640, 360), (768, 1024), (1280, 800)], (2, 3, 3, 4)):
        p = Page(browser, w, h, init=BOARD_SEED).open(url)
        r = p.pg.evaluate("""() => {
          const out = [], tiles = [...document.querySelectorAll('a.game-tile')];
          if (tiles.length !== 12) out.push(tiles.length + ' tiles, not 12');
          const keys = tiles.map(t => new URL(t.href).pathname.replace(/\\//g, ''));
          if (keys.slice(-2).sort().join() !== 'base,test') out.push('Base Game and Test are not the last two tiles');
          if (new Set(tiles.map(t => t.parentElement)).size > 1) out.push('the tiles are in more than one grid');
          if (tiles.length && [...document.querySelectorAll('h2, h3')].some(e => (tiles[0].compareDocumentPosition(e) & 4)
              && (tiles[tiles.length - 1].compareDocumentPosition(e) & 2))) out.push('a heading between the tiles');
          tiles.slice(0, 4).forEach((t, i) => { const m = t.querySelector('img'); if (m && m.loading === 'lazy') out.push(keys[i] + ': one of the first four pictures is lazy'); });
          const cols = new Set(tiles.map(t => Math.round(t.getBoundingClientRect().left))).size;
          if (document.scrollingElement.scrollWidth > innerWidth + 1) out.push('the page scrolls sideways');
          tiles.forEach(t => { const img = t.querySelector('img'); if (!img) { out.push('a tile with no picture'); return; }
            const s = img.getAttribute('src') || '', r = img.getBoundingClientRect();
            if (!/build-it\\/([a-z]+-icon\\.webp|dino\\.svg)$/.test(s)) out.push('picture not an icon: ' + s.slice(0, 60));
            if (Math.abs(r.height - r.width * 0.8) > 1.5) out.push('picture box not 5:4: ' + Math.round(r.width) + 'x' + Math.round(r.height)); });
          const tile = k => tiles.find(t => new URL(t.href).pathname === '/' + k + '/');
          const line = k => { const t = tile(k); if (!t) return null;
            return [...t.querySelectorAll('*')].find(e => /Best:|Correct:|Mistakes:/.test(e.innerText || '') && !e.querySelector('img') && e.children.length <= 3) || null; };
          const dots = line('dots'), robot = line('robot');
          if (!dots || !/Best: 990 · Mistakes: 3/.test(dots.innerText)) out.push('Dot Array: not "Best: 990 · Mistakes: 3" (' + (dots ? dots.innerText : 'no line') + ')');
          else if (dots.scrollWidth > dots.clientWidth + 1) out.push('Dot Array: the score line is cut off');
          if (!robot || !/Correct: 8 · Mistakes: 2/.test(robot.innerText)) out.push('Robot: not "Correct: 8 · Mistakes: 2" (' + (robot ? robot.innerText : 'no line') + ')');
          const m = tile('monster');
          if (m && /Best:|Correct:|Mistakes:/.test(m.innerText)) out.push('Monster (not played): its score line is not empty');
          const hs = new Set(tiles.map(t => Math.round(t.getBoundingClientRect().height)));
          if (hs.size > 1) out.push('tiles of different heights: ' + [...hs].join(', '));
          return {out, cols};
        }""")
        fails += [f"{w}x{h}: {x}" for x in r["out"]]
        fails += [f"{w}x{h}: video: {x}" for x in board_video(p.pg, w)]
        if r["cols"] != cols:
            fails.append(f"{w}x{h}: {r['cols']} columns, not {cols}")
        fails += [f"{w}x{h}: {e}" for e in p.errors]
        if w == 360:
            p.pg.locator("a.game-tile").first.click()
            p.pg.wait_for_load_state("load")
            k = p.pg.evaluate("() => { try { return localStorage.getItem('multiply_last_game') } catch (e) { return null } }")
            if not k:
                fails.append("a tap on a tile saves nothing in multiply_last_game")
        p.close()
    # a wide, low window: the column was 525px here (75vh) until 2026-12-24
    p = Page(browser, 1000, 700).open(url)
    gw = p.pg.evaluate("() => { const x = [...document.querySelectorAll('a.game-tile')].map(t => t.getBoundingClientRect()); return Math.max(...x.map(r => r.right)) - Math.min(...x.map(r => r.left)); }")
    if gw < 850:
        fails.append(f"1000x700: the grid is only {round(gw)}px wide")
    p.close()
    fails += [f"tables: {x}" for x in board_tables(browser, url)]
    if not ONLY or "video" in ONLY:
        fails += [f"video: {x}" for x in footer_video(browser, url)]
    if not ONLY or "frame" in ONLY:
        notes = []
        fails += [f"frame: {x}" for x in frame_checks(browser, url, False, notes)]
        return fails, notes
    return fails, []


def main():
    bad = 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for url in args.urls:
            print(url)
            probe = Page(browser).open(url)
            kind = "game" if probe.pg.locator("#answers").count() else "board" if probe.pg.locator("a.game-tile").count() else None
            probe.close()
            if kind is None:  # another page of the site (About, Build It): the frame only
                kind = "page"
                notes = []
                fails = [f"frame: {x}" for x in frame_checks(browser, url, False, notes)]
                # no sideways scroll at any size, once the page has its content (the Security page
                # fills its table from a file; 2026-12-23: a build's Tokens line did not wrap at 360px)
                for w, h in SIZES:
                    probe = Page(browser, w, h).open(url)
                    try:
                        probe.pg.wait_for_load_state("networkidle", timeout=8000)
                    except Exception:
                        pass
                    wide = probe.pg.evaluate("document.scrollingElement.scrollWidth")
                    if wide > w + 1:
                        fails.append(f"{w}x{h}: the page scrolls sideways ({wide} > {w})")
                    # a table cell squeezed to a letter or two a line (2026-12-24: a build kept the
                    # laptop table's `width: 1%` on phones, and the models' names ran downwards)
                    thin = probe.pg.evaluate("""() => [...document.querySelectorAll('tbody th, tbody td')]
                        .filter(c => { const r = c.getBoundingClientRect(), t = c.innerText.trim();
                            return t.length > 5 && r.width > 0 && r.width < 40 && r.height > 80; })
                        .map(c => c.innerText.trim().slice(0, 30))""")
                    if thin:
                        fails.append(f"{w}x{h}: table cells squeezed to a letter or two a line: {thin}")
                    probe.close()
                probe = Page(browser).open(url)
                footer = probe.pg.locator("#site-info").count()
                probe.close()
                if footer:   # About, Build It, the Catalog: the footer's video player
                    fails += [f"video: {x}" for x in footer_video(browser, url)]
            else:
                fails, notes = (check_game if kind == "game" else check_board)(browser, url)
            if args.chatgpt:
                soft = [f for f in fails if any(re.search(r, f) for r in CHATGPT_NOTES)]
                notes += [f"(ChatGPT check: not a failure) {f}" for f in soft]
                fails = [f for f in fails if f not in soft]
            for n in notes:
                print(f"  note {n}")
            for f in fails:
                print(f"  FAIL {f}")
            print(f"  {'FAILED' if fails else 'passed'} ({kind})")
            bad += bool(fails)
        browser.close()
    sys.exit(1 if bad else 0)


main()
