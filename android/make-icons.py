#!/usr/bin/env python3
"""Makes the app's icon files from one design: the "x" in angle brackets, glowing green on black, like
an old terminal (chosen on 2026-12-18; until then an orange-to-crimson x on peach, "3e" of the
2026-11-27 drafts in assets/icon-drafts/, which the website's install icon still uses).

Usage: python3 make-icons.py   (needs Playwright with Chromium, for the shadow and gradients)

Writes (all tracked in git; run it again after changing the design below):
  icon.svg                                  the whole icon, 512 x 512: the design's source,
                                            and the store icon (store-assets.py renders it)
  app/src/main/res/drawable/ic_launcher_background.xml   the peach gradient (a vector)
  app/src/main/res/mipmap-*/ic_launcher_foreground.png   the brackets and x with their glow, on nothing:
                                            Android 8+ puts it over the background and crops both
                                            to the launcher's shape (108 dp canvas, 72 dp shown)
  app/src/main/res/drawable/ic_launcher_monochrome.xml   the brackets and x alone, one color, for Android 13's
                                            themed icons
  app/src/main/res/mipmap-*/ic_launcher.png  the whole icon, square, for Android 7 and older
"""
import os

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "app", "src", "main", "res")

# The design, in a 512 x 512 square.
BACK = "#050805"                                  # near black
BRACKETS, BRACKETS_WIDTH = "#22c55e", 40          # the angle brackets: green
BRACKETS_PATH = "M150 150 L70 256 L150 362 M362 150 L442 256 L362 362"
X_COLOR, X_FROM, X_TO, X_WIDTH = "#4ade80", 200, 312, 48   # the x: lighter green, its ends, width
GLOW = 9                                          # the glow's blur

DEFS = (f'<filter id="s" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur '
        f'stdDeviation="{GLOW}" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/>'
        '<feMergeNode in="SourceGraphic"/></feMerge></filter>')
X_PATH = f"M{X_FROM} {X_FROM} L{X_TO} {X_TO} M{X_TO} {X_FROM} L{X_FROM} {X_TO}"
X = ('<g fill="none" stroke-linecap="round" stroke-linejoin="round" filter="url(#s)">'
     f'<path d="{BRACKETS_PATH}" stroke="{BRACKETS}" stroke-width="{BRACKETS_WIDTH}"/>'
     f'<path d="{X_PATH}" stroke="{X_COLOR}" stroke-width="{X_WIDTH}"/></g>')

ICON = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><defs>{DEFS}</defs>'
        f'<rect width="512" height="512" fill="{BACK}"/>{X}</svg>\n')
# The adaptive icon's foreground: a 108 dp canvas of which the launcher shows the middle 72 dp, so
# the 512 square is the middle two thirds of a 768 canvas (the design then fills the same share
# of the icon).
FOREGROUND = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-128 -128 768 768"><defs>{DEFS}</defs>'
              f'{X}</svg>')

DENSITIES = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}


def dp(u):
    """A point of the 512 square, in the adaptive icon's 108 dp canvas (72 dp shown, from 18)."""
    return round(18 + u * 72 / 512, 2)


BACKGROUND_XML = f"""<?xml version="1.0" encoding="utf-8"?>
<!-- Made by make-icons.py: the icon's black background. -->
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path
        android:pathData="M0,0h108v108h-108z"
        android:fillColor="#FF{BACK[1:].upper()}" />
</vector>
"""


def dp_path(path):
    """A path of the 512 square, in the 108 dp canvas: "M150 150 L70 256" -> "M39.09,39.09 L..."."""
    out = []
    for cmd in path.split(" M"):
        pts = cmd.lstrip("M").split(" L")
        out.append("M" + " L".join(",".join(str(dp(float(v))) for v in pt.split()) for pt in pts))
    return " ".join(out)


MONOCHROME_XML = f"""<?xml version="1.0" encoding="utf-8"?>
<!-- Made by make-icons.py: the brackets and x alone, for Android 13's themed icons (the launcher
     colors them). -->
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path
        android:pathData="{dp_path(BRACKETS_PATH)}"
        android:strokeColor="#FF000000"
        android:strokeWidth="{round(BRACKETS_WIDTH * 72 / 512, 2)}"
        android:strokeLineCap="round"
        android:strokeLineJoin="round" />
    <path
        android:pathData="{dp_path(X_PATH)}"
        android:strokeColor="#FF000000"
        android:strokeWidth="{round(X_WIDTH * 72 / 512, 2)}"
        android:strokeLineCap="round" />
</vector>
"""


def render(page, svg, size, path, transparent):
    page.set_viewport_size({"width": size, "height": size})
    page.set_content('<html><body style="margin:0;background:transparent">'
                     f'<div style="width:{size}px;height:{size}px">'
                     + svg.replace("<svg ", '<svg width="100%" height="100%" ', 1) + "</div></body></html>")
    page.screenshot(path=path, omit_background=transparent)
    print(os.path.relpath(path, HERE))


def main():
    os.makedirs(os.path.join(RES, "drawable"), exist_ok=True)
    with open(os.path.join(HERE, "icon.svg"), "w") as f:
        f.write(ICON)
    with open(os.path.join(RES, "drawable", "ic_launcher_background.xml"), "w") as f:
        f.write(BACKGROUND_XML)
    with open(os.path.join(RES, "drawable", "ic_launcher_monochrome.xml"), "w") as f:
        f.write(MONOCHROME_XML)
    with sync_playwright() as p:
        page = p.chromium.launch().new_page()
        for name, scale in DENSITIES.items():
            folder = os.path.join(RES, f"mipmap-{name}")
            os.makedirs(folder, exist_ok=True)
            render(page, FOREGROUND, round(108 * scale),
                   os.path.join(folder, "ic_launcher_foreground.png"), True)
            render(page, ICON, round(48 * scale), os.path.join(folder, "ic_launcher.png"), False)


if __name__ == "__main__":
    main()
