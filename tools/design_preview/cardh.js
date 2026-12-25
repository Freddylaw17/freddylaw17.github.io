// usage: node cardh.js <url>...   Real compact-card heights on phones, with and without web fonts (the repo's layout check blocks them).
const { chromium } = require('playwright');
(async () => {
  const urls = process.argv.slice(2);
  const browser = await chromium.launch();
  for (const url of urls) for (const fonts of [true, false]) for (const [w, h] of [[320, 568], [360, 740], [390, 844]]) {
    const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, hasTouch: true, isMobile: true });
    const page = await ctx.newPage();
    await page.route('**/*', r => { const u = r.request().url(); if (/googletagmanager|cloudflareinsights/.test(u)) return r.abort(); if (!fonts && !/^https?:\/\/127\.0\.0\.1/.test(u)) return r.abort(); return r.continue(); });
    await page.goto(url, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(250);
    const r = await page.evaluate(() => {
      const c0 = document.querySelector('.grid .card').getBoundingClientRect();
      const firstTop = Math.round(c0.top + scrollY);
      const st = document.createElement('style'); st.textContent = '.grid .card{content-visibility:visible!important}'; document.head.appendChild(st);
      const cards = [...document.querySelectorAll('.grid .card')];
      const hs = cards.map(c => Math.round(c.getBoundingClientRect().height));
      const worst = cards[hs.indexOf(Math.max(...hs))].querySelector('h2').textContent;
      const clipped = cards.filter(c => { const e = c.querySelector('.cov'); return e && e.scrollWidth > e.clientWidth + 1; }).length;
      return { compact: document.querySelector('.grid').classList.contains('compact'), firstTop, max: Math.max(...hs), min: Math.min(...hs), over120: hs.filter(x => x > 120).length, worst, covClipped: clipped, sw: document.documentElement.scrollWidth };
    });
    console.log(url.replace(/^http:\/\/127.0.0.1:/, '').padEnd(18), fonts ? 'webfonts' : 'fallback', w, JSON.stringify(r));
    await ctx.close();
  }
  await browser.close();
})();
