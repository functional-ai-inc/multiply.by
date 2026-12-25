#!/usr/bin/env python3
"""Copy a game's own block from its finish screen (its facts) into one page for the Catalog.

Usage: extract.py GAME OUT.html   (GAME is the folder, e.g. trains: https://multiply.by/trains/)

Opens the game (at $SITE, default the live site; the top-level make runs this under serve-local),
taps "Game details" (#pause-btn, or the button saying so: ChatGPT's #details-btn; at the end of
How to Play, or on the game screen in a game built before 2026-12-14; the finish screen in its "so far" form) and copies out, as they are on the
screen, the parts the Catalog shows:
THE GAME'S OWN BLOCK: everything after the games grid ("Plane Facts", "Why Dots?", ...).
The win line, Keep playing, the row of stage pictures, the results line, Practice your mistakes and
the games grid are left out.
The copy keeps the game's own CSS (every <style>), the chain of elements around the parts (same tags,
ids and classes, made plain boxes, so the game's selectors still match) and the SVG definitions the
parts use from elsewhere in the page. No game code runs in it: pictures drawn on a <canvas> are
copied as images, CSS animations in the game's own block always run
(the walking dinosaurs), even where the game pauses them until its script sees them. A <base> tag points to the
game's folder, so its relative addresses still work. A small script tells the page around it
(the Catalog's <iframe>) its height: postMessage({catalog: GAME, height}).
THE ITEMS: each picture card of the own block (one robot, one plane, ...) gets the id GAME-1,
GAME-2, ... in page order; the Catalog's address ending in #GAME-N (e.g. /catalog/#robot-3) scrolls
the page to that item, and the video's scroll_to finds them inside the Catalog's iframes.
"""
import json, os, re, sys
from playwright.sync_api import sync_playwright

game, out = sys.argv[1], sys.argv[2]
# Games whose own block shows the player's progress: this many right answers first, so the copy
# shows it (Reward: the certificate, 32 of its 36 squares uncovered, as on Build It).
# Such a block may also stand above the games grid (Reward since 2026-12-25): with nothing after the grid,
# the block with the biggest picture above it is copied.
PLAY = {"reward": 32}
site = os.environ.get("SITE", "https://multiply.by").rstrip("/")
url = f"{site}/{game}/"

