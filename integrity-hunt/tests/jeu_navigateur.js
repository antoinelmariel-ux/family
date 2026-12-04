// Parcours du jeu dans Chromium, JavaScript désactivé (le jeu n'en contient pas).
// Usage : node tests/jeu_navigateur.js <page.html>  → affiche un résultat JSON.
const {chromium} = require('playwright');
(async () => {
  const file = 'file://' + process.argv[2];
  const b = await chromium.launch();
  const ctx = await b.newContext({javaScriptEnabled: false, viewport: {width: 1440, height: 900}});
  const p = await ctx.newPage();
  const ext = [];
  p.on('request', r => { if (!/^(file|data):/.test(r.url())) ext.push(r.url()); });
  const r = {};
  const visible = sel => p.isVisible(sel);
  // le compteur est du contenu généré en CSS : on compare l'image du chiffre et sa largeur
  const crypto = require('crypto');
  const counter = async () => {
    const el = p.locator('.status .n-risk');
    const png = await el.screenshot();
    return crypto.createHash('md5').update(png).digest('hex').slice(0, 8) + ':' + Math.round((await el.boundingBox()).width);
  };
  await p.goto(file); await p.waitForTimeout(200);
  r.intro_default = await visible('#etape-1');
  await p.click('#etape-1 .nav a.primary'); r.step2 = await visible('#etape-2') && !(await visible('#etape-1'));
  await p.goto(file + '#outils'); r.intro_closed = !(await visible('.onb'));
  r.counter0 = await counter();
  const clickZone = async id => {
    const bx = await p.locator('#z-' + id).boundingBox();
    await p.mouse.click(bx.x + bx.width / 2, bx.y + bx.height / 2);
  };
  await clickZone('s01');
  r.panel_open = await visible('#z-s01 > .panel');
  r.counter1 = await counter();
  await p.click('#z-s01 .panel .close');
  r.panel_closed = !(await visible('#z-s01 > .panel'));
  r.still_found = await p.isChecked('#t-s01');
  r.mark = await visible('#z-s01 > .mark');
  await clickZone('s01'); r.reopen = await visible('#z-s01 > .panel');
  await p.click('#z-s01 .panel .foot label');
  await clickZone('l-anniversaire'); r.decoy_panel = await visible('#z-l-anniversaire > .panel');
  r.counter_after_decoy = await counter();
  await p.click('#z-l-anniversaire .panel .close');
  await p.goto(file + '#liste');
  r.list_found = await visible('#li-s01 .fd') && !(await visible('#li-s01 .nf'));
  r.list_hint = await visible('#li-s02 .nf details');
  r.banner_before = await visible('.banner');
  for (const s of ['s02', 's03', 's04', 's05', 's06', 's07', 's08', 's09', 's10']) {
    await p.goto(file + '#outils'); await clickZone(s); await p.click(`#z-${s} .panel .close`);
  }
  r.counter10 = await counter();
  r.banner_after = await visible('.banner');
  await p.goto(file + '#bilan');
  r.end_all = await visible('#bilan .end-all') && !(await visible('#bilan .end-some'));
  await p.click('#bilan button[type=reset]');
  await p.goto(file + '#outils');
  r.reset = !(await p.isChecked('#t-s01')) && (await counter()) === r.counter0;
  r.external_requests = ext;
  console.log(JSON.stringify(r));
  await b.close();
})();
