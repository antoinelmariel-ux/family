// Inspection des traits d'un SVG de personnage (tests de jonction).
// Usage : node kit/inspect.js in.svg outprefix [échelle]
// Produit : outprefix.full.png (tout), outprefix.ink.png (traits seuls), outprefix.fill.png (aplats seuls)
// et outprefix.json : pour chaque trait (polygon.ln) son contour et ses extrémités, en pixels des images.
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [inp, pre, scale = '1'] = process.argv.slice(2);
  const svg = fs.readFileSync(inp, 'utf8');
  const m = svg.match(/width="(\d+)" height="(\d+)"/);
  const W = +m[1], H = +m[2];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: +scale });
  await p.setContent(`<html><body style="margin:0">${svg}<style id="mode"></style></body></html>`);
  const shot = async (css, name) => {
    await p.evaluate(c => { document.getElementById('mode').textContent = c; }, css);
    await p.screenshot({ path: `${pre}.${name}.png` });
  };
  const SHAPES = 'polygon,path,circle,ellipse,rect,polyline,line';
  await shot('', 'full');
  // traits seuls : aplats transparents (le fond, rect.bg, reste), contours des formes gardés
  await shot(`svg :is(${SHAPES}):not(.ln):not(.bg){fill-opacity:0!important}`, 'ink');
  // aplats seuls : traits masqués, contours (stroke) retirés
  await shot(`svg .ln{fill-opacity:0!important} svg :is(${SHAPES}){stroke-opacity:0!important}`, 'fill');
  const data = await p.evaluate((k) => {
    const svg = document.querySelector('svg');
    const out = [];
    const T = (el, x, y) => { const pt = svg.createSVGPoint(); pt.x = x; pt.y = y; const q = pt.matrixTransform(el.getCTM()); return [q.x * k, q.y * k]; };
    document.querySelectorAll('polygon.ln').forEach((el, i) => {
      const P = Array.from(el.points).map(q => T(el, q.x, q.y));
      const e = el.getAttribute('data-e');
      let ends = null;
      if (e) { const v = e.split(' ').map(Number); ends = [T(el, v[0], v[1]), T(el, v[2], v[3])]; }
      out.push({ i, poly: P, ends, hl: el.classList.contains('hl') });
    });
    return out;
  }, +scale);
  fs.writeFileSync(`${pre}.json`, JSON.stringify(data));
  await b.close();
})();
