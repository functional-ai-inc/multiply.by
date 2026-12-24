"""What a stage-1 program of the promo video (docs/VIDEO.md) uses to make one scene's image.

A stage-1 program is run as `python3 PROGRAM OUT` with this folder (bin/) on sys.path. It writes
into the folder OUT either ONE clip, OUT/image.mp4 (from record()), or one or more pictures,
OUT/image-01.png, OUT/image-02.png, ... (from render_html() or generate_picture()), which stage 2
shows one after another over the scene. Every picture and clip is upright, W x H = 1080 x 1920.

    render_html(html, out_png)      a whole HTML document, drawn at 1080 x 1920 CSS pixels
    file_url(path)                  a file of the site (e.g. "google-play.png") as an address
                                    for <img src> in render_html: the local copy, or the website's
                                    when this folder lacks it
    generate_picture(prompt, out_png)  a picture made by an image model from a description,
                                    upright 9:16, cropped to 1080 x 1920; the picture alone (no
                                    text, interface or border is asked for, whatever the prompt)
    record(url, out_mp4, steps, width=405)
                                    until_factors=N: before the recording starts, answer right
                                    (quickly, not seen or heard in the clip) until the question's
                                    two factors are both N or more, e.g. 7 for a Dot Array
                                    question whose arrays are big enough to show
                                    url None: carry on from the page the scene before ended
                                    on (a Video cell with no address continues that scene)
                                    url with #id (e.g. /catalog#planes): pass it whole; the
                                    clip STARTS with that element at the top of the screen, on
                                    a settled page (never open the page's top and scroll to it
                                    unless the Video cell asks for that scroll)
                                    a page of the site on a phone, recorded at 1080 x 1920 with
                                    the page's own sounds and a mouse pointer, always on screen,
                                    that taps the answers. ONE browser session for the whole video: every
                                    record() shares the storage of the ones before it (as one
                                    player going from game to game), so a game board recorded
                                    after the game rows shows their results on its tiles; a
                                    page is never cleared or reset by record(). steps, in order:
        ("wait", seconds)                   nothing happens for that long (stage 2 may speed it up
                                            with the rest of the clip, to fit the narration)
        ("hold", seconds)                   the screen held for that long, NEVER sped up: use it
                                            for every "hold N s" or "pause N s" in the Video
                                            cell (a "wait" there would be sped up to fit)
        ("scroll", seconds)                 scroll smoothly from the top to the bottom
        ("scroll_for", seconds)             scroll down slowly, at a reading pace, for that long
                                            (not to the end of the page)
        any scroll step + "slow", e.g. ("scroll", 8, "slow"): that scroll is NEVER sped up, so
                                            it lasts those seconds on screen (the scene grows to
                                            fit): use it for every "scroll slowly" in the Video
                                            cell; without it a scroll is sped up with the rest
        ("scroll_to", css_selector_or_words, seconds)  scroll smoothly until that element is
                                            at the top. Words (e.g. "Optimus", "Plane Facts")
                                            find the first element showing them below the top
                                            third of the screen: use the words the Video cell
                                            names when you cannot know the page's selectors.
                                            Nothing matching stops the recording with an error
        ("scroll_until", css_selector_or_words, seconds)  scroll smoothly until the end of
                                            that element (e.g. the last of the games, nothing
                                            below it) sits just above the captions' bottom 320 px
        ("scroll_by", lines, seconds)       scroll smoothly from where the page is by that many
                                            lines of the page's body text (negative: up), over
                                            that many seconds: use it for "scroll N lines" (a
                                            line is the body's line height, 24 px for 16 px text;
                                            stops at the top or bottom of the page)
        ("click", words_or_selector)        the pointer moves to a button or link (found by its
                                            words, e.g. "Game details", else a CSS selector;
                                            on a page opened at #id, inside that element
                                            first: build-it#reward + "Copy prompt" taps the
                                            Reward card's own button) and
                                            taps it, then waits 1 s for what it opens (a link
                                            to another page opens it in the same tab)
        ("point", words_or_selector)        the pointer moves to it (found as for "click") and
                                            rests there, no tap: e.g. point, then ("hold", 2),
                                            then click, for "move the cursor to it, then tap"
        ("answer", "right") / ("answer", "wrong")  the pointer moves to an answer and taps it,
                                            then waits for the next question
        ("answers", total, wrong, min_factor)  `total` answers in a row, `wrong` of them wrong,
                                            each wrong one on a different question whose two
                                            factors are both min_factor or more (e.g. 6 for "wrong
                                            answers on big factors"; 0: any question), the rest
                                            right. Questions come in random order, so use this,
                                            not ("answer", "wrong") steps, whenever the Video cell
                                            says which questions get the wrong answers
        an answer step + "slow", e.g. ("answer", "wrong", "slow"): that answer (the pointer's
                                            move, the tap, the game's response) is NEVER sped
                                            up: use it for the answers the Video cell says to
                                            play "at normal speed"; the rest of the clip is
                                            still sped up to fit
        ("skip_easy", min_factor, speed)    easy questions answered right in fast forward, on
                                            screen (the pointer taps each), `speed` times faster
                                            (6 unless the Video cell says), until the question's
                                            two factors are both min_factor or more; no question
                                            skipped if it already is. Put it after an answer, for
                                            "skip easy questions until the next hard one"
        ("play_to_finish", speed)           answer right until the finish screen; that part of
                                            the clip runs `speed` times faster, its sound too
                                            (pitch kept), then the finish at normal speed
        ("cut", seconds)                    the last `seconds` recorded so far are left out of
                                            the clip (picture and sound): for "cut the last N
                                            s" of something, put it right after that step
    width                           the screen's width in CSS pixels, 405 (a phone) unless the
                                    Video cell asks for a wider screen: e.g. 640 shows the game
                                    board three across (from 640 px), 1024 four across; the page
                                    is shown smaller to fill the same 1080 x 1920 frame
    speed                           the whole clip that many times faster (1.0: real
                                    time), holds and slow steps too, the sound with it
                                    (pitch kept): for "speed up to 1.2x" in the Video cell
    SITE                            the site's address (https://multiply.by, or --site)

The site's header buttons, on every page, by the words "click" and "point" find them with
(use these words, never guessed CSS selectors: a selector such as [aria-label*='menu'] also
matches the header bar itself, nav aria-label="Site menu", and the tap misses):
    "Menu"            the hamburger (three lines, at the right); it opens a list: Game Board,
                      Progress, Build it, About, Catalog, Rules ("Rules" opens How to Play,
                      the scoring rules); point at or click those by their words after it
    "Progress"        the up-trending arrow
    "Game Board"      the four squares
    "Build it yourself"  the wrench
    "Turn sound off"  the speaker

The site's colours: white background, blue #2563eb, dark blue #1e40af, the logo's dark red
#991b1b "x" (two crossed round-ended strokes). LOGO_SVG is the logo as inline SVG.
"""
import base64
import json
import os
import random
import re
import shutil
import subprocess
import tempfile
import time
import urllib.parse
import urllib.request

