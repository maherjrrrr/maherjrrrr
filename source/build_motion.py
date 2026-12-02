"""Motion assets: hero.svg (typed headline + network packet), section-01..05.svg (headers), footer.svg.
Run from this folder:  python3 build_motion.py
All text is outlined through brand.py. Motion is CSS @keyframes only (opacity / transform), looping, calm,
and every file has a complete static state when animation is frozen or reduced-motion is on.
"""
from brand import *
from fontTools.pens.boundsPen import BoundsPen

# ------------------------------------------------------------------ helpers
EASE = "cubic-bezier(.65,0,.35,1)"          # ease-in-out, a little more pronounced than the default
REDUCE = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
L, R = 60, 1140                              # left and right edges of every 1200 panel
CX = 600                                     # everything is centred on this line
RL, RR = 480, 720                            # the short centred rule under every title


def f1(v):
    """Compact number: one decimal at most, no trailing zeros."""
    return ("%.1f" % v).rstrip("0").rstrip(".")


def _bounds(face, ch):
    bp = BoundsPen(face.gs)
    face.gs[face._glyph(ch)].draw(bp)
    return bp.bounds


def lsb(face, ch, size):
    return _bounds(face, ch)[0] * size / face.upm


def rsb(face, ch, size):
    b = _bounds(face, ch)
    return (face.hmtx[face._glyph(ch)][0] - b[2]) * size / face.upm


def ink_x(face, text, size, x, tracking=0, anchor="start"):
    """Pen origin so that the VISIBLE ink of the line (not its side bearings) starts / ends / centres on x."""
    w = measure(face, text, size, tracking)
    l, r = lsb(face, text[0], size), rsb(face, text[-1], size)
    if anchor == "start":
        return x - l
    if anchor == "end":
        return x - (w - r)
    return x - (l + w - r) / 2


def mono(text, size, x, y, fill, anchor="start"):
    """Mono label, ALL CAPS, tracking 0.1em, optically aligned to x."""
    tr = size * 0.1
    d, _ = text_d(MONO, text, size, ink_x(MONO, text, size, x, tr, anchor), y, tr)
    return f'<path d="{d}" fill="{fill}"/>'


def bsd(text, size, x, y, fill, anchor="start"):
    d, _ = text_d(BSD, text, size, ink_x(BSD, text, size, x, 0, anchor), y)
    return f'<path d="{d}" fill="{fill}"/>'


def panel(w, h):
    return f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="{INK}" stroke="{INK2}"/>'


def hair(y, x1=RL, x2=RR):
    return f'<path d="M{x1} {f1(y)}H{x2}" stroke="{INK2}" stroke-width="1" fill="none"/>'


# ------------------------------------------------------------------ hero: a code window that types itself + glitch bursts
HS = 84
CAP = BSD.font["OS/2"].sCapHeight * HS / BSD.upm
CYCLE = 20.0
TOP_S, TOP_Y = 26, 66
B1 = round(TOP_Y + 46 + CAP)                 # baseline of the headline
CODE_S, PITCH = 28, 40                       # code font size and line pitch
ADV = MONO.advance("0", CODE_S)              # mono: every character has this width
WX, WW = 150, 900                            # window x and width (centred on 600)
WY = B1 + 40
TITLE_H = 48
GUT = 70                                     # gutter (line numbers) width
CODE_X = WX + GUT
FIRST = WY + TITLE_H + 20                    # top of the first code line
CPS = 0.05                                   # seconds per typed character
START, GAP = 0.8, 0.3
# (indent, [(text, colour, opacity)])  syntax colours come from the brand palette only
CODE = [
    (0, [("const ", SAND, 1), ("omar", PAPER, 1), (" = {", LINE, .6)]),
    (2, [("role", LINE, 1), (": ", LINE, .6), ('"Co-founder & CEO"', PAPER, 1), (",", LINE, .6)]),
    (2, [("company", LINE, 1), (": ", LINE, .6), ('"O2S Labs"', PAPER, 1), (",", LINE, .6)]),
    (2, [("studying", LINE, 1), (": ", LINE, .6), ('"Cybersecurity & Networks"', PAPER, 1), (",", LINE, .6)]),
    (2, [("university", LINE, 1), (": ", LINE, .6), ('"University of East London"', PAPER, 1), (",", LINE, .6)]),
    (2, [("based", LINE, 1), (": ", LINE, .6), ('["Cairo", "London"]', PAPER, 1), (",", LINE, .6)]),
    (0, [("};", LINE, .6)]),
]
WH = TITLE_H + 20 + len(CODE) * PITCH + 14
HERO_H = WY + WH + 34
BURSTS = [2.4, 9.3, 15.6]                    # when the headline glitches (seconds into the loop)
# glitch pose per burst step: (time offset, slice shift, lime shift, light shift); 0 shifts everywhere at the end
POSES = [(0, 0, -9, 8), (0.07, -6, 7, -10), (0.15, 7, -5, 6), (0.26, -3, 9, -7), (0.36, 4, -4, 3), (0.46, 0, 0, 0)]


