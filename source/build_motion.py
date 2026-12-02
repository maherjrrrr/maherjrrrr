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


# ------------------------------------------------------------------ hero
PHRASES = ["CO-FOUNDER & CEO", "A CYBERSECURITY STUDENT", "BASED IN CAIRO & LONDON"]
CYCLE, SLOT = 15.0, 5.0          # whole loop, and the share of it each phrase owns
LEAD, STEP = 0.55, 0.16          # seconds before the first letter, seconds per typed character
FADE_IN, HOLD_END, FADE_OUT = 0.25, 4.6, 0.3
HS = 84                          # headline size (a third smaller than v1)
CAP = BSD.font["OS/2"].sCapHeight * HS / BSD.upm
CUR_W, CUR_GAP = 22, 6

# vertical rhythm, top to bottom, all centred on x=600
TOP_S, TAG_S, LBL_S = 26, 28, 24
TOP_Y = 66
B1 = round(TOP_Y + 46 + CAP)     # baseline of "I BUILD"
B2 = round(B1 + 26 + CAP)        # baseline of the rotating phrase
TAG1 = B2 + 62
TAG2 = TAG1 + 44
LBL_Y = TAG2 + 84
NODE_R, DOT_R = 11, 7
TRACE_Y = LBL_Y + NODE_R + 20
HERO_H = TRACE_Y + 52
NODE_X = [130 + k * (1070 - 130) / 4 for k in range(5)]     # symmetric about x=600
NODE_NAMES = ["USER", "VLAN", "ROUTER", "ACL", "SERVER"]
TRACE_W = 2
PK_CYCLE = 10.0
# (time in seconds, node index the packet sits at, opacity)
PK_PTS = [(0, 0, 0), (0.5, 0, 1), (1.2, 0, 1), (2.6, 1, 1), (3.1, 1, 1), (4.5, 2, 1), (5.0, 2, 1),
          (6.4, 3, 1), (6.9, 3, 1), (8.3, 4, 1), (9.3, 4, 1), (9.7, 4, 0), (10.0, 0, 0)]
GHOSTS = [(0.09, 6, .5), (0.18, 4.6, .3), (0.28, 3.4, .16)]   # (delay s, radius, opacity): the short fading trail


def typed_line(p, phrase):
    """Letters of one phrase (each its own path with a per-letter delay), its cursor keyframes, and its right edge."""
    x = ink_x(BSD, phrase, HS, CX, 0, "middle")      # centred by its FINAL width, so letters never shift while typing
    xs = x + lsb(BSD, phrase[0], HS)         # cursor start = where the first letter's ink will begin
    paths, steps = [], []
    for i, ch in enumerate(phrase):
        if ch != " ":
            delay = p * SLOT + LEAD + i * STEP
            paths.append(f'<path class="l" style="animation-delay:{delay:.2f}s" d="{BSD.d(ch, HS, x, B2)}" fill="{LIME}"/>')
        x += BSD.advance(ch, HS)
        steps.append((p * SLOT + LEAD + i * STEP, x + CUR_GAP))
    x_end = steps[-1][1]
    return paths, steps, xs, x_end


