// Renderiza cada letreiro em PNG 1080x1920: node tools/letreiros.js
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.resolve(__dirname, '../sepia/letreiros.html'));
  await p.evaluate(() => document.fonts.ready);
  const keys = await p.evaluate(() => window.KEYS);
  for (const k of keys) {
    await p.evaluate(k => window.show(k), k);
    await p.evaluate(() => document.fonts.ready);
    await p.locator('#c').screenshot({ path: path.resolve(__dirname, `../sepia/cartoes/${k}.png`) });
  }
  await b.close(); console.log(keys.join(' '));
})();
