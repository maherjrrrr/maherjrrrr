"""Animated contribution board: the owner's real contribution calendar (source/data/contributions.json) drawn in the brand palette.
Run by hand or by the GitHub Action (.github/workflows/contributions.yml). Output: ../assets/contributions.svg
Data format: {"total": int, "updated": "YYYY-MM-DD" (optional), "weeks": [{"days": [{"date": "YYYY-MM-DD", "level": 0-4}, ...]}, ...]}
Motion: a lime scan line sweeps across the board; cells that have activity glow as it passes, then the board rests (9 s loop)."""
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
    gx0, gx1 = PAD, W - PAD
    pitch = (gx1 - gx0) / n; cell = pitch - 4.4; r = 3.2
    gy0 = 222; rowp = pitch
    H = int(gy0 + 7 * rowp + 96)

    out = []
    # --- header row: big number + label, updated date
    num_d, num_w = text_d(BSD, f"{total:,}", 120, PAD, 138)
    lab1, _ = text_d(MONO, "CONTRIBUTIONS", 30, PAD + num_w + 28, 96, 3)
    lab2, _ = text_d(MONO, "IN THE LAST YEAR", 30, PAD + num_w + 28, 138, 3)
    upd, _ = text_d(MONO, "UPDATED " + f"{updated.day} {MONTHS[updated.month-1]} {updated.year}", 26, W - PAD, 138, 2.6, "end")
    out.append(f'<path d="{num_d}" fill="{PAPER}"/><path d="{lab1}" fill="{LINE}"/><path d="{lab2}" fill="{LINE}"/><path d="{upd}" fill="{LINE}" opacity=".75"/>')
    # --- month labels above the grid
    seen = None
    for i, w in enumerate(weeks):
        d0 = datetime.date.fromisoformat(w["days"][0]["date"])
        if d0.month != seen and (d0.day <= 7 or i == 0):
            seen = d0.month
            if i == 0 and n > 3 and datetime.date.fromisoformat(weeks[1]["days"][0]["date"]).month != d0.month:
                continue                      # the first week already belongs to the next month's label
            if i <= n - 3:
                md, _ = text_d(MONO, MONTHS[d0.month - 1], 24, gx0 + i * pitch, gy0 - 22, 2.4)
                out.append(f'<path d="{md}" fill="{LINE}" opacity=".8"/>')
    # --- static cells (every cell once) via <use>
    defs = f'<defs><rect id="c" width="{f1(cell)}" height="{f1(cell)}" rx="{r}"/></defs>'
    base, lit, wave = [], [], []
    for i, w in enumerate(weeks):
        x = gx0 + i * pitch
        for d in w["days"]:
            dt = datetime.date.fromisoformat(d["date"]); row = (dt.weekday() + 1) % 7   # Sunday = 0
            y = gy0 + row * rowp; lv = int(d["level"])
            delay = f"{i * 0.1:.2f}"
            if lv == 0:
                base.append(f'<use href="#c" x="{f1(x)}" y="{f1(y)}" fill="{INK2}"/>')
                wave.append(f'<use class="g" href="#c" x="{f1(x)}" y="{f1(y)}" fill="{PAPER}" style="animation-delay:{delay}s"/>')
            else:
                base.append(f'<use href="#c" x="{f1(x)}" y="{f1(y)}" fill="{LIME}" opacity="{LEVEL_OPACITY[lv]}"/>')
                lit.append(f'<use class="a" href="#c" x="{f1(x)}" y="{f1(y)}" fill="{LIME}" style="animation-delay:{delay}s"/>')
    out.append("".join(base)); out.append("".join(wave)); out.append("".join(lit))
    gh = 7 * rowp - 4.4
    out.append(f'<rect class="scan" x="{gx0 - 3}" y="{f1(gy0 - 8)}" width="3" height="{f1(gh + 16)}" rx="1.5" fill="{LIME}"/>')
    # --- legend
    lx = W - PAD
    leg, _ = text_d(MONO, "MORE", 24, lx, H - 30, 2.4, "end"); out.append(f'<path d="{leg}" fill="{LINE}" opacity=".8"/>')
    mw = measure(MONO, "MORE", 24, 2.4); x = lx - mw - 16
    for lv in (4, 3, 2, 1, 0):
        x -= cell + 4.4
        fill, op = (INK2, 1) if lv == 0 else (LIME, LEVEL_OPACITY[lv])
        out.append(f'<use href="#c" x="{f1(x)}" y="{H - 30 - cell + 2}" fill="{fill}" opacity="{op}"/>')
    ld, _ = text_d(MONO, "LESS", 24, x - 16, H - 30, 2.4, "end"); out.append(f'<path d="{ld}" fill="{LINE}" opacity=".8"/>')

    sweep_end = n * 0.1 / CYCLE * 100          # percent of the cycle in which the scan line crosses the board
    css = (f".g{{animation:gl {CYCLE}s ease-in-out infinite;opacity:0}}.a{{animation:ac {CYCLE}s ease-in-out infinite;opacity:0}}"
           f".scan{{animation:sc {CYCLE}s linear infinite;opacity:0}}"
           f"@keyframes gl{{0%,100%{{opacity:0}}3%{{opacity:.10}}10%{{opacity:0}}}}"
           f"@keyframes ac{{0%,100%{{opacity:0}}3%{{opacity:.95}}13%{{opacity:0}}}}"
           f"@keyframes sc{{0%{{transform:translateX(0);opacity:0}}1.5%{{opacity:.9}}{sweep_end:.1f}%{{transform:translateX({f1(gx1 - gx0)}px);opacity:.9}}{sweep_end + 2:.1f}%{{opacity:0;transform:translateX({f1(gx1 - gx0)}px)}}100%{{opacity:0}}}}"
           "@media (prefers-reduced-motion: reduce){*{animation:none!important}.g,.a,.scan{opacity:0!important}}")
    svg = (svg_open(W, H, f"Contribution board: {total} contributions in the last year", "Each square is a day; brighter lime means more contributions.", css)
           + f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="16" fill="{INK}" stroke="{INK2}"/>' + defs + "".join(out) + "</svg>")
    return write("contributions.svg", svg)

if __name__ == "__main__":
    ok = check(build(sys.argv[1] if len(sys.argv) > 1 else None))
    sys.exit(0 if ok else 1)
