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

# =================================================================== 1. FEATURED  (centred)
CX = 600

def featured():
    W = 1200
    LY, TS, DS = 62, 84, 32
    ty = LY + 30 + cap(BSD, TS)
    dy = ty + 26 + cap(GEIST, DS)
    cy = dy + 44 + 26
    ay = cy + 48 + 38                          # baseline of "VIEW ON GITHUB"
    H = math.ceil(ay + 32)
    css = ("@keyframes sw{0%{transform:translateX(0)}58%,100%{transform:translateX(1620px)}}"
           ".sw{animation:sw 8s ease-in-out infinite}" + RM)
    o = [svg_open(W, H, "Trivnix ERP in Java, public project",
                  "Featured public project: a console ERP for a travel agency. 158 tests pass, 9 roles, 17 permissions, Java 21.", css)]
    o.append(sweep_defs(H))
    o.append(rect(0.5, 0.5, W - 1, H - 1, 16, fill=INK, stroke=INK2))
    o.append(T(MONO, "01 \u2014 SECURE SOFTWARE \u00b7 PUBLIC", 24, CX, LY, LINE, 2.4, anchor="middle"))
    o.append(T(BSD, "TRIVNIX ERP IN JAVA", TS, CX, ty, PAPER, anchor="middle"))
    o.append(T(GEIST, "A console ERP for a travel agency: vouchers,", DS, CX, dy, SAND, anchor="middle"))
    o.append(T(GEIST, "suppliers, agents and double-entry accounting.", DS, CX, dy + 44, SAND, anchor="middle"))
    items = (("158 TESTS PASS", True), ("9 ROLES", False), ("17 PERMISSIONS", False), ("JAVA 21", False))
    CS, GAPC = 24, 12
    sizes = [measure(MONO, l, CS, CS * 0.1) + 40 for l, _ in items]
    x = CX - (sum(sizes) + GAPC * (len(items) - 1)) / 2
    for (label, filled), w in zip(items, sizes):
        s_, _ = chip(x, cy, label, CS, filled, padx=20, h=48, sw=2)
        o.append(s_); x += w + GAPC
    ar, L = arrow(0, 0, 24, LINE)               # measure only
    tw = measure(MONO, "VIEW ON GITHUB", 24, 2.4)
    tot = tw + 16 + 24
    ax = CX - tot / 2
    o.append(T(MONO, "VIEW ON GITHUB", 24, ax, ay, LINE, 2.4))
    ar, _ = arrow(ax + tot, ay, 24, LINE)
    o.append(ar)
    o.append(f'<g clip-path="url(#clip)"><g class="sw"><path d="M-240 0H-90L-150 {H}H-300Z" fill="url(#sg)"/></g></g>')
    o.append("</svg>")
    print("featured: H", H)
    return write("work-featured.svg", "".join(o))

