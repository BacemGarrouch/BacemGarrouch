"""Tiny SVG toolkit. Standard library only.

GitHub serves README images in a sandbox: no scripts, no external fonts, no external
requests. So text is drawn as outlines from glyphs.json and motion is plain CSS. The
un-animated state of every figure is its finished state, which is what readers with
reduced motion (or a renderer without CSS animation) see.
"""
import json
import math
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
GLYPHS = json.loads((HERE / "glyphs.json").read_text(encoding="utf-8"))

# One meaning per colour, in every figure.
INK = "#11161c"     # ground
BONE = "#e2dccf"    # what was observed
MUTED = "#98a1aa"   # labels
FAINT = "#2c353f"   # construction lines
HOLD = "#86b6dc"    # evidence held, not acted on
ACT = "#ff6b42"     # the system commits


def n(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def width(s, size, font="sans"):
    g, k = GLYPHS[font]["g"], GLYPHS[font]["k"]
    return (sum(g[c][0] for c in s) + sum(k.get(a + b, 0) for a, b in zip(s, s[1:]))) * size / 1000


def text(x, y, s, size=14, fill=MUTED, font="sans", anchor="start", cls="", style=""):
    g, k = GLYPHS[font]["g"], GLYPHS[font]["k"]
    x -= {"start": 0, "middle": .5, "end": 1}[anchor] * width(s, size, font)
    sc, pen, parts, prev = size / 1000, 0, [], ""
    for c in s:
        pen += k.get(prev + c, 0)
        if g[c][1]:
            parts.append(f'<path d="{g[c][1]}" transform="translate({pen})"/>' if pen else f'<path d="{g[c][1]}"/>')
        pen += g[c][0]
        prev = c
    extra = (f' class="{cls}"' if cls else "") + (f' style="{style}"' if style else "")
    # The animated group is outside the positioned one so CSS transforms never fight the layout.
    return f'<g fill="{fill}"{extra}><g transform="translate({n(x)} {n(y)}) scale({sc:.5g})">{"".join(parts)}</g></g>'


def tag(x, y, s, size=14, fill=MUTED, font="bold", anchor="start"):
    """Text on a small ground-coloured plate, for labels that sit on top of data."""
    w = width(s, size, font)
    x0 = x - {"start": 0, "middle": .5, "end": 1}[anchor] * w
    return rect(x0 - 4, y - size * .84, w + 8, size * 1.18, INK, 'rx="2"') + text(x, y, s, size, fill, font, anchor)


def line(x1, y1, x2, y2, stroke=FAINT, w=1, extra=""):
    return f'<path d="M{n(x1)} {n(y1)}L{n(x2)} {n(y2)}" stroke="{stroke}" stroke-width="{w}" {extra}/>'


def poly(pts, stroke=BONE, w=1.4, extra=""):
    d = "M" + "L".join(f"{n(x)} {n(y)}" for x, y in pts)
    return f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{fill}" {extra}/>'


def circle(x, y, r, fill="none", extra=""):
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{fill}" {extra}/>'


def hatch(ident, colour, gap=5, w=1, angle=45, opacity=1):
    """Engraver's shading: parallel lines, density carries the tone."""
    return (f'<pattern id="{ident}" width="{gap}" height="{gap}" patternUnits="userSpaceOnUse" '
            f'patternTransform="rotate({angle})"><path d="M0 0V{gap}" stroke="{colour}" stroke-width="{w}" '
            f'stroke-opacity="{opacity}"/></pattern>')


def svg(w, h, title, desc, body, css="", defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n(w)} {n(h)}" width="{n(w)}" height="{n(h)}" role="img" '
            f'aria-labelledby="t d"><title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>'
            f'<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'<defs>{defs}</defs><rect width="{n(w)}" height="{n(h)}" rx="6" fill="{INK}"/>{body}</svg>\n')


def seconds(t):
    return f"{int(t // 60)}:{int(t % 60):02d}"


__all__ = [k for k in dir() if not k.startswith("_")]