EXTRACT = r"""([GAME, ABOVE]) => {
  const visible = e => e && e.getClientRects().length;
  const grid = [...document.querySelectorAll('.games-grid, #games-grid, #game-grid, .grid-games')].find(visible)
    // whatever its class (ChatGPT's Trains, 2026-12-25): the element that holds the games' thumbnails
    || [...document.querySelectorAll('nav, div, section, ul')].filter(e => visible(e)
         && e.querySelectorAll('img[src*="/thumbnails/"]').length > 5).pop();
  if (!grid) return {error: 'no games grid on the finish screen'};
  const panel = grid.parentElement;
  const kids = [...panel.children].filter(c => !/^(SCRIPT|TEMPLATE|STYLE)$/.test(c.tagName));
  const at = kids.indexOf(grid);
  let above = false;
  let own = kids.slice(at + 1).filter(c => (c.textContent || '').trim() || c.querySelector('img, svg, canvas'));
  if (!own.length && ABOVE) {
    // the block with the biggest picture above the grid
    const area = e => Math.max(0, ...[...e.querySelectorAll('svg, img, canvas')].map(p => {
      const b = p.getBoundingClientRect(); return b.width * b.height; }));
    own = kids.slice(0, at).filter(area).sort((a, b) => area(b) - area(a)).slice(0, 1);
    above = true;
  }
  if (!own.length) return {error: 'nothing after the games grid'};

  // deep copies, canvases as pictures
  const copy = e => {
    const c = e.cloneNode(true);
    const a = [...e.querySelectorAll('canvas')], b = [...c.querySelectorAll('canvas')];
    a.forEach((cv, i) => { try {
      const img = document.createElement('img');
      img.src = cv.toDataURL(); img.className = cv.className; img.id = cv.id;
      img.style.cssText = cv.style.cssText;
      const r = cv.getBoundingClientRect();
      if (!img.style.width && r.width) img.style.width = r.width + 'px';
      b[i].replaceWith(img);
    } catch (err) {} });
    return c;
  };
  // the chain from <body> to the panel, as plain boxes with the same tags, ids and classes
  const chain = [];
  for (let e = panel; e && e !== document.body; e = e.parentElement) chain.unshift(e);
  const shell = e => {
    const s = document.createElement(e.tagName.toLowerCase());
    for (const at of e.attributes) if (/^(id|class|lang|dir|data-[\w-]+)$/.test(at.name)) s.setAttribute(at.name, at.value);
    s.setAttribute('data-cat-shell', '');
    return s;
  };
  const root = shell(chain[0]); let inner = root;
  for (const e of chain.slice(1)) { const s = shell(e); inner.appendChild(s); inner = s; }
  inner.setAttribute('data-cat-panel', '');
  for (const o of own) { const c = copy(o); c.setAttribute('data-cat-own', '');
    // as wide as in the game (its CSS for low screens would shrink it in the Catalog's low frame), centered
    if (above) c.style.cssText += `;width:${Math.round(o.getBoundingClientRect().width)}px !important;max-width:100% !important;margin:0 auto !important`;
    inner.appendChild(c); }

  // THE ITEMS (one robot, one plane, one fact card): the shallowest row of 2 or more sibling
  // elements of the same tag and class in the own block, each with a picture or a heading, get
  // the ids GAME-1, GAME-2, ... in page order, so a link or the video can go straight to one.
  const items = (() => {
    let level = [...inner.children].filter(c => c.hasAttribute('data-cat-own')), parents = [inner];
    while (parents.length) {
      let best = [];
      for (const par of parents) {
        const groups = {};
        for (const k of par.children) {
          if (!k.querySelector('svg, img, canvas, h1, h2, h3, h4, h5, h6')) continue;
          const key = k.tagName + '.' + (k.getAttribute('class') || '');
          (groups[key] = groups[key] || []).push(k);
        }
        for (const g of Object.values(groups)) if (g.length >= 2 && g.length > best.length) best = g;
      }
      if (best.length) return best;
      parents = parents.flatMap(e => [...e.children]);
    }
    return [];
  })();
  items.forEach((e, i) => {
    const id = GAME + '-' + (i + 1);
    if (!e.id) e.id = id;
    else { const a = document.createElement('span'); a.id = id; e.prepend(a); }
    e.setAttribute('data-cat-item', String(i + 1));
  });

  // SVG definitions used from elsewhere in the page (<use href="#x">, fill="url(#x)")
  const styles = [...document.querySelectorAll('style, link[rel~="stylesheet"]')].map(s => s.outerHTML);
  const used = new Set(), html = root.outerHTML + styles.join('');
  for (const m of html.matchAll(/(?:href="#|url\(\s*['"]?#)([\w:.-]+)/g)) used.add(m[1]);
  const defs = [];
  const have = new Set([...root.querySelectorAll('[id]')].map(e => e.id));
  for (const id of used) {
    if (have.has(id)) continue;
    const e = document.getElementById(id);
    if (e && e.closest('svg') && e.tagName.toLowerCase() !== 'svg') defs.push(e.outerHTML);
    else if (e && e.tagName.toLowerCase() === 'svg') defs.push(e.outerHTML);
  }
  const body = document.body;
  const bodyAttrs = [...body.attributes].filter(a => /^(class|lang|dir|data-[\w-]+)$/.test(a.name))
    .map(a => `${a.name}="${a.value.replace(/&/g, '&amp;').replace(/"/g, '&quot;')}"`).join(' ');
  const panelBg = getComputedStyle(panel).backgroundColor;
  return {styles, defs, html: root.outerHTML, bodyAttrs, htmlAttrs: document.documentElement.getAttribute('lang') || 'en',
          panelBg, title: document.title, items: items.length,
          parts: own.map(o => (o.id || o.getAttribute('class') || o.tagName) + ': ' + (o.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 60))};
}"""