W, H = 1080, 1920
CUT = float("inf")   # a speed: that stretch of the recording is left out
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.environ.get("SITE", "https://multiply.by").rstrip("/")
IMAGE_MODEL = "gemini-3-pro-image"
LOGO_SVG = ('<svg viewBox="0 0 24 24" width="240" height="240"><path d="M3.5 3.5 L20.5 20.5 '
            'M20.5 3.5 L3.5 20.5" fill="none" stroke="#991b1b" stroke-width="3.4" '
            'stroke-linecap="round"/></svg>')


def api_key(provider):
    """An API key: the usual environment variable, else this server's key file. Never printed."""
    names = {"anthropic": (["ANTHROPIC_API_KEY"], ["~/.anthropic_key", "~/.anthropic-key"]),
             "google": (["GEMINI_API_KEY", "GOOGLE_API_KEY"], ["~/.google-key"])}[provider]
    for v in names[0]:
        if os.environ.get(v):
            return os.environ[v].strip()
    for f in names[1]:
        if os.path.exists(os.path.expanduser(f)):
            return open(os.path.expanduser(f)).read().strip()
    raise SystemExit(f"no {provider} API key: set {names[0][0]} (or put it in {names[1][0]})")


def file_url(path):
    """A file of the site: the local copy when this folder has it, else the website's (generated
    files such as android/assets/ are not in git, so a fresh clone has only the website's)."""
    p = path if os.path.isabs(path) else os.path.join(REPO, path)
    if os.path.exists(p):
        return "file://" + os.path.abspath(p)
    if os.path.isabs(path):
        raise SystemExit(f"no such file: {path}")
    url = SITE + "/" + path.lstrip("/")
    try:
        urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30)
    except Exception as e:
        raise SystemExit(f"{path}: not in this folder and not on the website ({e})")
    return url


def _browser(p):
    return p.chromium.launch(channel="chromium")


def render_html(html, out_png):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = _browser(p)
        pg = b.new_page(viewport={"width": W, "height": H})
        tmp = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8")
        tmp.write(html)
        tmp.close()
        pg.goto("file://" + tmp.name, wait_until="networkidle")
        pg.wait_for_timeout(500)
        pg.screenshot(path=out_png)
        b.close()
        os.unlink(tmp.name)
    print("picture", out_png)


def _trim_bars(im):
    """Plain black (or near-black) bars along the edges, which image models sometimes draw into
    a picture (letterboxing), cut off."""
    from PIL import ImageStat
    g = im.convert("L")

    def dark(box):
        st = ImageStat.Stat(g.crop(box))
        return st.mean[0] < 12 and st.stddev[0] < 6
    top, bottom, left, right = 0, im.height, 0, im.width
    while bottom - top > im.height // 2 and dark((0, top, im.width, top + 4)):
        top += 4
    while bottom - top > im.height // 2 and dark((0, bottom - 4, im.width, bottom)):
        bottom -= 4
    while right - left > im.width // 2 and dark((left, top, left + 4, bottom)):
        left += 4
    while right - left > im.width // 2 and dark((right - 4, top, right, bottom)):
        right -= 4
    return im.crop((left, top, right, bottom))


