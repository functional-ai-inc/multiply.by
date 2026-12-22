#!/usr/bin/env python3
"""Render an SVG to a PNG with Chromium (keeps gradients, shadows and text, which ImageMagick's
own renderer drops). Used for every icon and the link preview picture (og-image.png).

Usage: render-svg.py IN.svg OUT.png [WIDTH]
WIDTH in pixels (default: the SVG's own width); the height keeps the SVG's proportions.
"""
import build_python  # first: the venv's Python when this one lacks the build's packages
import re
import sys

from playwright.sync_api import sync_playwright

src, out = sys.argv[1], sys.argv[2]
svg = open(src, encoding="utf-8").read()
root = re.search(r"<svg\b[^>]*>", svg).group(0)
box = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)\s*"', root)
own_w = re.search(r'\bwidth="([\d.]+)', root)
own_h = re.search(r'\bheight="([\d.]+)', root)
w, h = (float(box.group(1)), float(box.group(2))) if box else (float(own_w.group(1)), float(own_h.group(1)))
width = int(sys.argv[3]) if len(sys.argv) > 3 else round(float(own_w.group(1)) if own_w else w)
height = round(width * h / w)
html = ("<!doctype html><html><head><style>html,body{margin:0;background:transparent}"
        f"svg{{display:block;width:{width}px;height:{height}px}}</style></head><body>{svg}</body></html>")
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": width, "height": height})
    pg.set_content(html)
    pg.screenshot(path=out, omit_background=True)
    b.close()
