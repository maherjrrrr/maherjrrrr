# Design spec: Omar Ahmed Maher's GitHub profile ("Signal")

Everything here is the contract for all assets. Read it fully before drawing anything.

## Concept
A dark ink page with exactly ONE lime highlight per screen, built around the owner's real field: security and networks.
Premium, quiet, typographic. Not a template: no emoji, no icon packs, no gradients, no glow, no 3D, no drop shadows.

## Brand (from the brand sheet only; NO logo, NO lens mark, NO ruled-baseline lockup, NO wordmark artwork)
Colours (constants in brand.py): PAPER #F6F3EC, SAND #ECE7DB, INK #131310, LIME #D3F23A, INK2 #2B2A25, MUTED #5A564D, LINE #CDC7B7, LIME_DEEP #B9D81F.
- Every panel has an INK ground, a 1px INK2 border, 16px rounded corners (rx=16).
- On ink: PAPER = main text, SAND/LINE = secondary text, INK2 = hairlines and raised surfaces. LIME = highlight (text or fill) used sparingly: roughly one lime element group per panel.
- Never use MUTED on ink (it fails contrast). Never use LIME on a light ground. Do not introduce any other colour.
Type (all drawn as outlines through brand.py, so use only these faces):
- BSD (Big Shoulders Display Bold): headlines and big titles, ALWAYS CAPITALS.
- GEIST / GEIST_M: body sentences, sentence case, size >= 30 units.
- MONO (JetBrains Mono): small labels and numbers like "01 —", ALL CAPS, tracking about 0.1em (tracking = size * 0.1).
Language: numbered labels "01 —", hairline rules, generous spacing, strong alignment to a left edge at x=60 and a right edge at x=1140 on 1200-wide panels.

## Canvas and legibility
- Every asset is 1200 units wide (viewBox 0 0 1200 H). GitHub shows it at about 880 px on desktop and about 380 px on a phone (scale 0.32).
- Phone rule: anything the reader must read is >= 38 units (about 12 px on a phone). Decorative micro labels may be 26-30 units but must never carry meaning. Headlines should be 90 units or bigger.
- Keep the layout simple enough to survive the shrink: few elements, big type, lots of space.

## Motion (must work on GitHub: SVG shown as an image, no JavaScript, no external files)
- Use CSS @keyframes inside a <style> block (preferred, because it can respect reduced motion) and/or SMIL (<animate>, <animateTransform>, <animateMotion>).
- Add `@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }` inside the <style> and make the static state of every asset (no animation running) look complete and correct.
- Every animation loops forever and is slow and calm: cycles of 6-16 seconds, ease-in-out, no flashing, nothing faster than 2 flashes per second, opacity/transform only (no filters, no blur).
- Layout must never shift: animate only inside fixed areas. Animation is a detail, not the content: with all animation frozen the asset must still read perfectly.
- Typing effect = letters appear one after another (per-letter animation-delay), then the whole phrase leaves, then the next phrase types.
- Do not use <image>, <foreignObject>, <script>, @import, external URLs, or fonts by name. Everything is paths, rects, lines and circles.
- File budget: <= 150 KB each (brand.check() enforces it). Reuse glyph shapes with <defs>/<use> when the same letters repeat.

## Real content (use ONLY this text; do not invent anything else)
- Name: OMAR AHMED MAHER. Location label: CAI / LDN. Role: CO-FOUNDER & CEO at O2S LABS (plain text only). Study: CYBERSECURITY & NETWORKS, UNIVERSITY OF EAST LONDON.
- Hero headline: "I BUILD" (paper) then a lime phrase that rotates: SECURE SOFTWARE, SEGMENTED NETWORKS, BUSINESS SYSTEMS.
- Network trace nodes (left to right): USER, VLAN, ROUTER, ACL, SERVER (the owner built a segmented LAN with VLANs, DHCP, NAT and ACLs in Cisco Packet Tracer).
- Sections: 01 ABOUT ME, 02 WHAT WE DO, 03 SELECTED WORK, 04 STACK, 05 GET IN TOUCH.
- What we do (O2S Labs works with businesses in Egypt, the UK and worldwide). Our focus: WEBSITES ("Designed and built around how your business works") and CUSTOM BUSINESS SYSTEMS ("Systems made for the way your business runs"). Also: CUSTOM SOFTWARE ("Software made for your business"), NETWORK SECURITY ("Networks built and checked to protect your people and your data"), IT CONSULTING ("Practical IT advice for your business").
- Featured public project: TRIVNIX ERP IN JAVA. "A console ERP for a travel agency: vouchers, suppliers, agents and double-entry accounting." Facts: 158 TESTS PASS, 9 ROLES, 17 PERMISSIONS, JAVA 21. (Whole card links to https://github.com/maherjrrrr/java-project; the link is added in the README, not in the SVG.)
- Private projects, shown as cards ONLY, no links, no code details. Each card: mono label "PRIVATE PROJECT", a big title, optional one-line description, chips.
  1. TRIVNIX ERP (WEB): "A web ERP for a travel agency, in Arabic and English." Chips: CLOUDFLARE WORKERS, D1, JAVASCRIPT.
  2. O2S LABS WEBSITE: "The company website." Chips: ASTRO, CLOUDFLARE WORKERS.
  3. TRIVNIX HOTELS: no description. Chips: WEBSITE, API.
  4. HYDROCARCARE: no description. Chips: CLOUDFLARE WORKERS.
  5. CRM SYSTEM: no description. Chips: CLOUDFLARE WORKERS.
  6. STRPD FINANCE: no description. Chips: CLOUDFLARE WORKERS.
- Stack tiles (each with a short mono caption): JAVA 21 (secure console apps), JAVASCRIPT (web apps), HTML & CSS (interfaces), CLOUDFLARE WORKERS (back ends), D1 / SQLITE (databases), NODE.JS (tooling), GIT & GITHUB (version control), CISCO PACKET TRACER (network design), LINUX & BASH (command line).
- No statistics, no invented numbers, no certifications, no achievements, no years of experience.

## Files and conventions
- Output goes to ../assets/ (brand.OUT). One generator script per group in this folder, named build_<group>.py, runnable with `python3 build_<group>.py` from this folder. Scripts import `from brand import *`.
- Verify every asset: `brand.check(path)`, then render frames with `node frames.js ../assets/FILE.svg /tmp/FILE 0 3 6 9` and LOOK at the PNGs (Read tool), and again at phone width with `WIDTH=390 node frames.js ...`. Fix what looks wrong: overlaps, clipped text, weak hierarchy, unreadable small text.
- Do not touch files you do not own, do not run git, do not edit brand.py (ask in your report if you need a change).
