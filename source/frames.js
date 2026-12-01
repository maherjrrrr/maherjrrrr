// Renders still frames of an animated SVG at given times (seconds): node frames.js file.svg out-prefix 0 1.5 3
const { chromium } = require('/opt/node22/lib/node_modules/playwright');
const fs = require('fs');
(async () => {
  const [file, prefix, ...times] = process.argv.slice(2);
  const svg = fs.readFileSync(file, 'utf8');
  const m = svg.match(/viewBox="0 0 ([\d.]+) ([\d.]+)"/);
  const w = Math.round(+m[1]), h = Math.round(+m[2]);
  // WIDTH=390 renders the same SVG scaled to a phone width (to check that it is still readable there)
  const W = process.env.WIDTH ? +process.env.WIDTH : w, H = Math.round(h * W / w);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: W, height: H } });
  await p.goto('file://' + require('path').resolve(file));
  await p.evaluate(([W, H]) => { const r = document.documentElement; r.setAttribute('width', W); r.setAttribute('height', H); }, [W, H]);
  for (const t of (times.length ? times : ['0'])) {
    await p.evaluate((t) => {
      const root = document.documentElement; if (root.pauseAnimations) { root.pauseAnimations(); root.setCurrentTime(t); }
      document.getAnimations().forEach((a) => { a.pause(); a.currentTime = t * 1000; });
    }, +t);
    await p.screenshot({ path: `${prefix}-t${t}.png` }); console.log(`${prefix}-t${t}.png`);
  }
  await b.close();
})();
