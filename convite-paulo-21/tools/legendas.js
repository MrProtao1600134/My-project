// Gera as legendas (PNG transparentes 1080x1920) a partir de um JSON: node tools/legendas.js subs.json outdir
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const subs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); const out = process.argv[3];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.resolve(__dirname, '../sepia/legendas.html'));
  await p.evaluate(() => document.fonts.ready);
  for (const s of subs) {
    await p.evaluate(s => window.setSub(s.who, s.line, s.cap), s);
    await p.evaluate(() => document.fonts.ready);
    await p.locator('#c').screenshot({ path: path.join(out, s.id + '.png'), omitBackground: true });
  }
  await b.close();
})();
