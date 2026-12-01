"""Technology plate: stack.svg (nine tiles, 5 + 4). Run from this folder:  python3 build_stack.py
Highlight: one lime outline steps from tile to tile (opacity only), 18 s loop, 2 s per tile. Static state: first tile lit.
"""
import json, math
from brand import *

ICONS = json.load(open(os.path.join(HERE, 'icons.json')))['icons']
TILE_ICONS = {
    'JAVA 21': ['openjdk'], 'JAVASCRIPT': ['javascript'], 'HTML & CSS': ['html5', 'css'],
    'CLOUDFLARE WORKERS': ['cloudflareworkers'], 'D1 / SQLITE': ['sqlite'], 'NODE.JS': ['nodedotjs'],
    'GIT & GITHUB': ['git', 'github'], 'CISCO PACKET TRACER': ['cisco'], 'LINUX & BASH': ['linux', 'gnubash'],
}
ICON, ICON_Y = 50, 20

RM = "@media (prefers-reduced-motion: reduce){*{animation:none !important}}"

def f1(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")

def T(face, text, size, x, y, fill, tracking=0, anchor="start", opacity=None):
    d, w = text_d(face, text, size, x, y, tracking, anchor)
    op = f' fill-opacity="{opacity}"' if opacity else ""
    return f'<path d="{d}" fill="{fill}"{op}/>'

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
    ("LINUX & BASH", ["LINUX & BASH"], "COMMAND LINE"),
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
    TH = 274
    PT, PB = ICON_Y + ICON + 16, 24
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
        ix = PX
        for slug in TILE_ICONS[name]:
            o.append(f'<path transform="translate({f1(ix)} {ICON_Y}) scale({ICON/24:.4f})" d="{ICONS[slug]["d"]}" fill="{PAPER}"/>')
            ix += ICON + 16
        for k, ln in enumerate(nlines):
            o.append(T(BSD, ln, NS, PX - 1, name_base1 + k * 46, PAPER))
        cb = TH - PB - (len(clines) - 1) * 32
        for k, ln in enumerate(clines):
            o.append(T(MONO, ln, CS, PX, cb + k * 32, LINE, CTR))
        o.append("</g>")
        delay = -(cycle - 2 * i)
        hl.append(f'<rect class="hl{" hl0" if i == 0 else ""}" style="animation-delay:{delay}s" x="{f1(x0+1)}" y="{f1(y0+1)}" '
                  f'width="{f1(TW-2)}" height="{TH-2}" rx="11.5" fill="none" stroke="{LIME}" stroke-width="2"/>')
    o.extend(hl)
    o.append("</svg>")
    print("stack: tile", round(TW, 1), "x", TH, "canvas", W, "x", H)
    return write("stack.svg", "".join(o))

if __name__ == "__main__":
    check(build())
