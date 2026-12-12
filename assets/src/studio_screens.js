// Drives Studio for studio_screens.py: node studio_screens.js <origin> <outdir>
const {chromium} = require('playwright');
const [origin, out] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 1250, height: 781}, deviceScaleFactor: 1.6});
  const errors = [];
  p.on('pageerror', e => errors.push(e.message));
  await p.addInitScript(() => { localStorage.setItem('panda-lang', 'vi'); localStorage.setItem('panda-welcomed', '1'); });
  await p.goto(origin + '/#home');
  await p.waitForTimeout(1200);
  const go = async v => { await p.evaluate(v => document.querySelector(`.sidebar [data-view="${v}"]`).click(), v); await p.waitForTimeout(700); };
  const shot = async name => { await p.waitForTimeout(300); await p.evaluate(() => document.getElementById('toast').classList.add('hidden')); await p.screenshot({path: `${out}/${name}.png`}); };
  await go('home'); await shot('studio-home');
  await go('manage'); await shot('studio-projects');
  await p.locator('#projects button', {hasText: 'Journal club SINUS-52'}).click();
  await p.waitForTimeout(600);
  await p.fill('#prompt', 'Làm journal club 5 slide PowerPoint về một RCT Tai Mũi Họng, style wetlab của Bamboo. Gợi ý bố cục phù hợp, chưa tạo file.');
  await p.click('#send');
  await p.waitForSelector('#briefDialog[open]');
  for (const label of ['Tiếng Việt', 'PowerPoint (sửa được)', 'Wet Lab · Figure First', 'Xanh tre'])
    await p.locator('#briefDialog label', {hasText: label}).first().click();
  await shot('studio-brief');
  await p.click('#briefOk');
  await p.waitForSelector('.approval');
  await p.waitForTimeout(1500);
  await p.evaluate(() => { const c = document.getElementById('chat'); c.scrollTop = c.scrollHeight; document.querySelector('.chat-shell').scrollIntoView({block: 'start'}); });
  await shot('studio-permission');
  await p.locator('.approval button', {hasText: 'Cho phép một lần'}).click();
  await p.waitForFunction(() => !document.querySelector('.approval') && !document.getElementById('send').disabled, null, {timeout: 20000});
  await p.waitForTimeout(800);
  await p.evaluate(() => { window.scrollTo(0, 0); const c = document.getElementById('chat'); c.scrollTop = c.scrollHeight; });
  await shot('studio-answer');
  await b.close();
  if (errors.length) { console.error(errors.join('\n')); process.exit(1); }
})();
