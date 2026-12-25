#!/usr/bin/env python3
"""The animated picture of a game whose own pictures are animated SVG (Dino: the finish screen's
walking T. rex), saved as a standalone .svg for Build It's card and the front page's tile.
It opens the game, asks the game's own drawing function for the picture (the last stage: dinoSvg
over DINOS in older builds, over STAGES since 2026-12-25; pictureSvg on 2026-12-08, dinoScene on 2026-12-14) and
copies in the game's CSS that moves it (the rules naming a class the picture uses, and their
keyframes) and the
colour definitions it fills with (gradients, patterns: kept once elsewhere in the page), so the
file animates by itself in a plain <img>. Sized 412 x 330 like the screenshots (5:4; the
picture fills it, trimmed at the left).
Usage: game-svg.py GAME OUT.svg   (opens $SITE/GAME/, default https://multiply.by)"""
import os, re, sys
from playwright.sync_api import sync_playwright

game, out = sys.argv[1], sys.argv[2]
site = os.environ.get("SITE", "https://multiply.by").rstrip("/")
# The game's function for its picture: each build names it its own way, so try them in turn.
DRAW = {"dino": ["dinoSvg(DINOS.length - 1)", "dinoSvg(STAGES.length - 1)", "pictureSvg(STAGES.length - 1)",
                 "dinoScene(STAGES.length - 1)"]}

with sync_playwright() as p:
    browser = p.chromium.launch()
    pg = browser.new_page()
    pg.goto(f"{site}/{game}/", wait_until="networkidle")
    svg = pg.evaluate("exprs => { for (const e of exprs) { try { return eval(e); } catch (_) {} }"
                      " return ''; }", DRAW[game])
    # The CSS that moves it: every style rule whose selector names a class the picture uses
    # (each build names them its own way: .dn and .dz in older builds, .bthigh, .tail, ... since
    # 2026-12-14), the keyframes those rules' animations name, and any reduced-motion rule for them.
    css = pg.evaluate("""svg => {
        const cls = new Set([...svg.matchAll(/class="([^"]+)"/g)].flatMap(m => m[1].split(/\\s+/)));
        const names = s => (s.match(/\\.[-\\w]+/g) || []).map(c => c.slice(1));
        const uses = sel => names(sel).some(c => cls.has(c));
        const rules = [], frames = {}, media = [];
        const walk = list => { for (const r of list) {
            if (r instanceof CSSKeyframesRule) frames[r.name] = r.cssText;
            else if (r instanceof CSSStyleRule && uses(r.selectorText)) rules.push(r);
            else if (r instanceof CSSMediaRule) {
                if (/prefers-reduced-motion/.test(r.conditionText)) {
                    if ([...r.cssRules].some(x => x.selectorText && uses(x.selectorText))) media.push(r.cssText);
                } else walk(r.cssRules); } } };
        for (const sheet of document.styleSheets) walk(sheet.cssRules);
        const used = new Set();
        for (const r of rules) for (const prop of ['animation-name', 'animation']) {
            for (const w of (r.style.getPropertyValue(prop) || '').split(/[\\s,]+/)) if (frames[w]) used.add(w); }
        return [...rules.map(r => r.cssText), ...[...used].map(n => frames[n]), ...media].join('\\n'); }""", svg)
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
if 'preserveAspectRatio="' in svg.split(">", 1)[0]:  # any value (meet would leave bands)
    svg = re.sub(r'preserveAspectRatio="[^"]*"', 'preserveAspectRatio="xMaxYMid slice"', svg, count=1)
else:
    svg = svg.replace("<svg ", '<svg preserveAspectRatio="xMaxYMid slice" ', 1)
head, rest = svg.split(">", 1)
with open(out, "w") as f:
    f.write(head + "><style>\n" + css + "\n</style>" + (f"<defs>{defs}</defs>" if defs else "") + rest + "\n")
print(f"{game}: {out}")
