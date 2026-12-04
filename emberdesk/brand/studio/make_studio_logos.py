#!/usr/bin/env python3
"""Render the Emberloop Studio logo lockups to transparent PNGs.

    A  "ember in the loop": Emberlo(ring)p over STUDIO  <- primary logo
    B  app icon + Emberloop / STUDIO
    C  app icon stacked over the A wordmark

Each comes in a light-background (dark ink) and dark-background (light ink)
version. The type is Manrope ExtraBold (SIL Open Font Licence), loaded from
Google Fonts while rendering, so this needs a network connection, Pillow and
Edge or Chrome. The ember "o" is the Hot Lap mark from ../icon.svg redrawn as
a letter.

Usage:  python3 emberdesk/brand/studio/make_studio_logos.py
"""

from __future__ import annotations

import math
import pathlib
import subprocess
import sys
import tempfile

from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from make_icons import browser  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ICON = (HERE.parent / "icon.svg").read_text()
EMBER, AMBER = "#F0562A", "#F6A23A"
INK = {"light": ("#211C18", "#6F6358"), "dark": ("#F3ECE4", "#B5A99C")}


def _p(cx: float, cy: float, r: float, deg: float) -> str:
    a = math.radians(deg)
    return f"{cx + r * math.cos(a):.2f} {cy + r * math.sin(a):.2f}"


def ember_o(track: str, uid: str, r: float = 37.5, w: float = 22) -> str:
    """The Hot Lap mark drawn as a letter o: track in the ink colour."""
    c = 50
    dx, dy = (float(v) for v in _p(c, c, r, -45).split())
    return (f'<svg viewBox="0 0 100 100" class="o"><defs><mask id="{uid}" maskUnits="userSpaceOnUse" x="0" y="0" width="100" height="100">'
            f'<rect width="100" height="100" fill="#fff"/>'
            f'<circle cx="{dx:.2f}" cy="{dy:.2f}" r="24.5" fill="#000"/></mask></defs>'
            f'<g mask="url(#{uid})"><path d="M{_p(c, c, r, -10)} A{r} {r} 0 1 1 {_p(c, c, r, 222)}" '
            f'fill="none" stroke="{track}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{_p(c, c, r, 222)} A{r} {r} 0 0 1 {_p(c, c, r, -75)}" fill="none" '
            f'stroke="{EMBER}" stroke-width="{w}"/></g>'
            f'<circle cx="{dx:.2f}" cy="{dy:.2f}" r="16" fill="{AMBER}"/></svg>')


def tile(theme: str) -> str:
    svg = ICON.replace("<svg ", '<svg class="tile" ', 1)
    if theme == "dark":  # a faint edge so the coal tile doesn't vanish on dark backgrounds
        svg = svg.replace('fill="#1D1915"/>', 'fill="#1D1915" stroke="#3A322C" stroke-width="2"/>', 1)
    return svg


def lockup(variant: str, theme: str) -> str:
    ink, sub = INK[theme]
    word = f'<div class="wm" style="color:{ink}">Emberlo{ember_o(ink, variant + theme)}p</div>'
    studio = f'<div class="st" style="color:{sub}">STUDIO</div>'
    if variant == "a":
        return f'<div class="lk a">{word}{studio}</div>'
    if variant == "b":
        plain = f'<div class="wm" style="color:{ink}">Emberloop</div>'
        return f'<div class="lk b">{tile(theme)}<div>{plain}{studio}</div></div>'
    return f'<div class="lk c">{tile(theme)}{word}{studio}</div>'


CSS = """body{margin:0;background:transparent}
.wm{font-family:Manrope,sans-serif;font-weight:800;font-size:200px;letter-spacing:-0.035em;line-height:1;white-space:nowrap}
.wm .o{display:inline-block;width:.64em;height:.64em;margin:0 .004em 0 .006em;vertical-align:-.03em}
.st{font-family:Manrope,sans-serif;font-weight:700;font-size:41px;letter-spacing:.62em;margin-top:38px;padding-left:9px}
.lk{display:inline-flex;flex-direction:column;align-items:flex-start;padding:40px}
.lk.b{flex-direction:row;align-items:center;gap:56px}.lk.b .tile{width:244px;height:244px}
.lk.c{align-items:center}.lk.c .tile{width:262px;height:262px;margin-bottom:50px}.lk.c .st{padding-left:.62em}"""
FONT = ('<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@700;800'
        '&display=block" rel="stylesheet">')


def render(html: str, out: pathlib.Path, tmp: pathlib.Path) -> Image.Image:
    page = tmp / (out.stem + ".html")
    page.write_text(f'<!doctype html><meta charset="utf-8">{FONT}<style>{CSS}</style>{html}')
    shot = tmp / (out.stem + ".shot.png")
    subprocess.run([browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--default-background-color=00000000", "--virtual-time-budget=8000",
                    "--window-size=1500,1000", f"--screenshot={shot}", page.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    im = Image.open(shot).convert("RGBA")
    return im.crop(im.getbbox())


def main() -> None:
    names = {"a": "emberloop-studio", "b": "emberloop-studio-icon-wordmark",
             "c": "emberloop-studio-stacked"}
    with tempfile.TemporaryDirectory() as t:
        tmp = pathlib.Path(t)
        for variant, name in names.items():
            for theme in ("light", "dark"):
                html = lockup(variant, theme)
                (HERE / "src").mkdir(exist_ok=True)
                (HERE / "src" / f"{name}-{theme}.html").write_text(
                    f'<!doctype html><meta charset="utf-8">{FONT}<style>{CSS}</style>{html}\n')
                im = render(html, HERE / f"{name}-on-{theme}.png", tmp)
                pad = round(im.height * 0.08)  # breathing room around the artwork
                canvas = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad))
                canvas.alpha_composite(im, (pad, pad))
                canvas.save(HERE / f"{name}-on-{theme}.png", optimize=True)
                small = canvas.resize((600, round(canvas.height * 600 / canvas.width)), Image.LANCZOS)
                small.save(HERE / f"{name}-on-{theme}-600w.png", optimize=True)
                print(f"  {name}-on-{theme}.png {canvas.size} + 600w")
    # Icon-only marks for favicons and profile pictures
    from make_icons import render as render_svg  # noqa: E402
    with tempfile.TemporaryDirectory() as t:
        icon = render_svg("icon.svg", pathlib.Path(t))
        small = render_svg("icon-small.svg", pathlib.Path(t))
    for size in (512, 180):
        icon.resize((size, size), Image.LANCZOS).save(HERE / f"emberloop-icon-{size}.png", optimize=True)
    small.resize((32, 32), Image.LANCZOS).save(HERE / "emberloop-icon-32.png", optimize=True)
    frames = [(small if s <= 32 else icon).resize((s, s), Image.LANCZOS) for s in (16, 32, 48)]
    frames[-1].save(HERE / "favicon.ico", format="ICO", sizes=[(s, s) for s in (16, 32, 48)],
                    append_images=frames[:-1])
    print("  emberloop-icon-512/180/32.png, favicon.ico")


if __name__ == "__main__":
    main()
