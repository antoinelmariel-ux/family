// Rendu d'un SVG en PNG/JPEG avec le Chromium préinstallé.
// Usage : node kit/render.js in.svg out.(png|jpg) [échelle] [x y l h]   (x y relatifs à l'image)
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [inp, out, scale = '1', cx, cy, cw, ch] = process.argv.slice(2);
  const svg = fs.readFileSync(inp, 'utf8');
  const m = svg.match(/width="(\d+)" height="(\d+)"/);
  const W = +m[1], H = +m[2];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: +scale });
  await p.setContent(`<html><body style="margin:0">${svg}</body></html>`);
  const opt = { path: out };
  if (/\.jpe?g$/.test(out)) { opt.type = 'jpeg'; opt.quality = 88; }
  if (cx) opt.clip = { x: +cx, y: +cy, width: +cw, height: +ch };
  await p.screenshot(opt);
  await b.close();
})();
