#!/usr/bin/env python3
"""Render the Emberloop Studio logo lockups to transparent PNGs.

    A  "ember in the loop": Emberlo(ring)p over STUDIO  <- primary logo
    B  app icon + Emberloop / STUDIO
    C  app icon stacked over the A wordmark

Each comes in a light-background (dark ink) and dark-background (light ink)
version, as a transparent PNG and as an SVG with the letters outlined (no font
needed to view it). The type is Manrope (fonts/, SIL Open Font Licence):
ExtraBold for the wordmark, Bold for STUDIO. Needs Pillow, fontTools and Edge
or Chrome. The ember "o" is the Hot Lap mark from ../icon.svg drawn as a letter.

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
.st{font-family:Manrope,sans-serif;font-weight:700;font-size:41px;letter-spacing:.62em;margin-top:2px;padding-left:9px}
.lk{display:inline-flex;flex-direction:column;align-items:flex-start;padding:40px}
.lk.b{flex-direction:row;align-items:center;gap:56px}.lk.b .tile{width:244px;height:244px}
.lk.c{align-items:center}.lk.c .tile{width:262px;height:262px;margin-bottom:50px}.lk.c .st{padding-left:.62em}"""
FONT_FILE = HERE / "fonts" / "Manrope-wght.ttf"


def font_css(url: str) -> str:
    return ("<style>@font-face{font-family:Manrope;font-weight:200 800;"
            f"src:url('{url}') format('truetype')}}</style>")


def page(html: str, font_url: str, script: str = "") -> str:
    return (f'<!doctype html><meta charset="utf-8">{font_css(font_url)}'
            f'<style>{CSS}</style>{html}{script}')


CHROME = ["--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
          "--default-background-color=00000000", "--virtual-time-budget=8000",
          "--window-size=1500,1000"]


def render(html: str, out: pathlib.Path, tmp: pathlib.Path) -> Image.Image:
    src = tmp / (out.stem + ".html")
    src.write_text(page(html, FONT_FILE.as_uri()))
    shot = tmp / (out.stem + ".shot.png")
    subprocess.run([browser(), *CHROME, f"--screenshot={shot}", src.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    im = Image.open(shot).convert("RGBA")
    return im.crop(im.getbbox())


# Runs in the page: records where the browser put every letter (after kerning and
# letter-spacing) and every embedded SVG, so the outlined SVG matches the PNG exactly.
MEASURE_JS = """<script>(async () => {
  await document.fonts.ready;
  const lk = document.querySelector('.lk'), out = {glyphs: [], svgs: []};
  for (const el of lk.querySelectorAll('.wm, .st')) {
    const cs = getComputedStyle(el);
    const m = document.createElement('span');
    m.style.cssText = 'display:inline-block;width:0;height:0;vertical-align:baseline';
    el.appendChild(m);
    const base = m.getBoundingClientRect().bottom;
    m.remove();
    const walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    for (let n; (n = walk.nextNode());) {
      for (let i = 0; i < n.length; i++) {
        const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + 1);
        out.glyphs.push({ch: n.data[i], x: r.getBoundingClientRect().left, base,
                         size: parseFloat(cs.fontSize), weight: +cs.fontWeight, color: cs.color});
      }
    }
  }
  for (const s of lk.querySelectorAll('svg')) {
    const b = s.getBoundingClientRect();
    out.svgs.push({x: b.left, y: b.top, w: b.width, h: b.height, html: s.outerHTML});
  }
  document.body.innerHTML = '<pre id="out"></pre>';
  document.getElementById('out').textContent = JSON.stringify(out);
})();</script>"""


def _hex(css_rgb: str) -> str:
    r, g, b = (int(v) for v in css_rgb[css_rgb.index("(") + 1:css_rgb.index(")")].split(",")[:3])
    return f"#{r:02X}{g:02X}{b:02X}"


def outline_svg(html: str, tmp: pathlib.Path, name: str) -> str:
    """The lockup as a standalone SVG with every letter converted to a path."""
    import html as htmllib
    import json
    import re

    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer

    src = tmp / f"{name}.measure.html"
    src.write_text(page(html, FONT_FILE.as_uri(), MEASURE_JS))
    dom = subprocess.run([browser(), *CHROME, "--dump-dom", src.as_uri()], check=True,
                         capture_output=True, text=True).stdout
    data = json.loads(htmllib.unescape(re.search(r'<pre id="out">(.*?)</pre>', dom, re.S).group(1)))

    fonts: dict[int, TTFont] = {}
    parts, xs, ys = [], [], []
    for g in data["glyphs"]:
        if g["ch"].isspace():
            continue
        font = fonts.get(g["weight"])
        if font is None:
            font = fonts[g["weight"]] = instancer.instantiateVariableFont(
                TTFont(FONT_FILE), {"wght": g["weight"]})
        glyphs = font.getGlyphSet()
        gname = font.getBestCmap()[ord(g["ch"])]
        s = g["size"] / font["head"].unitsPerEm
        matrix = (s, 0, 0, -s, g["x"], g["base"])  # font units -> page pixels (y down)
        pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        glyphs[gname].draw(TransformPen(pen, matrix))
        bounds = BoundsPen(glyphs)
        glyphs[gname].draw(TransformPen(bounds, matrix))
        if bounds.bounds:
            x0, y0, x1, y1 = bounds.bounds
            xs += [x0, x1]
            ys += [y0, y1]
        parts.append(f'<path fill="{_hex(g["color"])}" d="{pen.getCommands()}"/>')
    for i, v in enumerate(data["svgs"]):
        inner = re.sub(r'\sclass="[^"]*"', "", v["html"], count=1)
        inner = inner.replace(' xmlns="http://www.w3.org/2000/svg"', "")
        inner = re.sub(r'id="([^"]+)"', lambda m: f'id="{m.group(1)}{i}"', inner)
        inner = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{m.group(1)}{i})', inner)
        inner = inner.replace(
            "<svg ", f'<svg x="{v["x"]:.2f}" y="{v["y"]:.2f}" width="{v["w"]:.2f}" '
            f'height="{v["h"]:.2f}" ', 1)
        parts.append(inner)
        xs += [v["x"], v["x"] + v["w"]]
        ys += [v["y"], v["y"] + v["h"]]
    x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
    pad = (y1 - y0) * 0.08
    vb = f"{x0 - pad:.2f} {y0 - pad:.2f} {x1 - x0 + 2 * pad:.2f} {y1 - y0 + 2 * pad:.2f}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" '
            f'width="{x1 - x0 + 2 * pad:.0f}" height="{y1 - y0 + 2 * pad:.0f}">'
            f'<title>Emberloop Studio</title>{"".join(parts)}</svg>\n')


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
                    page(html, "../fonts/Manrope-wght.ttf") + "\n")
                (HERE / f"{name}-on-{theme}.svg").write_text(
                    outline_svg(html, tmp, f"{name}-{theme}"))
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
