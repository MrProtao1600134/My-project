// Uso: node tools/frames.js 0.5 4.2 5 6.5 ...   -> screenshots de teste
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const out = process.env.OUT || '.';
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 1 });
  p.on('console', m => console.log('console:', m.text()));
  p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('file://' + path.resolve(__dirname, '../' + (process.env.PAGE||'index.html')) + '?render');
  await p.evaluate(() => document.fonts.ready);
  for (const t of process.argv.slice(2)) {
    await p.evaluate(t => render(t), +t);
    await p.screenshot({ path: `${out}/f_${t}.png` });
  }
  await b.close();
})();
