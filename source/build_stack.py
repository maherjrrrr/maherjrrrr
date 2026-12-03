"""Technology plate: stack.svg (nine tiles, 5 + 4). Run from this folder:  python3 build_stack.py
Highlight: one lime outline steps from tile to tile (opacity only), 18 s loop, 2 s per tile. Static state: first tile lit.
"""
import json, math
from brand import *

ICONS = json.load(open(os.path.join(HERE, 'icons.json')))['icons']
TILE_ICONS = {
    'JAVA 21': ['openjdk'], 'JS & TYPESCRIPT': ['javascript', 'typescript'], 'HTML & CSS': ['html5', 'css'],
    'ASTRO': ['astro'], 'PYTHON': ['python'], 'NODE.JS & PNPM': ['nodedotjs', 'pnpm'], 'FASTIFY & ZOD': ['fastify', 'zod'], 'ESLINT & PRETTIER': ['eslint', 'prettier'], 'GITHUB ACTIONS': ['githubactions'],
    'WORKERS': ['cloudflareworkers'], 'D1 / SQLITE': ['sqlite'], 'POSTGRES & DOCKER': ['postgresql', 'docker'],
    'SUPABASE & NEON': ['supabase', 'neon'], 'REACT & NEXT.JS': ['react', 'nextdotjs'], 'TAILWIND CSS': ['tailwindcss'], 'VITE & VITEST': ['vite', 'vitest'], 'RESEND': ['resend'], 'PLAYWRIGHT': ['playwright'],
    'GIT & GITHUB': ['git', 'github'], 'PACKET TRACER': ['cisco'], 'LINUX & BASH': ['linux', 'gnubash'],
}

RM = "@media (prefers-reduced-motion: reduce){*{animation:none !important}}"

def trim(d, places):
    """Shorten the numbers in the TEXT outlines only (they are plain absolute M/L/Q/C commands). Never use on icon paths: compact arc flags like 011.5 would be corrupted."""
    import re
    return re.sub(r'-?\d+\.\d+', lambda m: (f"{float(m.group()):.{places}f}".rstrip("0").rstrip(".") if places else str(round(float(m.group())))), d)

def f1(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")

def T(face, text, size, x, y, fill, tracking=0, anchor="start", opacity=None):
    d, w = text_d(face, text, size, x, y, tracking, anchor)
    op = f' fill-opacity="{opacity}"' if opacity else ""
    return f'<path d="{trim(d, 0)}" fill="{fill}"{op}/>'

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
    ("JAVA 21", "CONSOLE APPS"),
    ("JS & TYPESCRIPT", "WEB APPS"),
    ("HTML & CSS", "INTERFACES"),
    ("REACT & NEXT.JS", "FRAMEWORKS"),
    ("TAILWIND CSS", "STYLING"),
    ("VITE & VITEST", "BUILD, TESTS"),
    ("ASTRO", "WEBSITES"),
    ("PYTHON", "SCRIPTING"),
    ("NODE.JS & PNPM", "TOOLING"),
    ("FASTIFY & ZOD", "API, VALIDATION"),
    ("WORKERS", "ON CLOUDFLARE"),
    ("D1 / SQLITE", "DATABASES"),
    ("POSTGRES & DOCKER", "CONTAINERS"),
    ("SUPABASE & NEON", "BACK ENDS"),
    ("RESEND", "EMAIL"),
    ("PLAYWRIGHT", "BROWSER TESTS"),
    ("ESLINT & PRETTIER", "CODE QUALITY"),
    ("GITHUB ACTIONS", "AUTOMATION"),
    ("GIT & GITHUB", "VERSION CONTROL"),
    ("PACKET TRACER", "NETWORK DESIGN"),
    ("LINUX & BASH", "COMMAND LINE"),
]