# =================================================================== 2. PRIVATE  (3 x 2 equal cards, centred)
PRIVATE = [
    ("TRIVNIX ERP (WEB)", ["A web ERP for a travel agency,", "in Arabic and English."], ["WORKERS", "D1", "JS"]),
    ("O2S LABS WEBSITE", ["The company website."], ["ASTRO", "WORKERS"]),
    ("TRIVNIX HOTELS", None, ["WEBSITE", "API"]),
    ("HYDROCARCARE", None, ["WORKERS"]),
    ("CRM SYSTEM", None, ["WORKERS"]),
    ("STRPD FINANCE", None, ["WORKERS"]),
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
    CW = (W - 2 - 2 * GAP) / 3        # card width
    PX, PT = 16, 30
    inner = CW - 2 * PX
    TS, DS, CS = 46, 26, 22            # title, description, chip text sizes
    CH, CG, CP = 40, 8, 14
    tr = CS * 0.1
    lab_base = PT + cap(MONO, 22)
    title_base = lab_base + 26 + cap(BSD, TS)
    desc_top = title_base + 20
    DLH = 34
    PRIVATE[:] = [(t, wrap(GEIST, " ".join(d), DS, inner) if d else None, c) for t, d, c in PRIVATE]
    n_desc = max(len(d) for _, d, _ in PRIVATE if d)
    desc_block = n_desc * DLH + 8
    chips_top = desc_top + desc_block + 14
    cards, max_rows = [], 1
    for title, desc, chips in PRIVATE:
        assert measure(BSD, title, TS) <= inner, (title, measure(BSD, title, TS), inner)
        if desc:
            assert all(measure(GEIST, l, DS) <= inner for l in desc), desc
        rows, cur, cw = [], [], 0
        for c in chips:
            w = measure(MONO, c, CS, tr) + 2 * CP
            if cur and cw + CG + w > inner:
                rows.append(cur); cur, cw = [], 0
            cw += (CG if cur else 0) + w; cur.append((c, w, cw))
        rows.append(cur)
        max_rows = max(max_rows, len(rows))
        cards.append((title, desc, rows))
    H = math.ceil(chips_top + max_rows * CH + (max_rows - 1) * CG + 28)   # ONE height for every card
    R = 16
    r_, w_, h_ = R - 1.5, CW - 3, H - 3
    P = 2 * (w_ - 2 * r_) + 2 * (h_ - 2 * r_) + 2 * math.pi * r_
    n = round(P / 28); per = P / n; dash = per * 0.6
    css = (f".pc{{stroke-dasharray:{dash:.3f} {per-dash:.3f};animation:march 12s linear infinite}}"
           f"@keyframes march{{to{{stroke-dashoffset:-{per*6:.3f}}}}}" + RM)
    total_h = 2 * H + GAP + 2
    o = [svg_open(W, total_h, "Six private projects",
                  "Six private project cards: Trivnix ERP (web), O2S Labs website, Trivnix Hotels, HydroCarCare, CRM system, Strpd Finance.", css)]
    for i, (title, desc, rows) in enumerate(cards):
        col, row = i % 3, i // 3
        x0 = 1 + col * (CW + GAP); y0 = 1 + row * (H + GAP)
        o.append(f'<g transform="translate({f1(x0)} {f1(y0)})">')
        o.append(rect(0, 0, CW, H, R, fill=INK))
        o.append(rect(1.5, 1.5, CW - 3, H - 3, R - 1.5, stroke=INK2, sw=3, extra='class="pc"'))
        lw = 15 + 12 + measure(MONO, "PRIVATE PROJECT", 22, 2.2)
        lx = CW / 2 - lw / 2
        o.append(lock(lx, lab_base))
        o.append(T(MONO, "PRIVATE PROJECT", 22, lx + 27, lab_base, LINE, 2.2))
        o.append(T(BSD, title, TS, CW / 2, title_base, PAPER, anchor="middle"))
        for k, ln in enumerate(desc or []):
            o.append(T(GEIST, ln, DS, CW / 2, desc_top + cap(GEIST, DS) + k * DLH, SAND, anchor="middle"))
        yy = chips_top
        for r_row in rows:
            tot = r_row[-1][2]
            xx = CW / 2 - tot / 2
            for label, w, _ in r_row:
                s_, _ = chip(xx, yy, label, CS, False, padx=CP, h=CH, rx=8, sw=1.5)
                o.append(s_); xx += w + CG
            yy += CH + CG
        o.append("</g>")
    o.append("</svg>")
    print("private: card", round(CW, 1), "x", H, "total", total_h)
    return write("work-private.svg", "".join(o))

# =================================================================== 3. WHAT WE DO  (centred, equal panels)
def what_we_do():
    W = 1200
    LEFT, RIGHT = 60, 1140
    GAP = 20
    FOCUS = [("01", "WEBSITES", "Designed and built around how your business works"),
             ("02", "CUSTOM BUSINESS SYSTEMS", "Systems made for the way your business runs")]
    ALSO = [("CUSTOM SOFTWARE", "Software made for your business"),
            ("NETWORK SECURITY", "Networks built and checked to protect your people and your data"),
            ("IT CONSULTING", "Practical IT advice for your business")]
    FW = (RIGHT - LEFT - GAP) / 2
    SW_ = (RIGHT - LEFT - 2 * GAP) / 3
    FP, SP = 28, 22
    FTS, FDS, FLH = 46, 30, 40
    STS, SDS, SLH = 36, 28, 36
    for _, n, _ in FOCUS: assert measure(BSD, n, FTS) <= FW - 2 * FP, (n, measure(BSD, n, FTS))
    for n, _ in ALSO: assert measure(BSD, n, STS) <= SW_ - 2 * SP, n
    IS = 32
    y = 52
    i1 = y + cap(GEIST, IS); i2 = i1 + 44
    lab1 = i2 + 58
    fy = lab1 + 22
    num_base = FP + cap(MONO, 24)
    t1 = num_base + 24 + cap(BSD, FTS)
    d_first = t1 + 22 + cap(GEIST, FDS)
    flines = [wrap(GEIST, f[2], FDS, FW - 2 * FP) for f in FOCUS]
    fh = math.ceil(d_first + FLH * (max(len(l) for l in flines) - 1) + 12 + FP)
    lab2 = fy + fh + 30 + cap(MONO, 24)
    sy = lab2 + 22
    slines = [wrap(GEIST, s[1], SDS, SW_ - 2 * SP) for s in ALSO]
    s_t = SP + 4 + cap(BSD, STS)
    s_d = s_t + 20 + cap(GEIST, SDS)
    sh = math.ceil(s_d + SLH * (max(len(l) for l in slines) - 1) + 12 + SP)
    H = math.ceil(sy + sh + 36)
    css = (".bar{animation:bar 10s ease-in-out infinite}"
           "@keyframes bar{0%,10%{transform:scaleX(1)}48%,60%{transform:scaleX(.36)}100%{transform:scaleX(1)}}" + RM)
    o = [svg_open(W, H, "What we do at O2S Labs",
                  "O2S Labs is a tech solutions company based in Egypt. Our focus: websites and custom business systems. We also offer custom software, network security and IT consulting.", css)]
    o.append(rect(0.5, 0.5, W - 1, H - 1, 16, fill=INK, stroke=INK2))
    o.append(T(GEIST, "O2S Labs is a tech solutions company based in Egypt.", IS, CX, i1, PAPER, anchor="middle"))
    o.append(T(GEIST, "We work with businesses in Egypt, the UK and worldwide.", IS, CX, i2, PAPER, anchor="middle"))

    def label(text, base):
        tr = 2.4
        w = measure(MONO, text, 24, tr)
        mid = base - cap(MONO, 24) / 2
        x0 = CX - w / 2
        return (T(MONO, text, 24, x0, base, LINE, tr) +
                f'<path d="M{LEFT} {f1(mid)}H{f1(x0-24)}M{f1(x0+w+24)} {f1(mid)}H{RIGHT}" stroke="{INK2}" stroke-width="1.5" fill="none"/>')
    o.append(label("OUR FOCUS", lab1))
    o.append(label("WE ALSO OFFER", lab2))
    for i, (num, name, desc) in enumerate(FOCUS):
        x0 = LEFT + i * (FW + GAP)
        o.append(f'<g transform="translate({f1(x0)} {f1(fy)})">')
        o.append(rect(0.5, 0.5, FW - 1, fh - 1, 14, fill=INK2, stroke=INK2, extra='fill-opacity="0.38"'))
        cx = FW / 2
        nw = measure(MONO, num, 24, 2.4); bw = 64
        tot = nw + 16 + bw; nx = cx - tot / 2
        o.append(T(MONO, num, 24, nx, num_base, PAPER, 2.4))
        bx = nx + nw + 16; by = num_base - cap(MONO, 24) / 2
        o.append(f'<rect class="bar" style="transform-origin:{f1(bx)}px {f1(by)}px;animation-delay:{i*1.6}s" x="{f1(bx)}" y="{f1(by-2)}" width="{bw}" height="4" rx="2" fill="{LIME}"/>')
        o.append(T(BSD, name, FTS, cx, t1, PAPER, anchor="middle"))
        for k, ln in enumerate(flines[i]):
            o.append(T(GEIST, ln, FDS, cx, d_first + k * FLH, SAND, anchor="middle"))
        o.append("</g>")
    for i, (name, desc) in enumerate(ALSO):
        x0 = LEFT + i * (SW_ + GAP)
        o.append(f'<g transform="translate({f1(x0)} {f1(sy)})">')
        o.append(rect(0.5, 0.5, SW_ - 1, sh - 1, 14, stroke=INK2))
        o.append(T(BSD, name, STS, SW_ / 2, s_t, PAPER, anchor="middle"))
        for k, ln in enumerate(slines[i]):
            o.append(T(GEIST, ln, SDS, SW_ / 2, s_d + k * SLH, LINE, anchor="middle"))
        o.append("</g>")
    o.append("</svg>")
    print("what-we-do: H", H, "focus", fh, "small", sh)
    return write("what-we-do.svg", "".join(o))

if __name__ == "__main__":
    paths = [featured(), private(), what_we_do()]
    for p in paths:
        check(p)