def _fit(src_png, out_png):
    """Scale and crop a picture to fill 1080 x 1920 around its middle."""
    from PIL import Image
    im = _trim_bars(Image.open(src_png).convert("RGB"))
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    im.crop((x, y, x + W, y + H)).save(out_png)


def generate_picture(prompt, out_png):
    key = api_key("google")
    # Image models sometimes frame a picture as a screenshot of a post or an app, with made-up
    # text: every request asks for the picture alone.
    prompt = (prompt.rstrip() + "\n\nA single ordinary photograph of the scene. Add no text or "
              "captions beyond what is in the scene itself (such as writing on a blackboard), and "
              "no app, website or social-media interface, border, watermark or button.")
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseModalities": ["IMAGE"],
                                 "imageConfig": {"aspectRatio": "9:16"}}}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{IMAGE_MODEL}:generateContent"
    last = None
    for attempt in range(3):   # a network or overload error is sent again, word for word
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={
                "Content-Type": "application/json", "x-goog-api-key": key})
            d = json.load(urllib.request.urlopen(req, timeout=300))
            parts = d["candidates"][0]["content"]["parts"]
            data = next(p["inlineData"]["data"] for p in parts if "inlineData" in p)
            break
        except Exception as e:
            last = e
            time.sleep(5 * (attempt + 1))
    else:
        raise SystemExit(f"the image model made no picture: {last}")
    raw = out_png + ".raw"
    with open(raw, "wb") as f:
        f.write(base64.b64decode(data))
    _fit(raw, out_png)
    os.unlink(raw)
    print("picture", out_png)


# --- record(): the store video's way (android/store-assets.py): Chrome's own screencast at the
# phone's full resolution, the page's Web Audio recorded inside the page, a drawn mouse pointer.

STATE = """() => {
  const q = document.querySelector('#question, #question-text');
  const b = [...document.querySelectorAll('#answers button')];
  const ans = x => x.innerText.trim().split(String.fromCharCode(10)).pop().trim();
  return {q: q ? q.innerText.trim() : '', a: b.map(ans),
          won: (/you won|play again/i.test(document.body.innerText) || [...document.querySelectorAll('a[aria-label]')].some(a => a.offsetParent && /play again/i.test(a.getAttribute('aria-label'))))};
}"""
# the next question is up: the page changed AND its answer buttons can be tapped again (a game
# that shows "The missing number is 4." after a wrong answer locks its buttons until the next
# question; a tap aimed at the old question then landed on the new one)
CHANGED = """old => { if (/you won|play again/i.test(document.body.innerText)) return true;
  const q = document.querySelector('#question, #question-text');
  const bs = [...document.querySelectorAll('#answers button')];
  if (!bs.length || bs.some(x => x.disabled)) return false;
  const a = bs.map(x => x.innerText.trim().split(String.fromCharCode(10)).pop().trim()).join('|');
  return (q ? q.innerText.trim() : '') !== old.q || a !== old.a.join('|'); }"""
