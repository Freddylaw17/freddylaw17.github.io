// usage: node shot.js <url> <outPrefix> <mobile|desktop|WxH> [full] [dsf]
const { chromium } = require('playwright');
(async () => {
  const [url, out, mode, full, dsf] = process.argv.slice(2);
  let w = 1440, h = 900, mobile = false;
  if (mode === 'mobile') { w = 390; h = 844; mobile = true; }
  else if (/^\d+x\d+$/.test(mode)) { [w, h] = mode.split('x').map(Number); mobile = w < 768; }
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: Number(dsf || 1), isMobile: mobile, hasTouch: mobile, colorScheme: 'light' });
  const page = await ctx.newPage();
  const failed = [];
  page.on('requestfailed', r => failed.push(r.url().slice(0, 90)));
  page.on('pageerror', e => console.log('pageerror', e.message));
  await page.goto(url, { waitUntil: 'networkidle', timeout: 60000 }).catch(e => console.log('goto', e.message));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(400);
  await page.screenshot({ path: `${out}-fold.png` });
  const info = await page.evaluate(() => {
    const c = document.querySelector('.grid a.card:not([hidden])'); const r = c ? c.getBoundingClientRect() : null;
    return { sh: document.documentElement.scrollHeight, sw: document.documentElement.scrollWidth, firstCardTop: r ? Math.round(r.top + scrollY) : null, firstCardH: r ? Math.round(r.height) : null,
      fonts: [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + ' ' + f.weight).filter((v, i, a) => a.indexOf(v) === i) };
  });
  console.log(mode, JSON.stringify(info), failed.length ? 'failed: ' + failed.join(' | ') : '');
  if (full) {
    await page.addStyleTag({ content: '.grid .card{content-visibility:visible!important}' });
    for (let y = 0; y < info.sh; y += h) { await page.evaluate(v => scrollTo(0, v), y); await page.waitForTimeout(60); }
    await page.evaluate(() => scrollTo(0, 0)); await page.waitForTimeout(500);
    await page.screenshot({ path: `${out}-full.png`, fullPage: true });
  }
  await browser.close();
})();
