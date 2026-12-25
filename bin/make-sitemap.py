#!/usr/bin/env python3
"""Write sitemap.xml for https://multiply.by/ to standard output: one <url> per public page, its
<lastmod> the date its file last changed (so a rebuild updates it). Run by make.
Pages are listed by hand below: the model-comparison copies (e.g. /trains/carbon/) are left out on
purpose, and a new game is added here."""
import os, sys, time

SITE = "https://multiply.by/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the site folder, above bin/
# (path, the file served there, priority)
PAGES = [
    ("", "index.html", "1.0"),             # the front page: the game board
    ("monster/", "monster/index.html", "0.8"),
    ("trains/", "trains/index.html", "0.8"),
    ("dino/", "dino/index.html", "0.8"),
    ("robot/", "robot/index.html", "0.8"),
    ("planes/", "planes/index.html", "0.8"),
    ("reward/", "reward/index.html", "0.8"),
    ("chinese/", "chinese/index.html", "0.8"),
    ("blocks/", "blocks/index.html", "0.8"),
    ("evolution/", "evolution/index.html", "0.8"),
    ("test/", "test/index.html", "0.8"),
    ("dots/", "dots/index.html", "0.8"),
    ("base/", "base/index.html", "0.7"),
    ("build-it/", "build-it/index.html", "0.6"),
    ("catalog/", "catalog/index.html", "0.6"),
    ("about/", "about/index.html", "0.5"),
    ("security/", "security/index.html", "0.5"),  # what three AI models find in the build prompt
    ("reviews/", "reviews/index.html", "0.5"),  # an AI model's reviews of the build prompt and the site
    ("gamify/", "gamify/index.html", "0.5"),  # one file for building a gamified game in any chatbot
    ("android/", "android/index.html", "0.4"),  # the Android app notes (ANDROID.md)
    ("f-droid/", "f-droid/index.html", "0.4"),  # the F-Droid notes (F-DROID.md)
    ("amazon/", "amazon/index.html", "0.4"),  # the Amazon Appstore notes (AMAZON.md)
    ("ios/", "ios/index.html", "0.4"),  # the iOS app notes (IOS.md)
]

out = ['<?xml version="1.0" encoding="UTF-8"?>',
       '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for path, file, priority in PAGES:
    page = os.path.join(ROOT, file)
    if not os.path.isfile(page):
        sys.exit(f"make-sitemap: {page} is missing")
    lastmod = time.strftime("%Y-%m-%d", time.gmtime(os.path.getmtime(page)))
    out += ["  <url>", f"    <loc>{SITE}{path}</loc>", f"    <lastmod>{lastmod}</lastmod>",
            f"    <priority>{priority}</priority>", "  </url>"]
out.append("</urlset>")
print("\n".join(out))