AUDIO_TAP = """(() => {
  if (!window.AudioNode || !window.MediaRecorder) return;
  const rec = window.__storeAudio = { chunks: [], start: null, recorders: [] };
  const connect = AudioNode.prototype.connect, taps = new WeakMap();
  AudioNode.prototype.connect = function (dest, ...more) {
    const out = connect.call(this, dest, ...more);
    if (dest instanceof AudioDestinationNode) {
      let tap = taps.get(dest.context);
      if (!tap) {
        tap = dest.context.createMediaStreamDestination();
        taps.set(dest.context, tap);
        if (!rec.recorders.length) {
          rec.stream = tap.stream;
          const r = new MediaRecorder(tap.stream, { mimeType: 'audio/webm;codecs=opus' });
          r.ondataavailable = e => { if (e.data.size) rec.chunks.push(e.data); };
          r.start(500);
          rec.start = Date.now() / 1000;
          rec.recorders.push(r);
        }
      }
      connect.call(this, tap);
    }
    return out;
  };
})();"""
AUDIO_RESTART = """() => {   // drop the sound so far: the recording starts now
  const rec = window.__storeAudio;
  if (!rec || !rec.recorders.length) return;
  const old = rec.recorders[0];
  old.ondataavailable = null;
  if (old.state !== 'inactive') old.stop();
  rec.chunks = [];
  const r = new MediaRecorder(rec.stream, { mimeType: 'audio/webm;codecs=opus' });
  r.ondataavailable = e => { if (e.data.size) rec.chunks.push(e.data); };
  r.start(500);
  rec.start = Date.now() / 1000;
  rec.recorders = [r];
}"""
AUDIO_STOP = """async () => {
  const rec = window.__storeAudio;
  if (!rec || !rec.recorders.length) return null;
  const r = rec.recorders[0];
  if (r.state === 'inactive') return null;
  await new Promise(done => { r.onstop = done; r.stop(); });
  const blob = new Blob(rec.chunks, { type: 'audio/webm' });
  const url = await new Promise(done => {
    const f = new FileReader(); f.onload = () => done(f.result); f.readAsDataURL(blob); });
  return { start: rec.start, data: url.split(',')[1] };
}"""
POINTER = """(() => {
  const add = () => {
    const p = document.createElement('div');
    p.id = '__pointer';
    p.innerHTML = '<svg width="22" height="30" viewBox="0 0 22 30"><path d="M2 2 L2 24 L8 18.5 ' +
      'L12.5 28 L16.5 26 L12 16.8 L20 16.8 Z" fill="#111827" stroke="#fff" stroke-width="2" ' +
      'stroke-linejoin="round"/></svg>';
    p.style.cssText = 'position:fixed;left:0;top:0;z-index:2147483647;pointer-events:none;' +
      'transform:translate(300px,600px);filter:drop-shadow(0 1px 2px rgba(0,0,0,.35))';   // seen from the first frame
    document.documentElement.appendChild(p);
    const move = e => { p.style.display = ''; p.style.transform = `translate(${e.clientX - 2}px,${e.clientY - 2}px)`; };
    addEventListener('mousemove', move, true);
    addEventListener('mousedown', e => {
      move(e);
      const r = document.createElement('div');
      r.style.cssText = `position:fixed;left:${e.clientX - 18}px;top:${e.clientY - 18}px;` +
        'width:36px;height:36px;border-radius:50%;background:rgba(37,99,235,.35);' +
        'z-index:2147483646;pointer-events:none;transition:transform .35s,opacity .35s';
      document.documentElement.appendChild(r);
      requestAnimationFrame(() => { r.style.transform = 'scale(1.8)'; r.style.opacity = '0'; });
      setTimeout(() => r.remove(), 450);
    }, true);
  };
  if (document.readyState === 'loading') addEventListener('DOMContentLoaded', add); else add();
})();"""
# scroll_to's element: in the page, else in one of its iframes (the Catalog's game copies, whose
# items are #GAME-N); top() is its top in the page's viewport.
# "#GAME-N" not found as an id (a game's own finish screen, where the items have no ids): the Nth
# item of the block after the games grid, counted as catalog/extract.py counts them.
ITEM = r"""const item = q => { const m = /^#[\w-]+?-(\d+)$/.exec(q); if (!m) return null;
  const vis = e => e && e.getClientRects().length;
  const grid = [...document.querySelectorAll('.games-grid, #games-grid, #game-grid, .grid-games')].find(vis);
  if (!grid) return null;
  const kids = [...grid.parentElement.children], own = kids.slice(kids.indexOf(grid) + 1);
  let parents = [grid.parentElement];
  while (parents.length) { let best = [];
    for (const par of parents) { const g = {};
      for (const k of par.children) { if (par === grid.parentElement && !own.includes(k)) continue;
        if (!k.querySelector('svg, img, canvas, h1, h2, h3, h4, h5, h6')) continue;
        const key = k.tagName + '.' + (k.getAttribute('class') || ''); (g[key] = g[key] || []).push(k); }
      for (const x of Object.values(g)) if (x.length >= 2 && x.length > best.length) best = x; }
    if (best.length) return best[+m[1] - 1] || null;
    parents = parents.flatMap(e => [...e.children]).filter(e => !grid.contains(e) && e !== grid
      && !kids.slice(0, kids.indexOf(grid)).some(k => k.contains(e))); }
  return null; };"""
SCROLLER = """() => { const d = document.scrollingElement;
  if (d.scrollHeight > innerHeight + 4) return null;
  const s = [...document.querySelectorAll('*')].filter(e => { const c = getComputedStyle(e).overflowY;
    return (c === 'auto' || c === 'scroll') && e.scrollHeight > e.clientHeight + 4; })
    .sort((a, b) => b.clientHeight - a.clientHeight)[0];
  if (s) s.setAttribute('data-video-scroller', ''); return s ? true : null; }"""


