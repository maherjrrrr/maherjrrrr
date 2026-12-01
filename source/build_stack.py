"""Technology plate: stack.svg (nine tiles, 5 + 4). Run from this folder:  python3 build_stack.py
Highlight: one lime outline steps from tile to tile (opacity only), 18 s loop, 2 s per tile. Static state: first tile lit.
"""
import math
from brand import *

RM = "@media (prefers-reduced-motion: reduce){*{animation:none !important}}"

def f1(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")

def T(face, text, size, x, y, fill, tracking=0, anchor="start"):
    d, w = text_d(face, text, size, x, y, tracking, anchor)
    return f'<path d="{d}" fill="{fill}"/>'

CAP = {"bsd": 0.8, "mono": 0.73}

def wrap(face, text, size, maxw, tracking=0):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if measure(face, t, size, tracking) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines

TILES = [
    ("JAVA 21", ["JAVA 21"], "SECURE CONSOLE APPS"),
    ("JAVASCRIPT", ["JAVASCRIPT"], "WEB APPS"),
    ("HTML & CSS", ["HTML & CSS"], "INTERFACES"),
    ("CLOUDFLARE WORKERS", ["CLOUDFLARE", "WORKERS"], "BACK ENDS"),
    ("D1 / SQLITE", ["D1 / SQLITE"], "DATABASES"),
    ("NODE.JS", ["NODE.JS"], "TOOLING"),
    ("GIT & GITHUB", ["GIT & GITHUB"], "VERSION CONTROL"),
    ("CISCO PACKET TRACER", ["CISCO PACKET", "TRACER"], "NETWORK DESIGN"),
    ("LINUX & BASH", ["LINUX &", "BASH"], "COMMAND LINE"),
]

def build():
    W = 1200
    GAP = 12
    PAD = 12                             # plate padding around the tile grid
    TW = (W - 2 * PAD - 4 * GAP) / 5
    PX = 14                              # tile padding left/right
    NS, CS = 44, 26                      # name and caption sizes
    CTR = 0.8                            # caption tracking (about 0.03em): keeps "CONSOLE APPS" on one line
    inner = TW - 2 * PX
    TH = 226
    PT, PB = 22, 24
    H = 2 * TH + GAP + 2 * PAD
    cycle = 18
    css = (".hl{opacity:0}.hl0{opacity:1}"
           ".hl{animation:step 18s ease-in-out infinite}"
           "@keyframes step{0%,7%{opacity:1}12%,96%{opacity:0}100%{opacity:1}}" + RM)
    # the animation only applies when motion is allowed; the static rule above keeps tile 1 lit
    o = [svg_open(W, H, "Technology stack",
                  "Nine tools: Java 21, JavaScript, HTML and CSS, Cloudflare Workers, D1 and SQLite, Node.js, Git and GitHub, Cisco Packet Tracer, Linux and Bash.", css)]
    o.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="16" fill="{INK}" stroke="{INK2}"/>')
    name_base1 = PT + CAP["bsd"] * NS
    hl = []
    for i, (name, nlines, cap) in enumerate(TILES):
        col, row = i % 5, i // 5
        x0 = PAD + col * (TW + GAP)
        y0 = PAD + row * (TH + GAP)
        for ln in nlines:
            assert measure(BSD, ln, NS) <= inner, (ln, measure(BSD, ln, NS), inner)
        clines = wrap(MONO, cap, CS, inner, CTR)
        for ln in clines:
            assert measure(MONO, ln, CS, CTR) <= inner, (ln, measure(MONO, ln, CS, CTR), inner)
        o.append(f'<g transform="translate({f1(x0)} {f1(y0)})">')
        o.append(f'<rect x="0.5" y="0.5" width="{f1(TW-1)}" height="{TH-1}" rx="12" fill="{INK}" stroke="{INK2}" stroke-width="1"/>')
        for k, ln in enumerate(nlines):
            o.append(T(BSD, ln, NS, PX - 1, name_base1 + k * 46, PAPER))
        cb = TH - PB - (len(clines) - 1) * 32
        for k, ln in enumerate(clines):
            o.append(T(MONO, ln, CS, PX, cb + k * 32, LINE, CTR))
        o.append("</g>")
        delay = -(cycle - 2 * i)
        hl.append(f'<rect class="hl{" hl0" if i == 0 else ""}" style="animation-delay:{delay}s" x="{f1(x0+1)}" y="{f1(y0+1)}" '
                  f'width="{f1(TW-2)}" height="{TH-2}" rx="11.5" fill="none" stroke="{LIME}" stroke-width="2"/>')
    # quiet closing line in the fifth slot of the second row
    x0 = PAD + 4 * (TW + GAP); y0 = PAD + (TH + GAP)
    cb = TH - PB - 32
    o.append(f'<g transform="translate({f1(x0)} {f1(y0)})">')
    o.append(T(MONO, "AND ALWAYS", CS, PX, cb, LINE, CTR))
    o.append(T(MONO, "LEARNING", CS, PX, cb + 32, LINE, CTR))
    o.append("</g>")
    o.extend(hl)
    o.append("</svg>")
    print("stack: tile", round(TW, 1), "x", TH, "canvas", W, "x", H)
    return write("stack.svg", "".join(o))

if __name__ == "__main__":
    check(build())
