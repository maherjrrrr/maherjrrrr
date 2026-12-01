"""Project cards and services plate: work-featured.svg, work-private.svg, what-we-do.svg.
Run from this folder:  python3 build_cards.py
Everything is outlined text + rects/paths. One lime element group per panel, calm looping motion, complete static state.
"""
import math
from brand import *

# ------------------------------------------------------------------ helpers
RM = "@media (prefers-reduced-motion: reduce){*{animation:none !important}}"
def f1(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")

def T(face, text, size, x, y, fill, tracking=0, anchor="start", opacity=None):
    """Outlined text line as one <path>."""
    d, w = text_d(face, text, size, x, y, tracking, anchor)
    op = f' fill-opacity="{opacity}"' if opacity else ""
    return f'<path d="{d}" fill="{fill}"{op}/>'

def cap(face, size):
    return {id(BSD): 0.8, id(GEIST): 0.71, id(GEIST_M): 0.71, id(MONO): 0.73}[id(face)] * size

def rect(x, y, w, h, rx=0, fill="none", stroke=None, sw=1, extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(w)}" height="{f1(h)}" rx="{f1(rx)}" fill="{fill}"{s} {extra}/>'

def chip(x, y, label, size, filled=False, padx=16, h=None, rx=9, sw=1.5):
    """Mono-caps chip (outlined, or lime-filled). Returns (svg, width). y is the chip top."""
    tr = size * 0.1
    w = measure(MONO, label, size, tr) + 2 * padx
    h = h or round(size * 1.62)
    base = y + h / 2 + cap(MONO, size) / 2
    if filled:
        box = rect(x, y, w, h, rx, fill=LIME)
        txt = T(MONO, label, size, x + padx, base, INK, tr)
    else:
        box = rect(x + sw / 2, y + sw / 2, w - sw, h - sw, rx, stroke=INK2, sw=sw)
        txt = T(MONO, label, size, x + padx, base, PAPER, tr)
    return box + txt, w

def arrow(x_right, y_base, size, color, sw=2.4):
    """Right-pointing arrow drawn from lines (the mono font has no arrow). x_right = tip."""
    L = size * 1.0
    cy = y_base - cap(MONO, size) / 2
    h = size * 0.27
    d = f"M{f1(x_right-L)} {f1(cy)}H{f1(x_right)}M{f1(x_right-h*1.15)} {f1(cy-h)}L{f1(x_right)} {f1(cy)}L{f1(x_right-h*1.15)} {f1(cy+h)}"
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>', L

def wrap(face, text, size, maxw, tracking=0):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if measure(face, t, size, tracking) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines

def sweep_defs(H):
    """Soft light sweep: one narrow translucent PAPER band, clipped to the card."""
    return (f'<defs><clipPath id="clip"><rect width="1200" height="{H}" rx="16"/></clipPath>'
            f'<linearGradient id="sg" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="{PAPER}" stop-opacity="0"/>'
            f'<stop offset="0.5" stop-color="{PAPER}" stop-opacity="0.075"/><stop offset="1" stop-color="{PAPER}" stop-opacity="0"/></linearGradient></defs>')

# =================================================================== 1. FEATURED
def featured():
    W = 1200
    LY, TS, DS = 74, 144, 36
    ty = LY + 36 + cap(BSD, TS)
    dy = ty + 34 + cap(GEIST, DS)
    cy = dy + 48 + 30
    H = math.ceil(cy + 48 + 44)
    css = ("@keyframes sw{0%{transform:translateX(0)}58%,100%{transform:translateX(1620px)}}"
           ".sw{animation:sw 8s ease-in-out infinite}" + RM)
    o = [svg_open(W, H, "Trivnix ERP in Java, public project",
                  "Featured public project: a console ERP for a travel agency. 158 tests pass, 9 roles, 17 permissions, Java 21.", css)]
    o.append(sweep_defs(H))
    o.append(rect(0.5, 0.5, W - 1, H - 1, 16, fill=INK, stroke=INK2))
    # header row: label left, affordance right
    o.append(T(MONO, "01 \u2014", 28, 60, LY, PAPER, 2.8))
    off = measure(MONO, "01 \u2014 ", 28, 2.8) + 2.8
    o.append(T(MONO, "SECURE SOFTWARE \u00b7 PUBLIC", 28, 60 + off, LY, LINE, 2.8))
    ar, L = arrow(1140, LY, 26, LINE)
    o.append(T(MONO, "VIEW ON GITHUB", 26, 1140 - L - 16, LY, LINE, 2.6, anchor="end") + ar)
    # title
    o.append(T(BSD, "TRIVNIX ERP IN JAVA", TS, 58, ty, PAPER))
    # description
    d1 = "A console ERP for a travel agency: vouchers,"
    d2 = "suppliers, agents and double-entry accounting."
    o.append(T(GEIST, d1, DS, 60, dy, SAND))
    o.append(T(GEIST, d2, DS, 60, dy + 48, SAND))
    # chips
    x = 60
    for label, filled in (("158 TESTS PASS", True), ("9 ROLES", False), ("17 PERMISSIONS", False), ("JAVA 21", False)):
        s, w = chip(x, cy, label, 28, filled, padx=20, h=48, sw=2)
        o.append(s); x += w + 14
    # sweep
    o.append(f'<g clip-path="url(#clip)"><g class="sw"><path d="M-240 0H-90L-150 {H}H-300Z" fill="url(#sg)"/></g></g>')
    o.append("</svg>")
    print("featured: H", H, "chips right edge", x - 14)
    return write("work-featured.svg", "".join(o))

# =================================================================== 2. PRIVATE
PRIVATE = [
    ("TRIVNIX ERP (WEB)", ["A web ERP for a travel agency,", "in Arabic and English."], ["CLOUDFLARE WORKERS", "D1", "JAVASCRIPT"]),
    ("O2S LABS WEBSITE", ["The company website."], ["ASTRO", "CLOUDFLARE WORKERS"]),
    ("TRIVNIX HOTELS", None, ["WEBSITE", "API"]),
    ("HYDROCARCARE", None, ["CLOUDFLARE WORKERS"]),
    ("CRM SYSTEM", None, ["CLOUDFLARE WORKERS"]),
    ("STRPD FINANCE", None, ["CLOUDFLARE WORKERS"]),
]

def lock(x, y):
    """Tiny padlock: filled rounded body plus an arc shackle. x = left, y = baseline of the label."""
    bw, bh = 15, 11
    body = f'<rect x="{f1(x)}" y="{f1(y-bh)}" width="{bw}" height="{bh}" rx="2.4" fill="{LINE}"/>'
    sh = f'<path d="M{f1(x+3.6)} {f1(y-bh)}V{f1(y-bh-3.2)}a3.9 3.9 0 0 1 7.8 0V{f1(y-bh)}" fill="none" stroke="{LINE}" stroke-width="2.2" stroke-linecap="round"/>'
    return sh + body

def private():
    W = 1200
    GAP = 18
    CW = (W - 2 - GAP) / 2          # card width, 1px margin each side for the stroke
    PX, PT, PB = 40, 36, 32         # padding
    inner = CW - 2 * PX
    TS, DS, CS = 78, 30, 28         # title, description, chip text sizes
    CH, CG, CP = 44, 8, 14          # chip height, chip gap, chip padx
    lab_base = PT + cap(MONO, 26)
    title_base = lab_base + 28 + cap(BSD, TS)
    cards, row_need = [], [0, 0, 0]
    for i, (title, desc, chips) in enumerate(PRIVATE):
        assert measure(BSD, title, TS) <= inner, (title, measure(BSD, title, TS), inner)
        y, dlines, dpos = title_base, [], []
        if desc:
            dlines = desc
            assert all(measure(GEIST, l, DS) <= inner for l in dlines)
            dpos = [title_base + 24 + cap(GEIST, DS) + k * 38 for k in range(len(dlines))]
            y = dpos[-1] + 8
        rows, cur, cw = [], [], 0
        for c in chips:
            w = measure(MONO, c, CS, CS * 0.1) + 2 * CP
            if cur and cw + CG + w > inner:
                rows.append(cur); cur, cw = [], 0
            cw += (CG if cur else 0) + w; cur.append((c, w))
        rows.append(cur)
        chips_h = len(rows) * CH + (len(rows) - 1) * CG
        gap = 24 if desc else 30
        row_need[i // 2] = max(row_need[i // 2], y + gap + chips_h + PB)
        cards.append((title, dlines, dpos, rows, chips_h))
    RH = [math.ceil(v) for v in row_need]          # one height per row: every card in a row is the same size
    R = 16
    css, dash_cls = "", []
    for r, H in enumerate(RH):                       # dash period divides the perimeter exactly (seamless march)
        r_, w_, h_ = R - 1.5, CW - 3, H - 3
        P = 2 * (w_ - 2 * r_) + 2 * (h_ - 2 * r_) + 2 * math.pi * r_
        n = round(P / 28); per = P / n; dash = per * 0.6
        css += (f".pc{r}{{stroke-dasharray:{dash:.3f} {per-dash:.3f};animation:march{r} 12s linear infinite}}"
                f"@keyframes march{r}{{to{{stroke-dashoffset:-{per*6:.3f}}}}}")
    css += RM
    ys = [1, 1 + RH[0] + GAP, 1 + RH[0] + RH[1] + 2 * GAP]
    total_h = sum(RH) + 2 * GAP + 2
    o = [svg_open(W, total_h, "Six private projects",
                  "Six private project cards: Trivnix ERP (web), O2S Labs website, Trivnix Hotels, HydroCarCare, CRM system, Strpd Finance.", css)]
    for i, (title, dlines, dpos, rows, chips_h) in enumerate(cards):
        col, row = i % 2, i // 2
        H = RH[row]
        x0 = 1 + col * (CW + GAP)
        o.append(f'<g transform="translate({f1(x0)} {f1(ys[row])})">')
        o.append(rect(0, 0, CW, H, R, fill=INK))
        o.append(rect(1.5, 1.5, CW - 3, H - 3, R - 1.5, stroke=INK2, sw=3, extra=f'class="pc{row}"'))
        o.append(lock(PX, lab_base))
        o.append(T(MONO, "PRIVATE PROJECT", 26, PX + 15 + 14, lab_base, LINE, 2.6))
        o.append(T(BSD, title, TS, PX - 2, title_base, PAPER))
        for ln, yy in zip(dlines, dpos):
            o.append(T(GEIST, ln, DS, PX, yy, SAND))
        yy = H - PB - chips_h                         # chips anchored to the bottom of the card
        for r_ in rows:
            xx = PX
            for label, w in r_:
                s_, _ = chip(xx, yy, label, CS, False, padx=CP, h=CH, rx=8, sw=1.5)
                o.append(s_); xx += w + CG
            yy += CH + CG
        o.append("</g>")
    o.append("</svg>")
    print("private: card", CW, "x", RH, "total", total_h)
    return write("work-private.svg", "".join(o))

# =================================================================== 3. WHAT WE DO
def what_we_do():
    W = 1200
    LEFT, RIGHT = 60, 1140
    GAP = 20
    FOCUS = [
        ("01", "WEBSITES", ["WEBSITES"], "Designed and built around how your business works"),
        ("02", "CUSTOM BUSINESS SYSTEMS", ["CUSTOM BUSINESS", "SYSTEMS"], "Systems made for the way your business runs"),
    ]
    ALSO = [
        (["CUSTOM SOFTWARE"], "Software made for your business"),
        (["NETWORK SECURITY"], "Networks built and checked to protect your people and your data"),
        (["IT CONSULTING"], "Practical IT advice for your business"),
    ]
    FW = (RIGHT - LEFT - GAP) / 2
    FP = 32                       # focus padding
    FTS, FDS = 72, 36
    SW_ = (RIGHT - LEFT - 2 * GAP) / 3
    SP = 26
    STS, SDS = 46, 32
    # --- vertical rhythm ---
    y = 60
    IS = 38
    intro = ["O2S Labs is a tech solutions company based in Egypt.", "We work with businesses in Egypt, the UK and worldwide."]
    i1 = y + cap(GEIST, IS); i2 = i1 + 52
    lab1 = i2 + 70                      # baseline of OUR FOCUS
    fy = lab1 + 22                      # focus panels top
    # focus panel inner layout (relative)
    num_base = FP + cap(MONO, 26)
    t1 = num_base + 28 + cap(BSD, FTS)
    t2 = t1 + FTS
    FLH, SLH = 46, 41
    d_first = t2 + 28 + cap(GEIST, FDS)
    flines = [wrap(GEIST, f[3], FDS, FW - 2 * FP) for f in FOCUS]
    fh = d_first + FLH * (max(len(l) for l in flines) - 1) + 12 + FP
    fh = math.ceil(fh)
    lab2 = fy + fh + 34 + cap(MONO, 26)
    sy = lab2 + 22
    slines = [wrap(GEIST, s[1], SDS, SW_ - 2 * SP) for s in ALSO]
    s_t = SP + cap(BSD, STS)
    s_d = s_t + 26 + cap(GEIST, SDS)
    sh = math.ceil(s_d + SLH * (max(len(l) for l in slines) - 1) + 12 + SP)
    H = math.ceil(sy + sh + 40)
    css = (".bar{animation:bar 10s ease-in-out infinite}"
           "@keyframes bar{0%,10%{transform:scaleX(1)}48%,60%{transform:scaleX(.36)}100%{transform:scaleX(1)}}"
           + RM)
    o = [svg_open(W, H, "What we do at O2S Labs",
                  "O2S Labs is a tech solutions company based in Egypt. Our focus: websites and custom business systems. We also offer custom software, network security and IT consulting.", css)]
    o.append(rect(0.5, 0.5, W - 1, H - 1, 16, fill=INK, stroke=INK2))
    o.append(T(GEIST, intro[0], IS, LEFT, i1, PAPER))
    o.append(T(GEIST, intro[1], IS, LEFT, i2, PAPER))

    def label(text, base):
        tr = 2.6
        w = measure(MONO, text, 26, tr)
        out = T(MONO, text, 26, LEFT, base, LINE, tr)
        out += f'<path d="M{f1(LEFT+w+24)} {f1(base-cap(MONO,26)/2)}H{RIGHT}" stroke="{INK2}" stroke-width="1.5" fill="none"/>'
        return out
    o.append(label("OUR FOCUS", lab1))
    o.append(label("WE ALSO OFFER", lab2))
    for i, (num, name, tl, desc) in enumerate(FOCUS):
        x0 = LEFT + i * (FW + GAP)
        o.append(f'<g transform="translate({f1(x0)} {f1(fy)})">')
        o.append(rect(0.5, 0.5, FW - 1, fh - 1, 14, fill=INK2, stroke=INK2, extra='fill-opacity="0.38"'))
        o.append(T(MONO, num, 26, FP, num_base, PAPER, 2.6))
        nw = measure(MONO, num, 26, 2.6)
        bx = FP + nw + 18
        by = num_base - cap(MONO, 26) / 2
        bw = 120
        o.append(f'<rect class="bar" style="transform-origin:{f1(bx)}px {f1(by)}px;animation-delay:{i*1.6}s" x="{f1(bx)}" y="{f1(by-2.5)}" width="{bw}" height="5" rx="2.5" fill="{LIME}"/>')
        for k, ln in enumerate(tl):
            o.append(T(BSD, ln, FTS, FP - 2, t1 + k * FTS, PAPER))
        for k, ln in enumerate(flines[i]):
            o.append(T(GEIST, ln, FDS, FP, d_first + k * FLH, SAND))
        o.append("</g>")
    for i, (tl, desc) in enumerate(ALSO):
        x0 = LEFT + i * (SW_ + GAP)
        o.append(f'<g transform="translate({f1(x0)} {f1(sy)})">')
        o.append(rect(0.5, 0.5, SW_ - 1, sh - 1, 14, stroke=INK2))
        for k, ln in enumerate(tl):
            o.append(T(BSD, ln, STS, SP - 1, s_t + k * STS, PAPER))
        for k, ln in enumerate(slines[i]):
            o.append(T(GEIST, ln, SDS, SP, s_d + k * SLH, LINE))
        o.append("</g>")
    o.append("</svg>")
    print("what-we-do: H", H, "focus", fh, "small", sh)
    return write("what-we-do.svg", "".join(o))

if __name__ == "__main__":
    paths = [featured(), private(), what_we_do()]
    for p in paths:
        check(p)
