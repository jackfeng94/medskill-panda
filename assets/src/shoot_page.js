// Screenshot one HTML page at 2x: node shoot_page.js <page.html> <out.png> [width]
const { chromium } = require('playwright');
(async () => {
  const [,, file, out, width] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +width || 1180, height: 900 }, deviceScaleFactor: 2 });
  await p.goto('file://' + require('path').resolve(file)); await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: out, fullPage: true });
  await b.close();
})();
