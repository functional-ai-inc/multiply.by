#!/usr/bin/env python3
"""Check that a built page pasted layout.txt's SITE FRAME CODE unchanged.

Usage: frame-check.py [--layout PATH_OR_URL] PAGE.html ...

The CSS and the JavaScript block must appear in the page as they are (whitespace may differ).
Each line of the HTML block must appear, in order, except its slots: the tagline's text and
SOURCE's address (only the part before them is checked), the HTML comments (MUTE, RULES) and
the current page's mark (` aria-current="page"`, removed from the page before the HTML check).
layout.txt is read from specs/ in the site folder (above this script's bin/), or else from https://multiply.by/specs/layout.txt.
Exits non-zero, naming the first difference, if a page redrew the frame.
"""
import os
import re
import sys
import urllib.request

LAYOUT_URL = "https://multiply.by/specs/layout.txt"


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


def first_difference(want, page):
    """The part of `want` from where the longest prefix found in `page` stops."""
    lo, hi = 0, len(want)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if want[:mid] in page:
            lo = mid
        else:
            hi = mid - 1
    return lo, want[lo:lo + 120]


def check(path, layout):
    layout = layout[layout.index("SITE FRAME CODE (CRITICAL"):]
    css = norm(block(layout, "THE CSS:", "THE JAVASCRIPT:"))
    js_raw = block(layout, "THE JAVASCRIPT:", "/* END OF SITE FRAME SCRIPT */")
    js = norm(js_raw + "\n/* END OF SITE FRAME SCRIPT */")
    html = block(layout, "THE HTML:", "THE CSS:")
    page = norm(open(path, encoding="utf-8").read())
    errors = []
    for name, want in (("CSS", css), ("JavaScript", js)):
        if want not in page:
            at, text = first_difference(want, page)
            errors.append(f"the frame's {name} block was changed (from character {at}): {text!r}")
    page_html = page.replace(' aria-current="page"', "")  # THE CURRENT PAGE slot
    pos = 0
    for line in html.split("\n"):
        line = line.strip()
        if not line or line.startswith("<!--") or line.startswith("("):
            continue
        if 'id="tagline"' in line:
            line = line[:line.index("</strong>") + len("</strong>")]
        elif 'id="source-link"' in line:
            line = line[:line.index('href="') + len('href="')]
        line = norm(re.sub(r"\s*<!--.*?-->\s*", "", line))
        at = page_html.find(line, pos)
        if at < 0:
            errors.append(f"the frame's HTML is missing or changed: {line[:120]!r}")
            break
        pos = at + len(line)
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
