"""Animated contribution board: the owner's real contribution calendar (source/data/contributions.json) drawn in the brand palette.
Run by hand or by the GitHub Action (.github/workflows/contributions.yml). Output: ../assets/contributions.svg
Data format: {"total": int, "updated": "YYYY-MM-DD" (optional), "weeks": [{"days": [{"date": "YYYY-MM-DD", "level": 0-4}, ...]}, ...]}
Motion: a snake (like the old phone game) crosses the board, eats every lit square and grows by one block each time;
the squares grow back and it starts again. Pure CSS, no scripts: every segment shares one path animation with a time delay."""
import json, os, sys, datetime
from brand import *

W, PAD = 1200, 60
CYCLE = 9.0
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
LEVEL_OPACITY = {1: 0.30, 2: 0.55, 3: 0.78, 4: 1.0}   # lime tints on ink: the only "other" shades, all made from the brand colours

def f1(v): return ("%.1f" % v).rstrip("0").rstrip(".")

def build(data_path=None):
    data_path = data_path or os.path.join(HERE, "data", "contributions.json")
    data = json.load(open(data_path))
    weeks = data["weeks"]; total = int(data["total"])
    last = max(d["date"] for w in weeks for d in w["days"])
    updated = datetime.date.fromisoformat(data.get("updated", last))
    n = len(weeks)
    gx0, gx1 = 84, W - 84
    pitch = (gx1 - gx0) / n; cell = pitch - 4.2; r = 3
    gy0 = 168; rowp = pitch
    H = int(gy0 + 7 * rowp + 92)

    out = []
    # --- centred header: big number, then its label
    num_d, num_w = text_d(BSD, f"{total:,}", 76, 600, 82, 0, "middle")
    lab, _ = text_d(MONO, "CONTRIBUTIONS IN THE LAST YEAR", 24, 600, 116, 2.4, "middle")
    out.append(f'<path d="{num_d}" fill="{PAPER}"/><path d="{lab}" fill="{LINE}"/>')
    # --- month labels above the grid
    seen = None
    for i, w in enumerate(weeks):
        d0 = datetime.date.fromisoformat(w["days"][0]["date"])
        if d0.month != seen and (d0.day <= 7 or i == 0):
            seen = d0.month
            if i == 0 and n > 3 and datetime.date.fromisoformat(weeks[1]["days"][0]["date"]).month != d0.month:
                continue                      # the first week already belongs to the next month's label
            if i <= n - 3:
                md, _ = text_d(MONO, MONTHS[d0.month - 1], 24, gx0 + i * pitch, gy0 - 18, 2.4)
                out.append(f'<path d="{md}" fill="{LINE}" opacity=".8"/>')
    # --- cells
    defs = f'<defs><rect id="c" width="{f1(cell)}" height="{f1(cell)}" rx="{r}"/></defs>'
    base, active = [], {}
    for i, w in enumerate(weeks):
        x = gx0 + i * pitch
        for d in w["days"]:
            dt = datetime.date.fromisoformat(d["date"]); row = (dt.weekday() + 1) % 7   # Sunday = 0
            y = gy0 + row * rowp; lv = int(d["level"])
            if lv == 0:
                base.append(f'<use href="#c" x="{f1(x)}" y="{f1(y)}" fill="{INK2}"/>')
            else:
                base.append(f'<use href="#c" x="{f1(x)}" y="{f1(y)}" fill="{LIME}" opacity="{LEVEL_OPACITY[lv]}"/>')
                active[(i, row)] = (x, y)
    out.append("".join(base))

    # --- the snake's route: sweep every column that has a lit square top-to-bottom or bottom-to-top (zig-zag), glide straight
    #     along the top or bottom row through empty columns, then leave on the right. It never crosses itself.
    cols = sorted({c for c, _ in active})
    route = [(-1, 0)]                                  # route[i] = cell the head is in after i steps; index 0 = start (just left of the board)
    row = 0
    for c in range(0, n):
        route.append((c, row))
        if c in cols:
            tgt = 6 if row == 0 else 0
            step = 1 if tgt > row else -1
            while row != tgt:
                row += step; route.append((c, row))
    EXIT = n + 5
    LMAX = min(3 + len(active), 45)                    # snake length: starts at 3, +1 per lit square eaten (capped)
    for c in range(n, EXIT + 1):
        route.append((c, row))
    last = len(route) - 1
    STEP = max(0.045, min(0.075, 13.0 / (last + LMAX)))   # faster when the year is busy, so the loop stays under about 20 s
    STEP = round(STEP, 4)                                         # seconds per square
    H0 = LMAX                                          # head index at the start of its animation (so no segment needs a negative index)

    def cellpos(c, r_):
        return gx0 + c * pitch, gy0 + r_ * rowp

    def at(i):                                         # route cell at index i (i < 0: straight left of the start, clamped far outside the board)
        if i < 0:
            return (max(-1 + i, -7), 0)
        return route[min(i, last)]

    # keyframes over the whole timeline k = 0 .. H0 + last (route index i = k - H0), only at corners and ends
    ks = list(range(0, H0 + last + 1))
    pts = [at(k - H0) for k in ks]
    keep = [0] + [m for m in range(1, len(ks) - 1) if (pts[m][0] - pts[m-1][0], pts[m][1] - pts[m-1][1]) != (pts[m+1][0] - pts[m][0], pts[m+1][1] - pts[m][1])] + [len(ks) - 1]
    D = (H0 + last) * STEP
    CYC = round(D + 1.4, 1)
    pct = lambda t: ("%.2f" % (t / CYC * 100)).rstrip("0").rstrip(".")
    walk = "".join(f"{pct(k * STEP)}%{{transform:translate({f1(cellpos(*pts[k])[0])}px,{f1(cellpos(*pts[k])[1])}px)}}" for k in keep)
    kf = [f"@keyframes walk{{{walk}}}"]
    css = [f".sg{{animation:walk {CYC:g}s linear infinite}}.vg{{opacity:0}}"]

    # who is eaten when (time = head arrives), and when each extra segment appears
    t_exit_last = (last + LMAX) * STEP                 # the final segment has left the board
    R = pct(t_exit_last + 0.2)                         # squares start growing back here and are all back at the end of the loop
    eaten = []
    for i, cc in enumerate(route):
        if cc in active:
            eaten.append((i * STEP, cc))
    eaten.sort()
    covers = []
    for m, (t, cc) in enumerate(eaten):
        x, y = active[cc]
        kf.append(f"@keyframes e{m}{{0%,{pct(t)}%{{opacity:0}}{pct(t + .01)}%,{R}%{{opacity:1}}100%{{opacity:0}}}}")
        covers.append(f'<use class="ec" style="animation-name:e{m}" href="#k" x="{f1(x)}" y="{f1(y)}"/>')
    css.append(f".ec{{opacity:0;animation-duration:{CYC:g}s;animation-timing-function:linear;animation-iteration-count:infinite}}")
    defs_k = f'<rect id="k" x="-.7" y="-.7" width="{f1(cell + 1.4)}" height="{f1(cell + 1.4)}" rx="{r + .7}" fill="{INK2}"/>'
    # segments: j = 0 is the head. j < 3 exist from the start; segment j >= 3 appears when the (j-2)th square is eaten.
    segs = []
    t_end = last * STEP
    for j in range(LMAX):
        if j < 3:
            a, b = None, None
        else:
            a = eaten[j - 3][0] if j - 3 < len(eaten) else None
            b = t_end + j * STEP + 0.05
        if j >= 3:
            kf.append(f"@keyframes v{j}{{0%,{pct(a)}%{{opacity:0}}{pct(a + .01)}%,{pct(b)}%{{opacity:1}}{pct(b + .01)}%,100%{{opacity:0}}}}")
            vis = f"animation:v{j} {CYC:g}s linear infinite"
        else:
            vis = ""
        size = cell + 3 if j == 0 else cell
        off = -1.5 if j == 0 else 0
        col = PAPER if j == 0 else LIME
        segs.append(f'<g class="vg" style="{vis if j >= 3 else "animation:alive " + f"{CYC:g}s linear infinite"}">'
                    f'<rect class="sg" style="animation-delay:-{f1((H0 - j) * STEP)}s" x="{f1(off)}" y="{f1(off)}" width="{f1(size)}" height="{f1(size)}" rx="{r}" fill="{col}"/></g>')
    kf.append("@keyframes alive{0%,100%{opacity:1}}")
    defs = defs.replace("</defs>", defs_k + "</defs>")
    out.append("".join(covers))
    out.append("".join(reversed(segs)))                # tail first, so the head is drawn on top

    # --- legend, centred: LESS [cells] MORE, with the update date under it
    lw = measure(MONO, "LESS", 24, 2.4) + 16 + 5 * (cell + 4.2) - 4.2 + 16 + measure(MONO, "MORE", 24, 2.4)
    x = 600 - lw / 2; ly = H - 54
    ld, _ = text_d(MONO, "LESS", 24, x, ly, 2.4); out.append(f'<path d="{ld}" fill="{LINE}" opacity=".8"/>')
    x += measure(MONO, "LESS", 24, 2.4) + 16
    for lv in (0, 1, 2, 3, 4):
        fill, op = (INK2, 1) if lv == 0 else (LIME, LEVEL_OPACITY[lv])
        out.append(f'<use href="#c" x="{f1(x)}" y="{f1(ly - cell + 2)}" fill="{fill}" opacity="{op}"/>')
        x += cell + 4.2
    x += 12
    md, _ = text_d(MONO, "MORE", 24, x, ly, 2.4); out.append(f'<path d="{md}" fill="{LINE}" opacity=".8"/>')
    upd, _ = text_d(MONO, "UPDATED " + f"{updated.day} {MONTHS[updated.month-1]} {updated.year}", 22, 600, H - 18, 2.2, "middle")
    out.append(f'<path d="{upd}" fill="{LINE}" opacity=".6"/>')

    css_all = "".join(css) + "".join(kf) + "@media (prefers-reduced-motion: reduce){*{animation:none!important}.vg,.ec{opacity:0!important}}"
    svg = (svg_open(W, H, f"Contribution board: {total} contributions in the last year",
                    "Each square is a day; brighter lime means more contributions. A snake crosses the board, eats every lit square and grows by one block each time.", css_all)
           + f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="16" fill="{INK}" stroke="{INK2}"/>' + defs + "".join(out) + "</svg>")
    print(f"snake: {len(active)} lit squares, length 3 to {LMAX}, route {last} steps, loop {CYC:g}s")
    return write("contributions.svg", svg)

if __name__ == "__main__":
    ok = check(build(sys.argv[1] if len(sys.argv) > 1 else None))
    sys.exit(0 if ok else 1)