def badge(x, y, size, slugs):
    """Identical rounded-square badge for every tool, holding its real-brand-colour logo (two small logos when a tile has two)."""
    out = [f'<rect x="{f1(x)}" y="{f1(y)}" width="{size}" height="{size}" rx="{size*0.24:.1f}" fill="{INK2}"/>']
    n = len(slugs)
    ls = size * (0.56 if n == 1 else 0.37)
    gap = size * 0.08
    tot = n * ls + (n - 1) * gap
    ix = x + (size - tot) / 2
    iy = y + (size - ls) / 2
    for slug in slugs:
        ic = ICONS[slug]
        if "paths" in ic:                      # multi-colour mark: fit its bounding box into the same square
            bx, by, bw, bh = ic["box"]
            sc = ls / max(bw, bh)
            ox, oy = ix + (ls - bw * sc) / 2 - bx * sc, iy + (ls - bh * sc) / 2 - by * sc
            out.append(f'<g transform="translate({f1(ox)} {f1(oy)}) scale({sc:.4f})">' + "".join(f'<path d="{d}" fill="{col}"/>' for d, col in ic["paths"]) + "</g>")
        else:
            out.append(f'<path transform="translate({f1(ix)} {f1(iy)}) scale({ls/24:.4f})" d="{ic["d"]}" fill="{ic["color"]}"/>')
        ix += ls + gap
    return "".join(out)

def build():
    W = 1200
    GAP, PAD = 12, 12
    COLS = 3
    TW = (W - 2 * PAD - (COLS - 1) * GAP) / COLS
    TH = 116
    BS = 72                              # badge size, the same for every tile
    BX = 20
    TX = BX + BS + 18
    NS, CS = 38, 24
    CTR = 2.4
    inner = TW - TX - 12
    rows = math.ceil(len(TILES) / COLS)
    H = rows * TH + (rows - 1) * GAP + 2 * PAD
    cycle = 2 * len(TILES)
    slot = 100 / len(TILES)
    css = (".hl{opacity:0}.hl0{opacity:1}"
           f".hl{{animation:step {cycle}s ease-in-out infinite}}"
           f"@keyframes step{{0%,{slot*.63:.1f}%{{opacity:1}}{slot*1.08:.1f}%,{100-slot*.36:.1f}%{{opacity:0}}100%{{opacity:1}}}}" + RM)
    o = [svg_open(W, H, "Technology stack",
                  "Twenty-one tool tiles: Java 21, JavaScript and TypeScript, HTML and CSS, React and Next.js, Tailwind CSS, Vite and Vitest, Astro, Python, Node.js and pnpm, Fastify and Zod, Cloudflare Workers, D1 and SQLite, PostgreSQL and Docker, Supabase and Neon, Resend, Playwright, ESLint and Prettier, GitHub Actions, Git and GitHub, Cisco Packet Tracer, Linux and Bash.", css)]
    o.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="16" fill="{INK}" stroke="{INK2}"/>')
    block = CAP["bsd"] * NS + 14 + CAP["mono"] * CS
    ntop = (TH - block) / 2
    nbase = ntop + CAP["bsd"] * NS
    cbase = nbase + 14 + CAP["mono"] * CS
    hl = []
    for i, (name, cap_) in enumerate(TILES):
        col, row = i % COLS, i // COLS
        x0 = PAD + col * (TW + GAP)
        y0 = PAD + row * (TH + GAP)
        assert measure(BSD, name, NS) <= inner, (name, measure(BSD, name, NS), inner)
        assert measure(MONO, cap_, CS, CTR) <= inner, (cap_, measure(MONO, cap_, CS, CTR), inner)
        o.append(f'<g transform="translate({f1(x0)} {f1(y0)})">')
        o.append(f'<rect x="0.5" y="0.5" width="{f1(TW-1)}" height="{TH-1}" rx="14" fill="{INK}" stroke="{INK2}" stroke-width="1"/>')
        o.append(badge(BX, (TH - BS) / 2, BS, TILE_ICONS[name]))
        o.append(T(BSD, name, NS, TX - 1, nbase, PAPER))
        o.append(T(MONO, cap_, CS, TX, cbase, LINE, CTR))
        o.append("</g>")
        delay = -(cycle - 2 * i)
        hl.append(f'<rect class="hl{" hl0" if i == 0 else ""}" style="animation-delay:{delay}s" x="{f1(x0+1)}" y="{f1(y0+1)}" '
                  f'width="{f1(TW-2)}" height="{TH-2}" rx="13.5" fill="none" stroke="{LIME}" stroke-width="2"/>')
    o.extend(hl)
    o.append("</svg>")
    print("stack: tile", round(TW, 1), "x", TH, "canvas", W, "x", H)
    return write("stack.svg", "".join(o))

if __name__ == "__main__":
    check(build())
