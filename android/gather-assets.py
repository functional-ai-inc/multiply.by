#!/usr/bin/env python3
"""Copies the multiply.by pages the app bundles into OUT (the app's assets folder).

Usage: python3 gather-assets.py [--web] [OUT]

OUT defaults to app/src/main/assets/site (next to this script). The pages come from the site's
web folder when this script runs inside it (on the multiply.by server), otherwise, or with --web,
they are downloaded from https://multiply.by: the built pages are not in the git repo.

Starts from the front page (/, the game board) and follows every link to a page or file on https://multiply.by that exists, so a new
game reaches the app as soon as the front page links to it. Pages that carry (or will carry) ads, and pages that are not for children,
are never bundled: the app sends them to the browser behind the parental gate.
A photo embedded in more than one page (a game's, and the Catalog's copy of its finish screen) is
stored once, as OUT/photos/NAME, and those pages point to it: share_photos. Only the app's copies
change; the website's pages stay self-contained.
Writes OUT/files.txt, the list the app serves from.
"""
import base64
import collections
import hashlib
import os
import posixpath
import re
import shutil
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
URL = "https://multiply.by"
START = ["/"]
# Never bundled: the service worker, the unfinished FAQ and the promo video's files (/video/promo.mp4,
# 10 MB, its poster and captions: in the app, the footer's Video asks the parental gate and opens the
# video in the phone's browser; MainActivity.kt's VIDEO_SCRIPT, the iOS app's pageScript). About,
# Build It (with its prompts and build notes), /gamify/ and /android/ ARE bundled, so the site's own
# pages open inside the app, not behind the parental gate.
EXCLUDE = ("/sw.js", "/FAQ", "/faq", "/video/promo.")

ABS = re.compile(r"https://multiply\.by(/[A-Za-z0-9._/-]*)")
ROOT = re.compile(r"""["'](/[A-Za-z0-9_-][A-Za-z0-9._/-]*\.(?:png|svg|jpg|webp|js|txt|webmanifest|json|mp3|ogg|wav))["']""")
LINK = re.compile(r"""(?:href|src)=["'](/[A-Za-z0-9._/-]*)["']""")
# Relative links: a file next to the page, or SOURCE's prompt page ("prompt/").
RELATIVE = re.compile(r"""(?:href|src)=["']([A-Za-z0-9_-][A-Za-z0-9._-]*\.(?:txt|png|svg|js)|prompt/)["']""")

# A photo embedded in a page. Small pictures (under about 3 KB) stay where they are.
PHOTO = re.compile(r"data:image/(webp|png|jpeg);base64,([A-Za-z0-9+/]{4000,}={0,2})")


def share_photos(found):
    """Moves each photo embedded in two or more pages of found (path -> bytes) to its own file."""
    pages = {p: d.decode("utf-8") for p, d in found.items() if p.endswith(".html")}
    uses = collections.Counter()
    for html in pages.values():
        uses.update({m[0] for m in PHOTO.finditer(html)})
    photos = {}

    def address(m):
        if uses[m[0]] < 2:
            return m[0]
        data = base64.b64decode(m[2], validate=True)
        path = f"/photos/{hashlib.sha256(data).hexdigest()[:16]}.{m[1]}"
        photos[path] = data
        return path

    for path, html in pages.items():
        new = PHOTO.sub(address, html)
        if new != html:
            found[path] = new.encode("utf-8")
    found.update(photos)
    return len(photos)


class Local:
    """The site's web folder, on the multiply.by server."""
    name = SITE

    def get(self, path):
        full = os.path.join(SITE, path.lstrip("/"))
        if not os.path.isfile(full):
            return None
        with open(full, "rb") as f:
            return f.read()


class Web:
    """The live site, for anyone building from a clone of the repo."""
    name = URL

    def __init__(self):
        self.cache = {}

    def get(self, path):
        if path not in self.cache:
            req = urllib.request.Request(URL + path, headers={"User-Agent": "gather-assets"})
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    self.cache[path] = r.read()
            except urllib.error.HTTPError as e:
                if e.code != 404:
                    raise
                self.cache[path] = None
        return self.cache[path]


def main():
    args = sys.argv[1:]
    web = "--web" in args
    args = [a for a in args if a != "--web"]
    if len(args) > 1 or any(a.startswith("-") for a in args):
        sys.exit(__doc__)
    out = args[0] if args else os.path.join(HERE, "app", "src", "main", "assets", "site")
    on_server = os.path.isfile(os.path.join(SITE, "index.html")) and os.path.isfile(
        os.path.join(SITE, "games", "index.html"))
    source = Web() if web or not on_server else Local()
    print(f"gathering from {source.name}")

    def resolve(path):
        """(site path of the file, its bytes), or None if excluded or not on the site."""
        if re.search(r"(^|/)\.\.?(/|$)", path):  # "/." or "/a/../b/": a folder
            path = posixpath.normpath(path).rstrip("/") + "/"
        if path.endswith("/"):
            path += "index.html"
        elif "." not in path.rsplit("/", 1)[-1]:
            path += "/index.html"            # "/train" is the folder /train/
        if any(path.startswith(e) for e in EXCLUDE):
            return None
        data = source.get(path)
        return None if data is None else (path, data)

    found, queue, missing = {}, list(START), set()
    while queue:
        ref = queue.pop()
        hit = resolve(ref)
        if hit is None:
            if not any(ref.startswith(e) for e in EXCLUDE):
                missing.add(ref)
            continue
        path, data = hit
        if path in found:
            continue
        found[path] = data
        # The Catalog builds each card's prompt address in its script ('/catalog/' + key +
        # '-prompt.json'), where no link pattern sees it: bundle it beside the card's finish screen.
        card = re.fullmatch(r"/catalog/([a-z0-9-]+)\.html", path)
        if card and card[1] != "index":
            queue.append(f"/catalog/{card[1]}-prompt.json")
        if not path.endswith(".html"):
            continue
        html = data.decode("utf-8")
        folder = path.rsplit("/", 1)[0] + "/"
        queue += ABS.findall(html) + ROOT.findall(html) + LINK.findall(html)
        queue += [folder + r for r in RELATIVE.findall(html)]

    shared = share_photos(found)

    if os.path.isdir(out):
        shutil.rmtree(out)
    for path, data in found.items():
        dest = os.path.join(out, path.lstrip("/"))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as f:
            f.write(data)
    with open(os.path.join(out, "files.txt"), "w") as f:
        f.write("".join(p.lstrip("/") + "\n" for p in sorted(found)))

    total = sum(len(d) for d in found.values())
    pages = sorted(p[:-10] for p in found if p.endswith("index.html"))
    print(f"{len(found)} files, {total:,} bytes, in {out}")
    print(f"{shared} photos shared by two or more pages, stored once in photos/")
    print("pages: " + " ".join(pages))
    if missing:
        print("linked but not on the site (the app will gate or 404 them): "
              + " ".join(sorted(missing)))


if __name__ == "__main__":
    main()
