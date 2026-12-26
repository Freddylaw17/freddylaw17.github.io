// usage: [OUT_DIR=<dir>] node states.js <url> <label>
// Checks one page at 320, 390, 768, 1024 and 1440 px: horizontal overflow, small targets, and the compact / pictures / filtered states.
const { chromium } = require('playwright');
(async () => {
  const [url, label] = process.argv.slice(2);
  const OUT_DIR = process.env.OUT_DIR || '.';
  const browser = await chromium.launch();
  const out = [];
  for (const w of [320, 390, 768, 1024, 1440]) {
    const ctx = await browser.newContext({ viewport: { width: w, height: w < 768 ? 844 : 900 }, deviceScaleFactor: 1, hasTouch: w < 768, isMobile: w < 768 });
    const page = await ctx.newPage();
    await page.goto(url, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(250);
    const base = await page.evaluate(() => {
      const vw = document.documentElement.clientWidth;
      const over = [];
      for (const el of document.querySelectorAll('body *')) {
        const r = el.getBoundingClientRect();
        if (r.width && (r.right > vw + 1 || r.left < -1)) {
          const cs = getComputedStyle(el);
          if (cs.position === 'fixed' || el.closest('svg') || el.closest('[hidden]')) continue;
          over.push((el.tagName + '.' + (el.className.baseVal ?? el.className)).slice(0, 40) + ' ' + Math.round(r.left) + '→' + Math.round(r.right));
        }
      }
      const small = [];
      for (const el of document.querySelectorAll('a[href], button, input, select, summary, label.find')) {
        const r = el.getBoundingClientRect();
        if (!r.width || !r.height) continue;
        const inline = el.tagName === 'A' && getComputedStyle(el).display === 'inline';
        if (inline) continue;
        if (r.height < 24 || r.width < 24) small.push(el.tagName + ' "' + (el.textContent || el.value || '').trim().slice(0, 24) + '" ' + Math.round(r.width) + '×' + Math.round(r.height));
      }
      const under44 = [];
      for (const el of document.querySelectorAll('button, input:not([type=radio]), select, summary, .menu > summary, nav a')) {
        const r = el.getBoundingClientRect();
        if (r.width && r.height && r.height < 44) under44.push(el.tagName + ' "' + (el.textContent || el.placeholder || '').trim().slice(0, 18) + '" ' + Math.round(r.height));
      }
      const card = document.querySelector('.grid .card');
      const cr = card.getBoundingClientRect();
      return { sw: document.documentElement.scrollWidth, vw, over: over.slice(0, 6), overN: over.length, small: small.slice(0, 6), under44: [...new Set(under44)].slice(0, 8), compact: document.querySelector('.grid').className, firstCardTop: Math.round(cr.top + scrollY), firstCardH: Math.round(cr.height), h1: (() => { const r = document.querySelector('h1').getBoundingClientRect(); return Math.round(r.width) + '×' + Math.round(r.height); })() };
    });
    // toggle the list/pictures view
    const tog = page.locator('#viewtog');
    let toggled = null;
    if (await tog.isVisible()) {
      await tog.click();
      await page.waitForTimeout(150);
      toggled = await page.evaluate(() => { const c = document.querySelector('.grid .card').getBoundingClientRect(); return { cls: document.querySelector('.grid').className, btn: document.getElementById('viewtog').textContent.trim(), cardH: Math.round(c.height), sw: document.documentElement.scrollWidth }; });
      await page.screenshot({ path: `${OUT_DIR}/state-${label}-${w}-toggled.png` });
      await tog.click();
    }
    // filter
    await page.fill('#q', 'Lagos');
    await page.waitForTimeout(200);
    const filt = await page.evaluate(() => ({ visible: [...document.querySelectorAll('.grid .card')].filter(c => c.offsetParent !== null && !c.hidden).length, hits: document.getElementById('hits').textContent.trim(), clear: !document.getElementById('clear').hidden }));
    await page.screenshot({ path: `${OUT_DIR}/state-${label}-${w}-filter.png` });
    await page.fill('#q', 'zzzz');
    await page.waitForTimeout(200);
    const none = await page.evaluate(() => { const n = document.getElementById('none'); return { shown: n.offsetParent !== null, text: n.textContent.trim().slice(0, 80) }; });
    await page.screenshot({ path: `${OUT_DIR}/state-${label}-${w}-none.png` });
    await page.fill('#q', '');
    await page.waitForTimeout(100);
    await page.evaluate(() => scrollTo(0, 0));
    await page.screenshot({ path: `${OUT_DIR}/state-${label}-${w}-top.png` });
    out.push({ w, ...base, toggled, filt, none });
    await ctx.close();
  }
  for (const o of out) console.log(JSON.stringify(o));
  await browser.close();
})();
