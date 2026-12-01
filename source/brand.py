"""Shared toolkit for every asset of this profile: brand colours, text-to-outline, and SVG checks.

Why outlines: GitHub shows SVG files as images, and an image cannot load fonts. So every letter is drawn as a path.
Usage:  from brand import *   (run scripts from the source/ folder)
"""
import os, re, sys, xml.etree.ElementTree as ET
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "assets")

# ---- brand palette (from the brand sheet only) ----
PAPER, SAND, INK, LIME = "#F6F3EC", "#ECE7DB", "#131310", "#D3F23A"
INK2, MUTED, LINE, LIME_DEEP = "#2B2A25", "#5A564D", "#CDC7B7", "#B9D81F"
# Rules: ground is INK. Text on ink = PAPER (primary), SAND or LINE (secondary). LIME is the single highlight per screen
# (text or fill on ink only). INK2 = raised surfaces and hairlines. MUTED is for light grounds only; do not use it on ink.

class Face:
    """One font file. Draws characters as SVG path data."""
    def __init__(self, filename):
        self.font = TTFont(os.path.join(HERE, "fonts", filename))
        self.upm = self.font["head"].unitsPerEm
        self.cmap = self.font.getBestCmap()
        self.gs = self.font.getGlyphSet()
        self.hmtx = self.font["hmtx"]
    def _glyph(self, ch):
        return self.cmap.get(ord(ch)) or self.cmap.get(ord("?"))
    def advance(self, ch, size):
        return self.hmtx[self._glyph(ch)][0] * size / self.upm
    def d(self, ch, size, x, y):
        """Path data of one character with its baseline origin at (x, y)."""
        s = size / self.upm
        pen = SVGPathPen(self.gs, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))
        self.gs[self._glyph(ch)].draw(TransformPen(pen, (s, 0, 0, -s, x, y)))
        return pen.getCommands()

BSD = Face("bsd700.woff")      # Big Shoulders Display Bold: headlines, ALWAYS CAPITALS
BSD_X = Face("bsd800.woff")    # ExtraBold
GEIST = Face("geist400.woff")  # Geist Regular: body text, sentence case
GEIST_M = Face("geist500.woff")
MONO = Face("jbm400.woff")     # JetBrains Mono: small labels, numbers "01 —", ALL CAPS with tracking

def measure(face, text, size, tracking=0):
    return sum(face.advance(c, size) + tracking for c in text) - (tracking if text else 0)

def glyphs(face, text, size, x, y, tracking=0, anchor="start"):
    """Per-character list [(char, d, x_left, advance)] for effects that animate letters one by one."""
    w = measure(face, text, size, tracking)
    cx = x - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
    out = []
    for ch in text:
        a = face.advance(ch, size)
        if ch != " ":
            out.append((ch, face.d(ch, size, cx, y), cx, a))
        cx += a + tracking
    return out

def text_d(face, text, size, x, y, tracking=0, anchor="start"):
    """Whole line of text as ONE path d. Returns (d, width)."""
    return " ".join(g[1] for g in glyphs(face, text, size, x, y, tracking, anchor)), measure(face, text, size, tracking)

def text_path(face, text, size, x, y, fill, tracking=0, anchor="start", extra=""):
    d, w = text_d(face, text, size, x, y, tracking, anchor)
    return f'<path d="{d}" fill="{fill}" {extra}/>', w

def svg_open(w, h, title, desc="", css=""):
    """Opening of an SVG: viewBox only (it scales), a title for screen readers, and an optional <style> block."""
    style = f"<style>{css}</style>" if css else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t">'
            f'<title id="t">{title}</title>' + (f"<desc>{desc}</desc>" if desc else "") + style)

def write(name, svg):
    path = os.path.join(OUT, name)
    open(path, "w", encoding="utf-8").write(svg)
    return path

def check(path):
    """Fails loudly if the SVG could break on GitHub: scripts, external files, bad XML, too heavy."""
    s = open(path, encoding="utf-8").read()
    root = ET.fromstring(s)  # raises on bad XML
    bad = [t for t in ("<script", "<foreignObject", "<image", "@import", "javascript:") if t in s]
    ext = re.findall(r'(?:href|src)="(https?:[^"]+)"', s)
    kb = len(s.encode()) / 1024
    anims = len(re.findall(r"<animate|@keyframes", s))
    problems = [f"forbidden: {bad}"] * bool(bad) + [f"external reference: {ext}"] * bool(ext) + [f"{kb:.0f} KB is over the 150 KB budget"] * (kb > 150)
    print(f"{'OK  ' if not problems else 'FAIL'} {os.path.basename(path)}  {kb:.0f} KB  animations={anims}  {' ; '.join(problems)}")
    return not problems