def pc(t):
    return f"{t / CYCLE * 100:.3f}".rstrip("0").rstrip(".")


def hero():
    # ---- headline glitch layers (the same outlined text, drawn four times)
    head = "HI, I'M OMAR"
    d, _ = text_d(BSD, head, HS, ink_x(BSD, head, HS, CX, 0, "middle"), B1)
    top = B1 - CAP - 6
    mid = B1 - CAP * 0.45                    # the horizontal cut line of the slice effect
    bot = B1 + 10
    kf, css = [], []

    def burst_kf(name, idx, rest, on_opacity=None):
        """Keyframes holding `rest` all the time except during each burst, where the pose value for column idx plays."""
        out = [f"0%{{transform:translateX({rest}px)" + (";opacity:0" if on_opacity is not None else "") + "}"]
        for t0 in BURSTS:
            for k, p in enumerate(POSES):
                v = p[idx]
                op = (";opacity:%s" % (1 if k < len(POSES) - 1 else 0)) if on_opacity is not None else ""
                out.append(f"{pc(t0 + p[0])}%{{transform:translateX({v}px){op}}}")
        out.append(f"100%{{transform:translateX({rest}px)" + (";opacity:0" if on_opacity is not None else "") + "}")
        return f"@keyframes {name}{{" + "".join(out) + "}"

    kf += [burst_kf("gs", 1, 0), burst_kf("gl", 2, 0, True), burst_kf("gw", 3, 0, True)]
    css += [".gs{animation:gs %gs step-end infinite}" % CYCLE,
            ".gl{opacity:0;animation:gl %gs step-end infinite}" % CYCLE,
            ".gw{opacity:0;animation:gw %gs step-end infinite}" % CYCLE]
    defs = (f'<defs><clipPath id="wc"><rect x="{WX + 1}" y="{WY + 1}" width="{WW - 2}" height="{WH - 2}" rx="13"/></clipPath><clipPath id="up"><rect x="0" y="{f1(top)}" width="1200" height="{f1(mid - top)}"/></clipPath>'
            f'<clipPath id="lo"><rect x="0" y="{f1(mid)}" width="1200" height="{f1(bot - mid)}"/></clipPath>'
            f'<clipPath id="ba"><rect x="0" y="{f1(top)}" width="1200" height="{f1((bot - top) * 0.38)}"/></clipPath>'
            f'<clipPath id="bb"><rect x="0" y="{f1(top + (bot - top) * 0.55)}" width="1200" height="{f1((bot - top) * 0.45)}"/></clipPath></defs>')
    headline = (f'<g clip-path="url(#up)"><path d="{d}" fill="{PAPER}"/></g>'
                f'<g clip-path="url(#lo)"><g class="gs"><path d="{d}" fill="{PAPER}"/></g></g>'
                f'<g clip-path="url(#ba)"><g class="gl"><path d="{d}" fill="{LIME}"/></g></g>'
                f'<g clip-path="url(#bb)"><g class="gw"><path d="{d}" fill="{LINE}"/></g></g>')

    # ---- code window
    win = [f'<rect x="{WX + .5}" y="{WY + .5}" width="{WW - 1}" height="{WH - 1}" rx="14" fill="{INK}" stroke="{INK2}"/>',
           hair(WY + TITLE_H, WX + 1, WX + WW - 1).replace(INK2, INK2)]
    for k in range(3):
        win.append(f'<circle cx="{WX + 28 + k * 22}" cy="{WY + TITLE_H / 2}" r="6" fill="{INK2}"/>')
    win.append(mono("OMAR.JS", 22, CX, WY + TITLE_H / 2 + 8, LINE, "middle"))
    win.append(f'<path d="M{WX + GUT - 14} {WY + TITLE_H + 12}V{WY + WH - 12}" stroke="{INK2}" stroke-width="1.5"/>')
    code, covers, curs = [], [], []
    t = START
    last = len(CODE) - 1
    for k, (indent, parts) in enumerate(CODE):
        base = FIRST + k * PITCH + 26                      # baseline
        nchars = sum(len(p[0]) for p in parts)
        x = CODE_X + indent * ADV
        # line number
        win.append(mono(f"{k + 1}", 24, WX + GUT - 30, base, LINE, "end").replace('fill="%s"' % LINE, 'fill="%s" opacity=".5"' % LINE))
        px = x
        for text, col, op in parts:
            dd, _ = text_d(MONO, text, CODE_S, px, base)
            code.append(f'<path d="{dd}" fill="{col}"' + (f' opacity="{op}"' if op != 1 else "") + "/>")
            px += len(text) * ADV
        w = nchars * ADV
        t0, t1 = t, t + nchars * CPS
        t = t1 + GAP
        # cover (hides the line until typed), cursor, and their keyframes
        covers.append(f'<rect class="cv{k}" x="{f1(x)}" y="{FIRST + k * PITCH}" width="{f1(w + 6)}" height="{PITCH}" fill="{INK}"/>')
        curs.append(f'<g class="co{k}"><rect class="cu{k}" x="{f1(x)}" y="{FIRST + k * PITCH + 5}" width="{f1(ADV * .7)}" height="{CODE_S - 2}" fill="{LIME}"/></g>')
        kf.append(f"@keyframes cv{k}{{0%{{transform:translateX(0)}}{pc(t0)}%{{transform:translateX(0)}}{pc(t1)}%{{transform:translateX({f1(w)}px)}}100%{{transform:translateX({f1(w)}px)}}}}")
        kf.append(f"@keyframes cu{k}{{0%{{transform:translateX(0)}}{pc(t0)}%{{transform:translateX(0)}}{pc(t1)}%{{transform:translateX({f1(w)}px)}}100%{{transform:translateX({f1(w)}px)}}}}")
        if k < last:
            kf.append(f"@keyframes co{k}{{0%{{opacity:0}}{pc(t0)}%{{opacity:1}}{pc(t1 + GAP * .5)}%{{opacity:0}}100%{{opacity:0}}}}")
        else:                                              # last line keeps a blinking cursor until the window fades
            pts = [f"0%{{opacity:0}}{pc(t0)}%{{opacity:1}}{pc(t1)}%{{opacity:1}}"]
            tt, on = t1, 1
            while tt < CYCLE * .90:
                tt += .5; on = 1 - on
                pts.append(f"{pc(tt)}%{{opacity:{on}}}")
            pts.append("100%{opacity:0}")
            kf.append(f"@keyframes co{k}{{" + "".join(pts) + "}")
        css.append(f".cv{k}{{transform:translateX({f1(w)}px);animation:cv{k} {CYCLE:g}s steps({nchars},end) infinite}}"
                   f".cu{k}{{animation:cu{k} {CYCLE:g}s steps({nchars},end) infinite}}"
                   f".co{k}{{opacity:0;animation:co{k} {CYCLE:g}s step-end infinite}}")
    done = t
    kf.append("@keyframes fd{0%,90%{opacity:1}97%,100%{opacity:0}}")
    css.append(f".fd{{animation:fd {CYCLE:g}s ease-in-out infinite}}")
    assert done < CYCLE * .86, f"typing ends at {done:.1f}s, too late for a {CYCLE:g}s loop"
    css_all = "".join(css) + "".join(kf) + REDUCE
    topline = mono("OMAR AHMED MAHER", TOP_S, L, TOP_Y, SAND) + mono("CAI / LDN", TOP_S, R, TOP_Y, SAND, "end")
    title = "Omar Ahmed Maher. Co-founder and CEO of O2S Labs, a cybersecurity student, based in Cairo and London."
    desc = ("A code window types out facts about Omar: co-founder and CEO of O2S Labs, studying Cybersecurity and Networks "
            "at the University of East London, based in Cairo and London. The headline glitches briefly now and then.")
    svg = (svg_open(1200, HERO_H, title, desc, css_all) + defs + panel(1200, HERO_H) + topline + headline +
           '<g class="fd">' + "".join(win) + '<g clip-path="url(#wc)">' + "".join(code) + "".join(covers) + "".join(curs) + "</g></g></svg>")
    print(f"hero: H={HERO_H}, window {WW}x{WH}, typing ends at {done:.1f}s of {CYCLE:g}s")
    return write("hero.svg", svg)


