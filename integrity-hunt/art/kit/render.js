// Usage : node tools_render.js in.svg out.png [scale] [clipX clipY clipW clipH]
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [inp, out, scale = '1', cx, cy, cw, ch] = process.argv.slice(2);
  const svg = fs.readFileSync(inp, 'utf8');
  const m = svg.match(/viewBox="0 0 (\d+) (\d+)"/);
  const W = +m[1], H = +m[2];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: +scale });
  await p.setContent(`<html><body style="margin:0">${svg}</body></html>`);
  const opt = { path: out };
  if (cx) opt.clip = { x: +cx, y: +cy, width: +cw, height: +ch };
  await p.screenshot(opt);
  await b.close();
})();
