// usage: [OUT_DIR=<dir>] node shelltest.js <address of the packaged preview, e.g. http://127.0.0.1:8767>
// Drives the review shell at a desktop and a phone size: direction switch, width presets, the note for links that leave the home page.
const BASE = (process.argv[2] || 'http://127.0.0.1:8767').replace(/\/$/, '');
const OUT_DIR = process.env.OUT_DIR || '.';
const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch();
  const res = {};
  for (const [name, w, h] of [['desk', 1280, 800], ['phone', 390, 760]]) {
    const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, hasTouch: name === 'phone', isMobile: name === 'phone' });
    const page = await ctx.newPage();
    const errs = [];
    page.on('console', m => { if (m.type() === 'error') errs.push(m.text().slice(0, 120)); });
    page.on('pageerror', e => errs.push('pageerror ' + String(e).slice(0, 120)));
    await page.goto(BASE + '/index.html', { waitUntil: 'load' });
    await page.waitForTimeout(800);
    const f = () => page.frames().find(fr => /\/(a|b)\/index\.html/.test(fr.url()));
    const info = async () => ({ src: f().url().replace(BASE, ''), frameW: await f().evaluate(() => innerWidth), layoutW: await f().evaluate(() => document.documentElement.clientWidth), h1: await f().evaluate(() => document.querySelector('h1').textContent), box: await page.evaluate(() => { const r = document.getElementById('view').getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; }), bar: await page.evaluate(() => Math.round(document.querySelector('.bar').getBoundingClientRect().height)), hash: await page.evaluate(() => location.hash) });
    res[name + ':start'] = await info();
    await page.screenshot({ path: `${OUT_DIR}/shell-${name}-a.png` });
    await page.click('#dirs button[data-dir="b"]'); await page.waitForTimeout(900);
    res[name + ':b'] = await info();
    if (await page.isVisible('#widths')) {
      await page.click('#widths button[data-width="390"]'); await page.waitForTimeout(400);
      res[name + ':b390'] = await info();
      await page.screenshot({ path: `${OUT_DIR}/shell-${name}-b390.png` });
      await page.click('#widths button[data-width="1440"]'); await page.waitForTimeout(400);
      res[name + ':b1440'] = await info();
      await page.screenshot({ path: `${OUT_DIR}/shell-${name}-b1440.png` });
    } else { await page.screenshot({ path: `${OUT_DIR}/shell-${name}-b.png` }); }
    // a link that leaves the home page
    await f().evaluate(() => document.querySelector('.grid a.card').click());
    await page.waitForTimeout(300);
    res[name + ':note'] = await page.evaluate(() => ({ hidden: document.getElementById('note').hidden, text: document.getElementById('note').innerText.replace(/\s+/g, ' ').slice(0, 120), href: document.getElementById('note-open').href }));
    res[name + ':after-click-frame'] = f().url().replace(BASE, '');
    await page.screenshot({ path: `${OUT_DIR}/shell-${name}-note.png` });
    res[name + ':errors'] = errs;
    await ctx.close();
  }
  console.log(JSON.stringify(res, null, 1));
  await browser.close();
})();
