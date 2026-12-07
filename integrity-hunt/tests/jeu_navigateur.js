// Parcours du jeu dans Chromium, sans JavaScript (le jeu n'en contient pas).
// Usage : node tests/jeu_navigateur.js <page.html> [sharepoint]  → affiche un résultat JSON.
// Mode « sharepoint » : la page est affichée comme le font certains hébergeurs (SharePoint notamment),
// dans un cadre isolé (iframe srcdoc sandbox, scripts interdits) où tous les liens partent vers un nouvel onglet.
const {chromium} = require('playwright');
const fs = require('fs');
const crypto = require('crypto');

(async () => {
  const path = process.argv[2];
  const sharepoint = process.argv[3] === 'sharepoint';
  const b = await chromium.launch();
  const ctx = await b.newContext({javaScriptEnabled: sharepoint, viewport: {width: 1440, height: 900}});
  const page = await ctx.newPage();
  const ext = [];
  let popups = 0;
  ctx.on('page', () => popups++);
  page.on('request', r => { if (!/^(file|data|about):/.test(r.url())) ext.push(r.url()); });
  let f;
  if (sharepoint) {
    const html = fs.readFileSync(path, 'utf8').replace('<head>', '<head><base target="_blank">');
    await page.setContent('<body style="margin:0"><iframe id="f" sandbox="allow-same-origin allow-popups allow-forms" ' +
                          'style="width:100vw;height:100vh;border:0"></iframe></body>');
    await page.$eval('#f', (el, h) => { el.srcdoc = h; }, html);
    await page.waitForTimeout(800);
    f = page.frames()[1];
  } else {
    await page.goto('file://' + path);
    await page.waitForTimeout(200);
    f = page.mainFrame();
  }
  const r = {};
  const visible = sel => f.isVisible(sel);
  // le compteur est du contenu généré en CSS : on compare l'image du chiffre et sa largeur
  const counter = async () => {
    const el = f.locator('.status .n-risk');
    const png = await el.screenshot();
    return crypto.createHash('md5').update(png).digest('hex').slice(0, 8) + ':' + Math.round((await el.boundingBox()).width);
  };
  const clickZone = async id => {
    const bx = await f.locator('#z-' + id).boundingBox();
    await page.mouse.click(bx.x + bx.width / 2, bx.y + bx.height / 2);
  };

  r.intro_default = await visible('.onb') && await visible('#etape-1');
  await f.click('.onb .nav label.primary.on-1');
  r.step2 = await visible('#etape-2') && !(await visible('#etape-1'));
  await f.click('.onb .nav label.primary.on-2');
  await f.click('.onb .nav label.primary.on-3');
  r.step4 = await visible('#etape-4');
  await f.click('.onb .nav label.primary.on-4');
  r.step5 = await visible('#etape-5') && !(await visible('#etape-4'));
  await f.click('.onb .go');
  r.intro_closed = !(await visible('.onb'));
  r.counter0 = await counter();
  await clickZone('s01');
  r.panel_open = await visible('#z-s01 > .panel');
  r.counter1 = await counter();
  await f.click('#z-s01 .panel .close');
  r.panel_closed = !(await visible('#z-s01 > .panel'));
  r.still_found = await f.isChecked('#t-s01');
  r.mark = await visible('#z-s01 > .mark');
  await clickZone('s01');
  r.reopen = await visible('#z-s01 > .panel');
  await f.click('#z-s01 .panel .foot label');
  await clickZone('l-anniversaire');
  r.decoy_panel = await visible('#z-l-anniversaire > .panel');
  r.counter_after_decoy = await counter();
  await f.click('#z-l-anniversaire .panel .close');
  await f.click('.bar button[popovertarget="aide"]');
  r.rules_open = await visible('#aide');
  await f.click('#aide .close');
  await f.click('.bar button[popovertarget="liste"]');
  r.list_open = await visible('#liste');
  r.list_found = await visible('#li-s01 .fd') && !(await visible('#li-s01 .nf'));
  r.list_hint = await visible('#li-s02 .nf details');
  await f.click('#liste .close');
  r.list_closed = !(await visible('#liste'));
  r.banner_before = await visible('.banner');
  for (const s of ['s02', 's03', 's04', 's05', 's06', 's07', 's08', 's09', 's10']) {
    await clickZone(s);
    await f.click(`#z-${s} .panel .close`);
  }
  r.counter10 = await counter();
  r.banner_after = await visible('.banner');
  await f.click('.banner button');
  r.end_all = await visible('#bilan .end-all') && !(await visible('#bilan .end-some'));
  await f.click('#bilan button[type=reset]');
  await f.click('#bilan .close');
  await f.click('.onb .go');
  r.reset = !(await f.isChecked('#t-s01')) && (await counter()) === r.counter0;
  r.popups = popups;
  r.external_requests = ext;
  console.log(JSON.stringify(r));
  await b.close();
})();
