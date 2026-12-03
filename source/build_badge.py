"""Small banner that sits next to the LinkedIn link: build_badge.py -> ../assets/linkedin.svg
Same look as the stack tiles (ink panel, rounded badge with the logo), static (no motion needed for a button-sized image)."""
import json
from brand import *

ICONS = json.load(open(os.path.join(HERE, "icons.json")))["icons"]

def f1(v): return ("%.1f" % v).rstrip("0").rstrip(".")

def build():
    W, H = 330, 64
    BS = 44                                   # badge size
    x0, y0 = 12, (H - BS) / 2
    li = ICONS["linkedin"]
    sc = BS / 24
    o = [svg_open(W, H, "LinkedIn: Omar Maher", "Opens Omar Maher's LinkedIn profile.")]
    o.append(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{INK}" stroke="{INK2}"/>')
    # the official mark is a blue square with the "in" cut out; a paper-coloured square behind it makes the letters white
    o.append(f'<rect x="{f1(x0)}" y="{f1(y0)}" width="{BS}" height="{BS}" rx="{f1(BS*0.14)}" fill="{PAPER}"/>')
    o.append(f'<path transform="translate({f1(x0)} {f1(y0)}) scale({sc:.4f})" d="{li["d"]}" fill="{li["color"]}"/>')
    tx = x0 + BS + 16
    mid = H / 2
    ns, ls = 34, 18
    block = 0.8 * ns + 8 + 0.73 * ls
    top = mid - block / 2
    nb = top + 0.8 * ns
    d, _ = text_d(BSD, "OMAR MAHER", ns, tx, nb); o.append(f'<path d="{d}" fill="{PAPER}"/>')
    d, _ = text_d(MONO, "LINKEDIN PROFILE", ls, tx, nb + 8 + 0.73 * ls, ls * 0.1); o.append(f'<path d="{d}" fill="{LINE}"/>')
    # arrow at the right
    ax = W - 24
    o.append(f'<path d="M{ax-18} {f1(mid)}H{ax}M{ax-8} {f1(mid-8)}L{ax} {f1(mid)}L{ax-8} {f1(mid+8)}" fill="none" stroke="{LIME}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append("</svg>")
    return write("linkedin.svg", "".join(o))

if __name__ == "__main__":
    check(build())
