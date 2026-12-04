#!/usr/bin/env python3
"""Regenerate every EmberDesk icon from the SVGs in this folder.

    icon.svg        app icon (coal tile + mark), used from 48 px up
    icon-small.svg  same with heavier strokes, used at 32 px and below
    mark.svg        the mark without its tile (Android adaptive foreground)
    glyph.svg       one-colour mark (tray, menu bar, Android notifications)

Rendering needs a Chromium browser (Edge or Chrome) for its headless
screenshot, plus Pillow, and `iconutil` (macOS) for the .icns. Run it locally
and commit the results; CI only uses the committed files.

Usage:  python3 emberdesk/brand/make_icons.py
"""

from __future__ import annotations

import pathlib
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
COAL = "#1D1915"
BROWSERS = [
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]
BIG = 1024


def browser() -> str:
    for b in BROWSERS:
        if pathlib.Path(b).exists():
            return b
    for name in ("google-chrome", "chromium", "microsoft-edge"):
        if shutil.which(name):
            return shutil.which(name)
    sys.exit("error: needs Edge, Chrome or Chromium for rendering")


def render(svg: str, tmp: pathlib.Path, scale: float = 1.0, offset_y: float = 0.0) -> Image.Image:
    """Render an SVG onto a transparent BIG x BIG canvas, scaled about the centre."""
    size = BIG * scale
    pos = (BIG - size) / 2
    page = tmp / f"{svg}-{scale}.html"
    page.write_text(
        '<!doctype html><html><body style="margin:0;background:transparent">'
        f'<img src="{(HERE / svg).as_uri()}" style="position:absolute;left:{pos}px;'
        f'top:{pos + offset_y}px;width:{size}px;height:{size}px"></body></html>')
    out = tmp / f"{svg}-{scale}.png"
    subprocess.run([browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--default-background-color=00000000", f"--window-size={BIG},{BIG}",
                    f"--screenshot={out}", page.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return Image.open(out).convert("RGBA")


def render_label(tmp: pathlib.Path, w: int, h: int, scale: int = 4) -> Image.Image:
    """Render the white "EmberDesk" text label for the Windows portable launcher."""
    page = tmp / "label.html"
    page.write_text(
        '<!doctype html><html><body style="margin:0;background:transparent">'
        f'<div style="width:{w * scale}px;height:{h * scale}px;display:flex;align-items:center;'
        f'justify-content:center;color:#fff;font:600 {15 * scale}px Segoe UI,-apple-system,'
        'Helvetica Neue,Arial,sans-serif;letter-spacing:-0.01em">EmberDesk</div></body></html>')
    out = tmp / "label.png"
    subprocess.run([browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--default-background-color=00000000", f"--window-size={w * scale},{h * scale}",
                    f"--screenshot={out}", page.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return Image.open(out).convert("RGBA").resize((w, h), Image.LANCZOS)


def render_wordmark(tmp: pathlib.Path, text_color: str, name: str) -> Image.Image:
    """Icon + "EmberDesk", for the top of the home screen (shown at most 300x60)."""
    page = tmp / f"{name}.html"
    page.write_text(
        '<!doctype html><html><body style="margin:0;background:transparent">'
        '<div style="display:inline-flex;align-items:center;gap:36px;padding:10px">'
        f'<img src="{(HERE / "icon.svg").as_uri()}" style="width:150px;height:150px">'
        f'<span style="color:{text_color};font:650 112px -apple-system,Segoe UI,'
        'Helvetica Neue,Arial,sans-serif;letter-spacing:-0.025em">EmberDesk</span>'
        '</div></body></html>')
    out = tmp / f"{name}.png"
    subprocess.run([browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--default-background-color=00000000", "--window-size=1100,190",
                    f"--screenshot={out}", page.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    im = Image.open(out).convert("RGBA")
    return im.crop(im.getbbox())


def tint(im: Image.Image, rgb: tuple[int, int, int]) -> Image.Image:
    solid = Image.new("RGBA", im.size, rgb + (255,))
    solid.putalpha(im.getchannel("A"))
    return solid


def save(im: Image.Image, rel: str, size: int) -> None:
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    im.resize((size, size), Image.LANCZOS).save(path, optimize=True)
    print(f"  {rel} ({size})")


def save_ico(rel: str, small: Image.Image, big: Image.Image, sizes: list[int]) -> None:
    frames = [(small if s <= 32 else big).resize((s, s), Image.LANCZOS) for s in sizes]
    frames[-1].save(ROOT / rel, format="ICO", sizes=[(s, s) for s in sizes],
                    append_images=frames[:-1])
    print(f"  {rel} ({', '.join(map(str, sizes))})")


def circle(im: Image.Image) -> Image.Image:
    """Crop a tile icon to a circle (Android's legacy round launcher icon)."""
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0) + im.size, fill=255)
    out = im.copy()
    out.putalpha(mask)
    return out


def main() -> None:
    with tempfile.TemporaryDirectory() as t:
        tmp = pathlib.Path(t)
        icon, small = render("icon.svg", tmp), render("icon-small.svg", tmp)
        # macOS draws icons on Apple's grid: an 824 px tile centred on a 1024 px canvas.
        mac, mac_small = render("icon.svg", tmp, 824 / 1024), render("icon-small.svg", tmp, 824 / 1024)
        # Android adaptive icons show the middle 72 of 108 dp; keep the mark well inside it.
        foreground = render("mark.svg", tmp, 80 / 108)
        glyph = render("glyph.svg", tmp)
        # The round icon is the full-bleed coal disc, so draw the mark on it, not the tile.
        disc = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
        ImageDraw.Draw(disc).ellipse((0, 0, BIG, BIG), fill=COAL)
        round_icon = Image.alpha_composite(disc, render("mark.svg", tmp, 1.0))
        label = render_label(tmp, 96, 32)
        wordmarks = {"logo_light": render_wordmark(tmp, "#2A2420", "logo_light"),
                     "logo_dark": render_wordmark(tmp, "#F3ECE4", "logo_dark")}

    print("Desktop:")
    save(icon, "res/icon.png", 1024)
    save(mac, "res/mac-icon.png", 1024)
    save(small, "res/32x32.png", 32)
    save(icon, "res/64x64.png", 64)
    save(icon, "res/128x128.png", 128)
    save(icon, "res/128x128@2x.png", 256)
    save_ico("res/icon.ico", small, icon, [16, 24, 32, 48, 64, 128, 256])
    save_ico("flutter/windows/runner/resources/app_icon.ico", small, icon, [16, 24, 32, 48, 64, 128, 256])
    save_ico("res/tray-icon.ico", small, icon, [16, 24, 32])
    # The macOS tray icon is used as a template image: only its alpha counts.
    save(tint(glyph, (26, 26, 26)), "res/mac-tray-dark-x2.png", 60)
    save(tint(glyph, (255, 255, 255)), "res/mac-tray-light-x2.png", 48)
    for name, im in wordmarks.items():
        # 2x the 30 px display height, so it stays sharp on high-DPI screens.
        h = 60
        im.resize((round(im.width * h / im.height), h), Image.LANCZOS).save(
            ROOT / f"flutter/assets/{name}.png", optimize=True)
        print(f"  flutter/assets/{name}.png")
    label.save(ROOT / "libs/portable/src/res/label.png", optimize=True)
    print("  libs/portable/src/res/label.png (96x32 text)")
    for svg in ("res/logo.svg", "res/scalable.svg", "res/design.svg", "flutter/assets/icon.svg"):
        shutil.copyfile(HERE / "icon.svg", ROOT / svg)
        print(f"  {svg} (copy of icon.svg)")

    print("macOS .icns:")
    with tempfile.TemporaryDirectory() as t:
        iconset = pathlib.Path(t) / "AppIcon.iconset"
        iconset.mkdir()
        for pt in (16, 32, 128, 256, 512):
            for mult, suffix in ((1, ""), (2, "@2x")):
                px = pt * mult
                (mac_small if px <= 32 else mac).resize((px, px), Image.LANCZOS).save(
                    iconset / f"icon_{pt}x{pt}{suffix}.png")
        subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o",
                        str(ROOT / "flutter/macos/Runner/AppIcon.icns")], check=True)
        print("  flutter/macos/Runner/AppIcon.icns")

    print("Android:")
    densities = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}
    for name, d in densities.items():
        base = f"flutter/android/app/src/main/res/mipmap-{name}"
        save(icon, f"{base}/ic_launcher.png", int(48 * d))
        save(circle(round_icon), f"{base}/ic_launcher_round.png", int(48 * d))
        save(foreground, f"{base}/ic_launcher_foreground.png", int(108 * d))
        save(tint(glyph, (255, 255, 255)), f"{base}/ic_stat_logo.png", int(24 * d))
    save(icon, "fastlane/metadata/android/en-US/images/icon.png", 256)


if __name__ == "__main__":
    main()