# ------------------------------------------------------------------ section headers and footer
MARK_W, MARK_H = 48, 4
MARK_CYCLE = 9.0
MARK_CSS = (f".mk{{animation:glide {MARK_CYCLE:g}s {EASE} infinite}}"
            f"@keyframes glide{{0%,8%{{transform:translateX(0)}}46%,54%{{transform:translateX({RR - RL - MARK_W}px)}}92%,100%{{transform:translateX(0)}}}}")


def marker(y):
    """The one lime element: a short rounded bar that glides along the centred rule (static state: at its left end)."""
    return f'<rect class="mk" x="{RL}" y="{f1(y - MARK_H / 2)}" width="{MARK_W}" height="{MARK_H}" rx="{MARK_H / 2}" fill="{LIME}"/>'


SEC_H = 160
SEC_LABEL_Y, SEC_TITLE_Y, SEC_HAIR_Y = 50, 118, 138
SEC_TITLE_SIZE = 64
SEC_LABEL_SIZE = 26


def section(n, title):
    """Section header 1200x160, centred: number, title, short rule. ONE function for all so every title is identical."""
    num = f"{n:02d} —"
    svg = (svg_open(1200, SEC_H, f"{num} {title}", "", MARK_CSS + REDUCE) + panel(1200, SEC_H) +
           mono(num, SEC_LABEL_SIZE, CX, SEC_LABEL_Y, SAND, "middle") + bsd(title, SEC_TITLE_SIZE, CX, SEC_TITLE_Y, PAPER, "middle") +
           hair(SEC_HAIR_Y) + marker(SEC_HAIR_Y) + "</svg>")
    return write(f"section-{n:02d}.svg", svg)


def footer():
    y, ly = 26, 66
    svg = (svg_open(1200, 88, "CAI / LDN · OMAR AHMED MAHER", "", MARK_CSS + REDUCE) + panel(1200, 88) +
           hair(y) + marker(y) + mono("CAI / LDN  ·  OMAR AHMED MAHER", 26, CX, ly, LINE, "middle") + "</svg>")
    return write("footer.svg", svg)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    paths = [hero()]
    for n, t in enumerate(["ABOUT ME", "WHAT WE DO", "SELECTED WORK", "STACK", "ACTIVITY", "GET IN TOUCH"], 1):
        paths.append(section(n, t))
    paths.append(footer())
    ok = all([check(p) for p in paths])
    sys.exit(0 if ok else 1)
