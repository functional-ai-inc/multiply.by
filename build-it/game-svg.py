#!/usr/bin/env python3
"""The animated picture of a game whose own pictures are animated SVG (Dino: the finish screen's
walking T. rex), saved as a standalone .svg for Build It's card and the front page's tile.
It opens the game, asks the game's own drawing function for the picture (the last stage: dinoSvg
in older builds, pictureSvg over STAGES since the 2026-12-08 build) and copies in the game's CSS
that moves it (the rules and keyframes named with the picture's class, .dn or .dz) and the
colour definitions it fills with (gradients, patterns: kept once elsewhere in the page), so the
file animates by itself in a plain <img>. Sized 412 x 330 like the screenshots (5:4; the
picture fills it, trimmed at the left).
Usage: game-svg.py GAME OUT.svg   (opens $SITE/GAME/, default https://multiply.by)"""
import os, sys
from playwright.sync_api import sync_playwright

game, out = sys.argv[1], sys.argv[2]
site = os.environ.get("SITE", "https://multiply.by").rstrip("/")
# The game's function for its picture: each build names it its own way, so try them in turn.
DRAW = {"dino": ["dinoSvg(DINOS.length - 1)", "pictureSvg(STAGES.length - 1)"]}

with sync_playwright() as p:
    browser = p.chromium.launch()
    pg = browser.new_page()
    pg.goto(f"{site}/{game}/", wait_until="networkidle")
    svg = pg.evaluate("exprs => { for (const e of exprs) { try { return eval(e); } catch (_) {} }"
                      " return ''; }", DRAW[game])
    # The picture's own class (dn, dz, ...) names its CSS rules and keyframes.
    cls = pg.evaluate("svg => { const d = document.createElement('div'); d.innerHTML = svg;"
                      " const e = d.firstElementChild; return e ? e.classList[0] || '' : ''; }", svg)
    css = pg.evaluate("""cls => { const out = [], sel = new RegExp('(^|[ ,])\\\\.' + cls + '\\\\b');
        for (const sheet of document.styleSheets) for (const r of sheet.cssRules) {
            if (r instanceof CSSKeyframesRule ? r.name.startsWith(cls + '-')
                : r instanceof CSSStyleRule && sel.test(r.selectorText)) out.push(r.cssText);
            else if (r instanceof CSSMediaRule && /prefers-reduced-motion/.test(r.conditionText)
                     && r.cssText.includes('.' + cls)) out.push(r.cssText); }
        return out.join('\\n'); }""", cls)
    # The gradients and patterns the picture fills with (url(#id), href="#id") are defined once
    # elsewhere in the game page: copy each one in, and whatever those refer to in turn.
    defs = pg.evaluate("""svg => { const seen = new Set(), out = [];
        const refs = t => [...t.matchAll(/url\\(['"]?#([^)'"]+)['"]?\\)|href="#([^"]+)"/g)].map(m => m[1] || m[2]);
        let todo = refs(svg);
        while (todo.length) { const id = todo.pop(); if (seen.has(id)) continue; seen.add(id);
            if (svg.includes('id="' + id + '"')) continue;
            const el = document.getElementById(id);
            if (!el) continue;
            out.push(el.outerHTML); todo.push(...refs(el.outerHTML)); }
        return out.join(''); }""", svg)
    browser.close()

if not svg.startswith("<svg") or "@keyframes" not in css:
    sys.exit(f"{game}: no picture or no animation found")
svg = svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" width="412" height="330" ', 1)
# Trimmed at the left (the tail's tip), never the right: the T. rex faces right, and a centred
# trim cuts off its snout.
if 'preserveAspectRatio="' in svg.split(">", 1)[0]:
    svg = svg.replace('preserveAspectRatio="xMidYMid slice"', 'preserveAspectRatio="xMaxYMid slice"', 1)
else:
    svg = svg.replace("<svg ", '<svg preserveAspectRatio="xMaxYMid slice" ', 1)
head, rest = svg.split(">", 1)
with open(out, "w") as f:
    f.write(head + "><style>\n" + css + "\n</style>" + (f"<defs>{defs}</defs>" if defs else "") + rest + "\n")
print(f"{game}: {out}")
