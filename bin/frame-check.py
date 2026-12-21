#!/usr/bin/env python3
"""Check that a built page pasted layout.txt's SITE FRAME CODE unchanged in what it does.

Usage: frame-check.py [--layout PATH_OR_URL] PAGE.html ...

Since 2026-12-07 a page passes when its frame is the same CODE, however it is formatted: a model
that minifies the frame (shorter comments, `<circle/>` for `<circle></circle>`, merged `const`s,
renamed local variables, `.5rem` for `0.5rem`, `#0002` for `rgba(0,0,0,0.15)`) has not changed it.
- CSS: compared declaration by declaration (selector, property, value, inside its @media), values
  normalised (numbers, colours within a small tolerance, `!important` spacing). A declaration with
  a DIFFERENT value fails. MISSING declarations are listed; more than MAX_MISSING (10%) of them
  fails (a redrawn frame is missing nearly all; a minifier that drops rules which cannot apply to
  the page, such as the current-page mark on a game, a few).
- JavaScript: every string literal of the frame's script (ids, URLs, share texts, event names)
  must be in the page's scripts: renamed variables pass, dropped or rewritten code does not. What
  the code does is tested by play-test.py (the menu panel) and page-check.py.
- HTML: each line of the HTML block must appear, in order, except its slots: the tagline's text
  and SOURCE's address (only the part before them is checked), the HTML comments (MUTE, RULES)
  and the current page's mark (` aria-current="page"`, removed from the page first). `<x .../>`
  counts as `<x ...></x>`. The SHARE slot (the lines between `<!-- SHARE` and `<!-- /SHARE -->`)
  is skipped on a page without `id="share-site"`: game pages leave it out (since 2026-12-21).
layout.txt is read from specs/ in the site folder (above this script's bin/), or else from
https://multiply.by/specs/layout.txt. Exits non-zero, naming the differences, if a page changed
the frame.
"""
import os
import re
import sys
import urllib.request

LAYOUT_URL = "https://multiply.by/specs/layout.txt"
MAX_MISSING = 0.10
VOID = ("img", "br", "hr", "input", "meta", "link", "source", "area", "col", "embed", "wbr")


def read_layout(where):
    if where.startswith("http"):
        with urllib.request.urlopen(where) as r:
            return r.read().decode("utf-8")
    return open(where, encoding="utf-8").read()


def block(text, start, end):
    a = text.index(start) + len(start)
    b = text.index(end, a)
    lines = text[a:b].split("\n")
    return "\n".join(l[4:] if l.startswith("    ") else l for l in lines).strip()


def norm(s):
    s = re.sub(r"\s+", " ", s)
    return re.sub(r">\s+<", "><", s).strip()


def selfclose(s):
    """`<x .../>` as `<x ...></x>` (a void element just loses its slash)."""
    def f(m):
        tag, attrs = m.group(1), m.group(2).rstrip()
        return f"<{tag}{attrs}>" if tag.lower() in VOID else f"<{tag}{attrs}></{tag}>"
    return re.sub(r"<(\w+)([^<>]*?)\s*/>", f, s)


def color(tok):
    """A colour token as (r, g, b, a), or None."""
    t = tok.lower()
    names = {"white": (255, 255, 255, 1.0), "black": (0, 0, 0, 1.0), "transparent": (0, 0, 0, 0.0)}
    if t in names:
        return names[t]
    m = re.fullmatch(r"#([0-9a-f]{3,8})", t)
    if m and len(m[1]) in (3, 4, 6, 8):
        h = m[1]
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h)
        a = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)
    m = re.fullmatch(r"rgba?\(([\d.]+),([\d.]+),([\d.]+)(?:,([\d.]+))?\)", t)
    if m:
        return (float(m[1]), float(m[2]), float(m[3]), float(m[4]) if m[4] else 1.0)
    return None


def value_tokens(v):
    v = v.strip().lower().replace("!important", " !important")
    v = re.sub(r"(?<![\w.])0\.(\d)", r".\1", v)
    v = re.sub(r"\s*([,()/])\s*", r"\1", v)
    return re.findall(r"rgba?\([^)]*\)|[^\s]+", v)


def same_value(a, b):
    ta, tb = value_tokens(a), value_tokens(b)
    if len(ta) != len(tb):
        return False
    for x, y in zip(ta, tb):
        if x == y:
            continue
        cx, cy = color(x), color(y)
        if not (cx and cy and all(abs(p - q) <= 3 for p, q in zip(cx[:3], cy[:3]))
                and abs(cx[3] - cy[3]) <= 0.03):
            return False
    return True