def hero():
    base = [f".ph{{opacity:0}}.ph0{{opacity:1}}"]
    anim = []
    kf = []
    pct = lambda t, c=CYCLE: f"{t / c * 100:.3f}".rstrip("0").rstrip(".")

    body, widest = [], 0
    for p, phrase in enumerate(PHRASES):
        paths, steps, xs, x_end = typed_line(p, phrase)
        widest = max(widest, x_end + CUR_W)
        # phrase group fade: in, hold, out (opacity only)
        t0 = p * SLOT
        pts = [(0, 0)] + ([(t0, 0)] if t0 else []) + [(t0 + FADE_IN, 1), (t0 + HOLD_END, 1), (t0 + HOLD_END + FADE_OUT, 0), (CYCLE, 0)]
        kf.append(f"@keyframes ph{p}{{" + "".join(f"{pct(t)}%{{opacity:{o}}}" for t, o in pts) + "}")
        # block cursor: steps from letter to letter (step-end = it jumps when the letter appears)
        cur = [f"{pct(0)}%{{transform:translateX({f1(xs - x_end)}px)}}"]
        cur += [f"{pct(t)}%{{transform:translateX({f1(cx - x_end)}px)}}" for t, cx in steps]
        kf.append(f"@keyframes cu{p}{{" + "".join(cur) + "}")
        anim.append(f".ph{p}{{animation:ph{p} {CYCLE:g}s linear infinite}}.cu{p}{{animation:cu{p} {CYCLE:g}s step-end infinite}}")
        body.append(f'<g class="ph ph{p}">' + "".join(paths) +
                    f'<rect class="cu{p}" x="{f1(x_end)}" y="{f1(B2 - CAP)}" width="{CUR_W}" height="{f1(CAP)}" fill="{LIME}"/></g>')
    assert widest <= R, f"widest phrase + cursor reaches x={widest:.1f}, over the right edge"

    # letter appear (one shared keyframe set, per-letter delay); it stays on until after its phrase has faded out
    kf.append("@keyframes ty{0%{opacity:0}1%{opacity:1}36.6%{opacity:1}36.7%{opacity:0}100%{opacity:0}}")
    anim.append(f".l{{animation:ty {CYCLE:g}s linear infinite backwards}}")

    # network packet: one keyframe set, the trail is the same motion started a few tenths of a second later
    segs = []
    for t, k, o in PK_PTS:
        dx = NODE_X[k] - NODE_X[0]
        segs.append(f"{pct(t, PK_CYCLE)}%{{transform:translateX({f1(dx)}px);opacity:{o}}}")
    kf.append("@keyframes pk{" + "".join(segs) + "}")
    anim.append(f".pk{{animation:pk {PK_CYCLE:g}s {EASE} infinite backwards}}")

    css = "".join(base) + "".join(anim) + "".join(kf) + REDUCE

    top = mono("OMAR AHMED MAHER", TOP_S, L, TOP_Y, SAND) + mono("CAI / LDN", TOP_S, R, TOP_Y, SAND, "end")
    line1 = bsd("HI, I'M OMAR", HS, CX, B1, PAPER, "middle")
    tag = (mono("O2S LABS · A TECH SOLUTIONS COMPANY", TAG_S, CX, TAG1, LINE, "middle") +
           mono("CYBERSECURITY & NETWORKS · UNIVERSITY OF EAST LONDON", TAG_S, CX, TAG2, LINE, "middle"))

    trace = [f'<path d="M{L} {TRACE_Y}H{R}" stroke="{INK2}" stroke-width="{TRACE_W}" fill="none"/>']
    for x, name in zip(NODE_X, NODE_NAMES):
        trace.append(f'<circle cx="{f1(x)}" cy="{TRACE_Y}" r="{NODE_R}" fill="{INK}" stroke="{LINE}" stroke-width="2"/>')
        trace.append(mono(name, LBL_S, x, LBL_Y, LINE, "middle"))
    pk = []
    for delay, r, o in GHOSTS[::-1]:
        pk.append(f'<g class="pk" style="animation-delay:{delay}s"><circle cx="{f1(NODE_X[0])}" cy="{TRACE_Y}" r="{r}" fill="{LIME}" opacity="{o}"/></g>')
    pk.append(f'<g class="pk"><circle cx="{f1(NODE_X[0])}" cy="{TRACE_Y}" r="{DOT_R}" fill="{LIME}"/></g>')

    title = "Omar Ahmed Maher. Co-founder and CEO of O2S Labs, a cybersecurity student, based in Cairo and London."
    desc = ("O2S Labs is a tech solutions company. Cybersecurity and Networks, University of East London. "
            "Animated: the last words of the headline rotate, and a packet travels from user to server across a network trace.")
    svg = (svg_open(1200, HERO_H, title, desc, css) + panel(1200, HERO_H) + top + line1 + "".join(body) + tag +
           "".join(trace) + "".join(pk) + "</svg>")
    print(f"hero: widest phrase + cursor reaches x={widest:.1f} (limit {R}); cap={CAP:.1f}; B1={B1} B2={B2:.1f} TAG1={TAG1:.1f} TAG2={TAG2:.1f}")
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