# Plain boxes for the chain around the parts: the finish screen is an overlay (fixed, full screen,
# scrolling inside itself); here it is an ordinary page as tall as its content.
OVERRIDE = """<style>
html, body { height: auto !important; min-height: 0 !important; max-height: none !important;
  overflow: visible !important; position: static !important; }
body { margin: 0 !important; padding: 0 !important; display: flow-root !important; }
body::before, body::after { display: none !important; }
/* A swipe over the copy scrolls the catalog page: the game's "touch-action: none" (game area) and
   "overscroll-behavior: none" (html, body) would keep it in the frame, which does not scroll. */
html, body, html body * { touch-action: auto !important; overscroll-behavior: auto !important; }
[data-cat-shell] { position: static !important; display: block !important; inset: auto !important;
  transform: none !important; width: auto !important; height: auto !important; min-height: 0 !important;
  max-height: none !important; overflow: visible !important; opacity: 1 !important;
  visibility: visible !important; margin: 0 !important; animation: none !important;
  pointer-events: auto !important; }
[data-cat-shell]:not([data-cat-panel]) { background: transparent !important; padding: 0 !important;
  border: 0 !important; box-shadow: none !important; backdrop-filter: none !important; }
[data-cat-panel] { max-width: none !important; border-radius: 0 !important; box-shadow: none !important;
  border: 0 !important; padding-top: 12px !important; padding-bottom: 12px !important; }
/* The game's own block: its CSS animations always run (a game may pause pictures until its script
   sees them on screen, e.g. the walking dinosaurs; no game script runs here). More specific than
   a game's own "paused !important" rule. */
html body [data-cat-panel] [data-cat-own] * { animation-play-state: running !important; }
</style>"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 768, "height": 1024})
    pg = ctx.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(url, wait_until="networkidle")
    pg.wait_for_timeout(800)
    for move in range(PLAY.get(game, 0)):
        # the right answer to "7 x 8", or a missing factor ("9 x ? = 81"), as build-it/thumbs.py
        q = pg.locator("#question, #question-text").first.inner_text().strip()
        mf = (re.search(r"(\d+)\s*[x×]\s*(?:_+|\?)\s*=\s*(\d+)", q)
              or re.search(r"(?:_+|\?)\s*[x×]\s*(\d+)\s*=\s*(\d+)", q))
        m = re.search(r"(\d+)\s*[x×]\s*(\d+)", q)
        if not (mf or m):
            sys.exit(f"{game}: move {move + 1}: no question found in {q!r}")
        answer = str(int(mf[2]) // int(mf[1])) if mf else str(int(m[1]) * int(m[2]))
        texts = pg.evaluate("""() => [...document.querySelectorAll('#answers button')].map((x, i) => {
          let l = x.innerText.trim().split(String.fromCharCode(10)).map(t => t.trim()).filter(Boolean);
          if (l.length > 1) { const k = l.lastIndexOf(String(i + 1)); if (k >= 0) l.splice(k, 1); }
          return (l.pop() || '').trim(); })""")
        pg.locator("#answers button").nth(texts.index(answer)).click()
        try:  # the same question can come twice in a row: then just answer it again
            pg.wait_for_function("q => (document.getElementById('question') || document.getElementById('question-text')).innerText.trim() !== q",
                                 arg=q, timeout=5000)
        except Exception:
            pass
        pg.wait_for_timeout(700)
    if PLAY.get(game):
        pg.wait_for_timeout(1500)
    # #pause-btn, or (a build that named it otherwise, e.g. ChatGPT's #details-btn) the visible
    # button saying Game details: found by what it says, as page-check.py does
    details = lambda: pg.locator("#pause-btn:visible").or_(pg.locator(
        "button:visible", has_text=re.compile(r"^\s*game details\s*$", re.I)))
    btn = details()
    if not btn.count():
        # since 2026-12-14 at the end of How to Play (RULES; on 768px wide it is in the bar)
        rules = pg.locator("button:visible, a:visible", has_text="RULES")
        if not rules.count():  # RULES in the menu panel (a build that keeps the menu button)
            menu = pg.locator("#menu-toggle:visible, button[aria-label='Menu' i]:visible")
            if menu.count():
                menu.first.click()
                pg.wait_for_timeout(300)
                rules = pg.locator("button:visible, a:visible", has_text="RULES")
        if rules.count():
            rules.first.click()
            pg.wait_for_timeout(400)
            btn = details()
    if not btn.count():
        sys.exit(f"{game}: no 'Game details' button")
    btn.first.click()
    pg.wait_for_timeout(1500)  # pictures and animations settle
    r = pg.evaluate(EXTRACT, [game, game in PLAY])
    browser.close()
if "error" in r:
    sys.exit(f"{game}: {r['error']}")
for part in r["parts"]:
    print(f"{game}: {part}")
print(f"{game}: {r['items']} items, ids {game}-1 to {game}-{r['items']}" if r["items"] else f"{game}: no items")
height = ("<script>(() => { const send = () => parent.postMessage({catalog: %s, height: "
          "Math.ceil(document.body.getBoundingClientRect().height)}, '*'); addEventListener('load', send); "
          "new ResizeObserver(send).observe(document.body); })();</script>" % json.dumps(game))
# The Catalog's address ending in #GAME-N (e.g. #robot-3): scroll the page around the copy so that
# item is at the top, when the copy has loaded and again whenever the page's height changes in the
# next 10 seconds (the copies above it grow as they load), unless the reader has scrolled, touched
# or pressed a key in the meantime. A copy far down is still lazy: the first copy to run loads it.
jump = r"""<script>(() => { try {
  const P = parent, f = frameElement; if (!f || P === window) return;
  let id; try { id = decodeURIComponent(P.location.hash.slice(1)); } catch (e) { return; }
  // another game's item: its copy may be far down, not loaded yet (loading="lazy"): load it now
  const m = /^([\w-]+)-\d+$/.exec(id || '');
  if (m) for (const o of P.document.querySelectorAll('iframe[loading="lazy"]'))
    if (o.src.split('/').pop() === m[1] + '.html') o.loading = 'eager';
  const el = id && document.getElementById(id); if (!el) return;
  let moved = false; const stop = () => { moved = true; };
  for (const t of ['wheel', 'touchstart', 'keydown']) P.addEventListener(t, stop, {once: true, passive: true});
  const go = () => { if (moved) return;
    P.scrollTo(0, P.scrollY + f.getBoundingClientRect().top + el.getBoundingClientRect().top - 8); };
  if (document.readyState === 'complete') go(); else addEventListener('load', go);
  // the copies above it load later (lazy) and grow: follow the page's height for 10 seconds
  const ro = new P.ResizeObserver(go); ro.observe(P.document.body);
  setTimeout(() => ro.disconnect(), 10000);
} catch (e) {} })();</script>"""
defs = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'
        + "".join(r["defs"]) + "</defs></svg>") if r["defs"] else ""
page = f"""<!DOCTYPE html>
<html lang="{r['htmlAttrs']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<base href="../{game}/" target="_top">
<title>{r['title']} (finish screen)</title>
{''.join(r['styles'])}
{OVERRIDE}
<style>html, body {{ background: {r['panelBg'] if r['panelBg'] not in ('rgba(0, 0, 0, 0)', 'transparent') else '#fff'} !important; }}</style>
</head>
<body {r['bodyAttrs']}>
{defs}
{r['html']}
{height}
{jump}
</body>
</html>
"""
with open(out, "w", encoding="utf-8") as f:
    f.write(page)