def _right(q):
    mf = (re.search(r"(\d+)\s*[x×]\s*(?:_+|\?)\s*=\s*(\d+)", q)
          or re.search(r"(?:_+|\?)\s*[x×]\s*(\d+)\s*=\s*(\d+)", q))
    m = re.search(r"(\d+)\s*([x×÷])\s*(\d+)", q)
    if mf:
        return str(int(mf[2]) // int(mf[1]))
    if m:
        a, op, c = int(m[1]), m[2], int(m[3])
        return str(a // c if op == "÷" else a * c)
    raise SystemExit(f"no question on the page: {q!r}")


def _factors(q):
    """The question's fact as its two factors, smaller first: 3 x ? = 12 is (3, 4)."""
    mf = (re.search(r"(\d+)\s*[x×]\s*(?:_+|\?)\s*=\s*(\d+)", q)
          or re.search(r"(?:_+|\?)\s*[x×]\s*(\d+)\s*=\s*(\d+)", q))
    if mf:
        a = int(mf[1])
        return tuple(sorted((a, int(mf[2]) // a)))
    m = re.search(r"(\d+)\s*([x×÷])\s*(\d+)", q)
    if m:
        a, c = int(m[1]), int(m[3])
        return tuple(sorted((c, a // c) if m[2] == "÷" else (a, c)))
    raise SystemExit(f"no question on the page: {q!r}")


# the height a fixed or sticky header covers at the top of the screen (0 when none)
TOP_COVER_JS = """view => { let b = 0;
  for (const e of document.querySelectorAll('body *')) {
    const p = getComputedStyle(e).position;
    if (p !== 'fixed' && p !== 'sticky') continue;
    const r = e.getBoundingClientRect();
    if (r.top <= 1 && r.bottom > 0 && r.bottom < view / 3 && r.width > innerWidth / 2)
      b = Math.max(b, r.bottom);
  }
  return b; }"""

# where scroll_to / scroll_until go: a CSS selector's element, else the block around the words
FIND_Y = """([want, until, inner]) => {
  const topCover = """ + TOP_COVER_JS + """;
  const s = inner ? document.querySelector('[data-video-scroller]') : document.scrollingElement;
  const top0 = inner ? s.getBoundingClientRect().top : 0;
  const view = s.clientHeight;
  const docY = r => r - top0 + s.scrollTop;
  const shown = e => e.getClientRects().length > 0;
  const head = topCover(view);
  let found = null;
  try { found = [...document.querySelectorAll(want)].filter(shown)[0] || null; } catch (e) {}
  // a selector inside the page's iframes (the Catalog's game copies), else "#GAME-N", the Nth
  // item of a game's facts on its own finish screen (ITEM)
  """ + ITEM + """
  if (!found) try {
    document.querySelectorAll('iframe[loading=lazy]').forEach(f => f.loading = 'eager');
    found = [...document.querySelectorAll('iframe')].map(f => { try {
      return f.contentDocument.querySelector(want); } catch (e) { return null; } }).find(Boolean)
      || item(want);
  } catch (e) {}
  // its box in the page's viewport (an element in an iframe: moved by the iframe's place)
  const box = e => { const r = e.getBoundingClientRect(); if (e.ownerDocument === document) return r;
    const f = e.ownerDocument.defaultView.frameElement.getBoundingClientRect();
    return { top: r.top + f.top, bottom: r.bottom + f.top }; };
  if (!found) {   // words: the smallest elements whose text has them, in page order
    const w = want.toLowerCase(), hits = [];
    const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (walk.nextNode()) {
      const t = walk.currentNode, e = t.parentElement;
      if (e && shown(e) && t.textContent.toLowerCase().includes(w)) hits.push(e);
    }
    if (!hits.length) {   // words split over elements, e.g. <b>Name:</b> Optimus
      for (const e of document.body.querySelectorAll('*'))
        if (shown(e) && e.textContent.toLowerCase().includes(w)
            && ![...e.children].some(c => c.textContent.toLowerCase().includes(w))) hits.push(e);
    }
    const below = s.scrollTop + view / 3;
    found = hits.find(e => docY(e.getBoundingClientRect().top) > below) || hits[0] || null;
    // the whole block around the words (a fact card with its picture): the biggest ancestor
    // that still fits on the screen below the header
    const room = (view - head) * 0.95;
    while (found && found.parentElement && found.parentElement !== document.body
           && found.parentElement.getBoundingClientRect().height <= room)
      found = found.parentElement;
  }
  if (!found) return null;
  const r = box(found);
  const max = s.scrollHeight - s.clientHeight;
  const y = until ? docY(r.bottom) - view * 5 / 6 : docY(r.top) - head - 8;
  return Math.max(0, Math.min(max, y));
}"""


def settle(pg, url):
    """Before the first frame: everything lazy loads now, the page waits until its height stops
    changing (embedded finish screens, as on the Catalog, post their heights as they load, which
    made a scroll jump about), then an address's #id is put at the top of the screen at once."""
    eager = ("document.querySelectorAll('iframe[loading=lazy], img[loading=lazy]')"
             ".forEach(e => { e.loading = 'eager'; })")
    for _ in range(2):   # the page's frames, then the frames those load (and their pictures)
        for f in pg.frames:
            try:
                f.evaluate(eager)
            except Exception:   # a frame from another site, or one still loading
                pass
        try:
            pg.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            pass
        pg.wait_for_timeout(500)
    inner = pg.evaluate(SCROLLER)
    height = ("document.querySelector('[data-video-scroller]').scrollHeight" if inner
              else "document.scrollingElement.scrollHeight")
    last, still, t0 = None, 0, time.time()
    while still < 1.0 and time.time() - t0 < 12:   # 1 s with no change, at most 12 s
        h = pg.evaluate(height)
        still = still + 0.2 if h == last else 0
        last = h
        pg.wait_for_timeout(200)
    frag = urllib.parse.urlsplit(url).fragment
    if frag:
        pg.evaluate(
            "([id, inner]) => { const e = document.getElementById(decodeURIComponent(id));"
            " if (!e) return;"
            " const s = inner ? document.querySelector('[data-video-scroller]') : null;"
            " const y = s ? e.getBoundingClientRect().top - s.getBoundingClientRect().top + s.scrollTop"
            " : e.getBoundingClientRect().top + scrollY;"
            " const head = (" + TOP_COVER_JS + ")((s || document.scrollingElement).clientHeight);"
            " (s || window).scrollTo({top: Math.max(0, y - head), behavior: 'instant'}); }",
            [frag, bool(inner)])
        pg.wait_for_timeout(300)


def record(url, out_mp4, steps, width=405, until_factors=None, speed=1.0):
    from playwright.sync_api import sync_playwright
    profile = os.environ.get("VIDEO_PROFILE")   # make-video.py's one session; else fresh
    last = os.path.join(profile, "last-url.txt") if profile else None
    if url is None:   # carry on where the scene before ended
        if not (last and os.path.exists(last)):
            raise SystemExit("record(None, ...): no scene before this one to carry on from")
        url = open(last, encoding="utf-8").read().strip()
    if url.startswith("/"):
        url = SITE + url
    url = url.replace("https://multiply.by", SITE, 1)
    tmp = tempfile.mkdtemp()
    frames = []          # (time in s, file)
    speeds = [(0, float(speed))]   # (from time, speed): the clip runs that much faster from
    #                      then on; CUT: that stretch is left out
    holds = []           # (from, to) in real time: stretches stage 2 never speeds up
    rnd = random.Random(7)
    pos = [300.0, 600.0]
    rec = None
    with sync_playwright() as p:
        phone = dict(viewport={"width": 405, "height": 720}, device_scale_factor=8 / 3,
                     has_touch=True, is_mobile=True)
        if profile:
            b = ctx = p.chromium.launch_persistent_context(profile, channel="chromium", **phone)
        else:
            b = _browser(p)
            ctx = b.new_context(**phone)
        ctx.add_init_script(AUDIO_TAP)
        ctx.add_init_script(POINTER)
        pg = ctx.new_page()
        if width != 405:   # a wider screen, shown smaller: the same 9:16 frame
            pg.set_viewport_size({"width": width, "height": round(width * 16 / 9)})
            pos[:] = [pos[0] * width / 405, pos[1] * width / 405]
        pg.goto(url, wait_until="networkidle")
        pg.wait_for_timeout(800)
        settle(pg, url)
        cdp = ctx.new_cdp_session(pg)

        def frame(ev):
            f = os.path.join(tmp, f"{len(frames):05d}.jpg")
            with open(f, "wb") as out:
                out.write(base64.b64decode(ev["data"]))
            frames.append((ev["metadata"]["timestamp"], f))
            cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})

        cdp.on("Page.screencastFrame", frame)
        cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92,
                                          "maxWidth": W, "maxHeight": H})
        pg.wait_for_timeout(300)

        def glide(to, ms):
            t0, total = time.time(), ms / 1000
            while True:
                f = min(1.0, (time.time() - t0) / total)
                e = f * f * (3 - 2 * f)
                pg.mouse.move(pos[0] + (to[0] - pos[0]) * e, pos[1] + (to[1] - pos[1]) * e)
                if f >= 1:
                    break
                pg.wait_for_timeout(16)
            pos[:] = to

        def tap(button):
            box = button.bounding_box()
            glide((box["x"] + box["width"] * rnd.uniform(0.35, 0.65),
                   box["y"] + box["height"] * rnd.uniform(0.4, 0.65)), rnd.randint(450, 700))
            pg.wait_for_timeout(rnd.randint(120, 260))
            pg.mouse.down()
            pg.wait_for_timeout(90)
            pg.mouse.up()

        def answer(wrong, slow=True):
            s = pg.evaluate(STATE)
            if s["won"]:
                return False
            right = _right(s["q"])
            k = next(i for i, t in enumerate(s["a"]) if t != right) if wrong else s["a"].index(right)
            btn = pg.locator("#answers button").nth(k)
            if slow:
                pg.wait_for_timeout(rnd.randint(500, 900))
                tap(btn)
            else:
                btn.click()
            try:
                pg.wait_for_function(CHANGED, arg=s, timeout=10000)
            except Exception:   # the same question again: answer it right
                t = pg.evaluate(STATE)
                if not t["won"] and right in t["a"]:
                    pg.locator("#answers button").nth(t["a"].index(right)).click()
                    pg.wait_for_timeout(1500)
            return True

        def scroll(to_y, seconds):
            inner = pg.evaluate(SCROLLER)
            get = ("document.querySelector('[data-video-scroller]').scrollTop" if inner
                   else "scrollY")
            start = pg.evaluate(get)
            t0 = time.time()
            while True:
                f = min(1.0, (time.time() - t0) / max(seconds, 0.1))
                e = f * f * (3 - 2 * f)
                y = start + (to_y(inner) - start) * e
                pg.evaluate(f"document.querySelector('[data-video-scroller]').scrollTop = {y}"
                            if inner else f"scrollTo(0, {y})")
                if f >= 1:
                    break
                pg.wait_for_timeout(16)

        if until_factors:   # answer right, unseen and unheard, until a question with big factors
            for _ in range(300):
                s = pg.evaluate(STATE)
                m = re.search(r"(\d+)\s*[×xX*·]\s*(\d+)", s["q"])
                if m and min(int(m[1]), int(m[2])) >= until_factors:
                    break
                if s["won"] or not answer(False, slow=False):
                    raise SystemExit(f"until_factors={until_factors}: the set ended first")
            else:
                raise SystemExit(f"until_factors={until_factors}: no such question in 300")
            pg.wait_for_timeout(800)
            pg.evaluate(AUDIO_RESTART)
            # the clip starts here, on the screen as it is: a still screen sends no new frame
            # until something moves, so the last one is kept, as of now
            frames[:] = [(time.time(), frames[-1][1])]
            pg.wait_for_timeout(300)
        for st in steps:
            kind = st[0]
            slow = ((kind.startswith("scroll") or kind == "answer") and len(st) > 2
                    and st[-1] == "slow")   # never sped up, like a hold
            if slow:
                st = st[:-1]
                t_slow = time.time()
            if kind == "wait":
                pg.wait_for_timeout(int(float(st[1]) * 1000))
            elif kind == "hold":
                t0 = time.time()
                pg.wait_for_timeout(int(float(st[1]) * 1000))
                holds.append((t0, time.time()))
            elif kind == "scroll":
                def bottom(inner):
                    return pg.evaluate(
                        "(e => e.scrollHeight - e.clientHeight)(document.querySelector('[data-video-scroller]'))"
                        if inner else "document.scrollingElement.scrollHeight - innerHeight")
                scroll(bottom, float(st[1]))
            elif kind == "scroll_for":   # down at a reading pace, not to the end
                start_y = None

                def ahead(inner, secs=float(st[1])):
                    nonlocal start_y
                    get = ("document.querySelector('[data-video-scroller]').scrollTop" if inner
                           else "scrollY")
                    if start_y is None:
                        start_y = pg.evaluate(get)
                    return start_y + 60 * secs * width / 405   # 60 px a second on a phone
                scroll(ahead, float(st[1]))
            elif kind in ("scroll_to", "scroll_until"):
                # a CSS selector, else words on the page (the first match below the top third
                # of the screen, so a name already in view is passed over); found once, before
                # the scroll; nothing found stops the recording rather than scroll nowhere
                inner = pg.evaluate(SCROLLER)
                goal = pg.evaluate(FIND_Y, [st[1], kind == "scroll_until", bool(inner)])
                if goal is None:
                    raise SystemExit(f"{kind} {st[1]!r}: nothing on the page matches it, as a "
                                     "CSS selector or as words")
                scroll(lambda inner, goal=goal: goal, float(st[2]))
            elif kind == "scroll_by":   # N lines of body text from here, up or down
                inner = pg.evaluate(SCROLLER)
                goal = pg.evaluate(
                    "([n, inner]) => { const b = getComputedStyle(document.body);"
                    " let h = parseFloat(b.lineHeight);"
                    " if (!(h > 0)) h = (parseFloat(b.fontSize) || 16) * 1.5;"
                    " const s = inner ? document.querySelector('[data-video-scroller]')"
                    " : document.scrollingElement;"
                    " const max = s.scrollHeight - s.clientHeight;"
                    " return Math.max(0, Math.min(max, s.scrollTop + n * h)); }",
                    [float(st[1]), bool(inner)])
                scroll(lambda inner, goal=goal: goal, float(st[2]))
            elif kind in ("click", "point"):   # a button or link by its words, else CSS
                def find(root):
                    el = root.get_by_role("button", name=st[1]).or_(
                        root.get_by_role("link", name=st[1]))
                    if el.count() == 0:
                        el = root.get_by_text(st[1], exact=False)
                    if el.count() == 0 and re.search(r"\w\.\w+/|^/", st[1]):   # an address
                        el = root.locator(f"a[href*={json.dumps(st[1])}]")
                    if el.count() == 0:
                        el = root.locator(st[1])
                    return el
                # a page opened at #id (build-it#reward): the element inside it comes first
                frag = urllib.parse.unquote(urllib.parse.urlsplit(pg.url).fragment)
                el = None
                if frag:
                    try:
                        el = find(pg.locator(f"[id={json.dumps(frag)}]"))
                        if el.count() == 0:
                            el = None
                    except Exception:   # words that are no CSS selector: the whole page
                        el = None
                el = el if el is not None else find(pg)
                el = el.first
                el.scroll_into_view_if_needed()
                if kind == "point":   # the pointer rests on it: no tap
                    box = el.bounding_box()
                    glide((box["x"] + box["width"] * 0.5, box["y"] + box["height"] * 0.55),
                          rnd.randint(700, 1000))
                    continue
                # a link that opens a new tab opens in this one: the recording follows one tab
                el.evaluate("e => { const a = e.closest('a'); if (a) a.removeAttribute('target'); }")
                tap(el)
                pg.wait_for_timeout(1000)
            elif kind == "answer":
                answer(st[1] == "wrong")
            elif kind == "answers":   # wrong ones only on questions with big factors
                total, n_wrong = int(st[1]), int(st[2])
                big = int(st[3]) if len(st) > 3 else 0
                missed = set()
                for i in range(total):
                    fact = _factors(pg.evaluate(STATE)["q"])
                    wrong = (len(missed) < n_wrong and min(fact) >= big and fact not in missed)
                    if not answer(wrong):
                        break
                    if wrong:
                        missed.add(fact)
                print(f"answers: {total}, wrong on {sorted(missed)}")
                if len(missed) < n_wrong:
                    print(f"WARNING: only {len(missed)} of {n_wrong} wrong answers: too few "
                          f"questions with both factors {big} or more came up")
            elif kind == "play_to_finish":
                fast = float(st[1]) if len(st) > 1 else 6
                pg.wait_for_timeout(600)
                speeds.append((time.time(), fast * float(speed)))
                n = 0
                while n < 300 and answer(False, slow=False):
                    n += 1
                    pg.wait_for_timeout(700)
                pg.wait_for_timeout(1500)
                speeds.append((time.time(), float(speed)))
            elif kind == "skip_easy":   # easy questions answered in fast forward, in view
                t0, fast, skipped = time.time(), float(st[2]) if len(st) > 2 else 6, []
                speeds.append((t0, fast * float(speed)))
                while True:
                    s = pg.evaluate(STATE)
                    if s["won"]:
                        raise SystemExit("skip_easy: the set ended before a hard question")
                    if min(_factors(s["q"])) >= int(st[1]):
                        break
                    skipped.append(s["q"])
                    answer(False)
                speeds.append((time.time(), float(speed)))
                holds.append((t0, time.time()))   # stage 2 does not speed it up again
                print(f"skip_easy: {len(skipped)} skipped {skipped}, then {s['q']}")
            elif kind == "cut":   # the last N seconds recorded so far are left out
                now = time.time()
                speeds.append((now - float(st[1]), CUT))
                speeds.append((now, float(speed)))
            else:
                raise SystemExit(f"unknown step {st!r}")
            if slow:
                holds.append((t_slow, time.time()))
        pg.wait_for_timeout(500)
        if rec is None:
            rec = pg.evaluate(AUDIO_STOP) or False
        cdp.send("Page.stopScreencast")
        end = time.time()
        if last:
            with open(last, "w", encoding="utf-8") as f:
                f.write(pg.url)
        b.close()
    if len(frames) < 1:
        raise SystemExit("the screencast sent no frames")

    speeds.sort(key=lambda x: x[0])

    def speed_at(t):
        s = 1.0
        for t0, v in speeds:
            if t >= t0:
                s = v
        return s

    def span(a, z):   # a stretch of real time, as clip time
        cuts = sorted({a, z} | {t for t, _ in speeds if a < t < z})
        return sum((cuts[i + 1] - cuts[i]) / speed_at(cuts[i]) for i in range(len(cuts) - 1))

    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        f.write("ffconcat version 1.0\n")
        for i, (t, fn) in enumerate(frames):
            d = span(t, frames[i + 1][0] if i + 1 < len(frames) else end)
            f.write(f"file '{fn}'\nduration {max(d, 0.001):.4f}\n")
        f.write(f"file '{frames[-1][1]}'\n")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst]
    if rec:
        audio = os.path.join(tmp, "sound.webm")
        with open(audio, "wb") as f:
            f.write(base64.b64decode(rec["data"]))
        # the sound follows the picture: a sped-up stretch (play_to_finish) plays its sound
        # that much faster, the pitch kept (atempo), and the rest at normal speed
        r0 = rec["start"]
        delay = max(0, round(span(frames[0][0], r0) * 1000)) if r0 > frames[0][0] else 0
        cuts = [r0] + sorted(t for t, _ in speeds if t > r0) + [end]
        parts, labels = [], []
        for i in range(len(cuts) - 1):
            a, z, v = cuts[i] - r0, cuts[i + 1] - r0, speed_at(cuts[i])
            if z <= a or v == CUT:
                continue
            tempo, left = [], v
            while left > 2.0 + 1e-9:
                tempo.append("atempo=2.0")
                left /= 2.0
            if abs(left - 1.0) > 1e-6:
                tempo.append(f"atempo={left:.6f}")
            parts.append(f"[s{i}]atrim=start={a:.4f}:end={z:.4f},asetpts=PTS-STARTPTS"
                         + "".join("," + t for t in tempo) + f"[p{i}]")
            labels.append((f"s{i}", f"p{i}"))
        graph = (f"[1:a]aresample=async=1:first_pts=0,apad=pad_dur={end - r0 + 1:.3f},"
                 f"asplit={len(labels)}" + "".join(f"[{s}]" for s, _ in labels) + ";"
                 + ";".join(parts) + ";"
                 + "".join(f"[{p}]" for _, p in labels)
                 + f"concat=n={len(labels)}:v=0:a=1,adelay={delay}|{delay},apad[a]")
        cmd += ["-i", audio, "-filter_complex", graph,
                "-map", "0:v", "-map", "[a]", "-shortest"]
    else:
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a",
                "-shortest"]
    cmd += ["-vf", f"scale={W}:{H}:flags=lanczos,fps=30", "-c:v", "libx264", "-crf", "16",
            "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-ar", "48000", "-ac", "2", out_mp4]
    subprocess.run(cmd, check=True)
    # the holds, in clip time, beside the clip: stage 2 keeps them at normal speed
    with open(os.path.splitext(out_mp4)[0] + ".holds.json", "w") as f:
        json.dump([[round(span(frames[0][0], a), 3), round(span(frames[0][0], z), 3)]
                   for a, z in holds], f)
    shutil.rmtree(tmp, ignore_errors=True)
    print("clip", out_mp4, f"{len(frames)} frames")