def declarations(css):
    """{(media, selector, property): value} of a stylesheet (comments dropped)."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out = {}

    def walk(t, ctx):
        i = 0
        while True:
            m = re.compile(r"([^{}]+)\{").search(t, i)
            if not m:
                return
            head, depth, j = m.group(1).strip(), 1, m.end()
            while depth and j < len(t):
                depth += {"{": 1, "}": -1}.get(t[j], 0)
                j += 1
            body = t[m.end():j - 1]
            if head.startswith(("@media", "@supports")):
                walk(body, ctx + (re.sub(r"\s+", "", head.lower()),))
            elif not head.startswith("@"):
                for sel in head.split(","):
                    sel = re.sub(r"\s*([>+~])\s*", r"\1", sel.strip())
                    sel = re.sub(r"\s+", " ", sel).replace("'", '"')
                    for d in body.split(";"):
                        if ":" in d:
                            prop, val = d.split(":", 1)
                            out[(ctx, sel, prop.strip().lower())] = val.strip()
            i = j

    walk(css, ())
    return out


def strings(js):
    """The string literals of a script, quotes dropped."""
    js = re.sub(r"/\*.*?\*/", "", js, flags=re.S)
    lits = re.findall(r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|`[^`]*`', js)
    return {m[1:-1] for m in lits}


def check(path, layout):
    layout = layout[layout.index("SITE FRAME CODE (CRITICAL"):]
    css = block(layout, "THE CSS:", "THE JAVASCRIPT:")
    js = block(layout, "THE JAVASCRIPT:", "/* END OF SITE FRAME SCRIPT */")
    html = block(layout, "THE HTML:", "THE CSS:")
    raw = open(path, encoding="utf-8").read()
    errors, notes = [], []

    want = declarations(css)
    have = declarations(" ".join(re.findall(r"<style[^>]*>(.*?)</style>", raw, re.S | re.I)))
    missing = [k for k in want if k not in have]
    changed = [k for k in want if k in have and not same_value(want[k], have[k])]

    def show(k):
        return " ".join(k[0] + (k[1],)) + " { " + k[2]

    for k in changed[:8]:
        errors.append(f"the frame's CSS was changed: {show(k)}: {want[k]} }} is {have[k]!r}")
    if len(changed) > 8:
        errors.append(f"... and {len(changed) - 8} more changed CSS declarations")
    if missing:
        msg = (f"{len(missing)} of the frame's {len(want)} CSS declarations are missing: "
               + "; ".join(show(k) + " }" for k in missing[:12]) + (" ..." if len(missing) > 12 else ""))
        (errors if len(missing) > MAX_MISSING * len(want) else notes).append(msg)

    page_js = " ".join(re.findall(r"<script[^>]*>(.*?)</script>", raw, re.S | re.I))
    page_strings = strings(page_js)
    lost = sorted(x for x in strings(js) if x.strip() and x not in page_strings and x not in page_js)
    if lost:
        errors.append(f"the frame's JavaScript was changed: {len(lost)} of its strings are missing: "
                      + ", ".join(repr(x[:50]) for x in lost[:8]))

    page_html = norm(selfclose(raw)).replace(' aria-current="page"', "")  # THE CURRENT PAGE slot
    pos = 0
    has_share = 'id="share-site"' in raw
    in_share = False
    for line in html.split("\n"):
        line = line.strip()
        if line.startswith("<!-- SHARE"):
            in_share = True
        elif line.startswith("<!-- /SHARE"):
            in_share = False
        if not line or line.startswith("<!--") or line.startswith("("):
            continue
        if in_share and not has_share:
            continue
        if 'id="tagline"' in line:
            line = line[:line.index("</strong>") + len("</strong>")]
        elif 'id="source-link"' in line:
            line = line[:line.index('href="') + len('href="')]
        line = norm(selfclose(re.sub(r"\s*<!--.*?-->\s*", "", line)))
        at = page_html.find(line, pos)
        if at < 0:
            errors.append(f"the frame's HTML is missing or changed: {line[:120]!r}")
            break
        pos = at + len(line)

    for n in notes:
        print(f"{path}: note: {n}", file=sys.stderr)
    for e in errors:
        print(f"{path}: {e}", file=sys.stderr)
    if not errors:
        print(f"{path}: site frame OK")
    return not errors


def main():
    args = sys.argv[1:]
    where = None
    if args[:1] == ["--layout"]:
        where, args = args[1], args[2:]
    if not args:
        sys.exit(__doc__)
    if where is None:
        here = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "specs", "layout.txt")
        where = here if os.path.exists(here) else LAYOUT_URL
    layout = read_layout(where)
    ok = all([check(p, layout) for p in args])
    sys.exit(0 if ok else 1)


main()
