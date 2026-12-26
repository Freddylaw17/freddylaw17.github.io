/* Page check for the Hong Kong map (added 9 Dec 2026).
   Opens the real page in a headless browser, on a phone and a desktop screen, and fails if:
   - the page throws a JavaScript error;
   - the areas or church points on the map do not match the data;
   - the page jumps while loading (Cumulative Layout Shift above the budget);
   - text cannot be read in dark mode (contrast under 3 to 1);
   - the main controls (tabs, search, church card, Compare, About, saved-view link) stop working.
   Requests to other sites are blocked, so the result does not depend on the network.
   Run:  node tests/page_check.js   (needs: npm i playwright && npx playwright install chromium) */
const {chromium, devices} = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path'), crypto = require('crypto');

const ROOT = path.resolve(__dirname, '..');
const CLS_BUDGET = 0.1;            // Google's "good" threshold
const SLOW_MS = 300;
const LEAFLET_SHA256 = '20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=';  // as published by leafletjs.com for 1.9.4
const TYPES = {'.html':'text/html; charset=utf-8', '.js':'application/javascript', '.json':'application/json', '.css':'text/css', '.png':'image/png', '.jpg':'image/jpeg', '.svg':'image/svg+xml', '.txt':'text/plain'};

function serve() {
  return new Promise(res => {
    const s = http.createServer((q, r) => {
      let p = decodeURIComponent(q.url.split('?')[0]); if (p.endsWith('/')) p += 'index.html';
      const f = path.join(ROOT, p);
      if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
      r.writeHead(200, {'content-type': TYPES[path.extname(f)] || 'application/octet-stream'}); fs.createReadStream(f).pipe(r);
    }).listen(0, '127.0.0.1', () => res(s));
  });
}

const fails = [];
const check = (ok, what) => { console.log((ok ? '  ok   ' : '  FAIL ') + what); if (!ok) fails.push(what); };

async function open(browser, base, opt, hash) {
  const ctx = await browser.newContext(opt), page = await ctx.newPage(), errs = [];
  page.on('pageerror', e => errs.push(e.message));
  await page.addInitScript(() => {
    window.__cls = 0;
    new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; }).observe({type: 'layout-shift', buffered: true});
  });
  // a slow phone on a slow line: the page paints before its scripts and data arrive, which is when layout shift shows
  const cdp = await ctx.newCDPSession(page); await cdp.send('Emulation.setCPUThrottlingRate', {rate: 4});
  await page.route('**/*', async r => { if (!r.request().url().startsWith(base)) return r.abort();
    if (r.request().resourceType() !== 'document') await new Promise(f => setTimeout(f, SLOW_MS)); try { await r.continue(); } catch (e) {} });
  // the page keeps its map in a private scope; note it when Leaflet creates it
  await page.route('**/vendor/leaflet-1.9.4.js', r => r.fulfill({contentType: 'application/javascript',
    body: fs.readFileSync(path.join(ROOT, 'vendor/leaflet-1.9.4.js'), 'utf8') +
      '\n;L.Map.addInitHook(function(){(window.__maps=window.__maps||[]).push(this)});'}));
  await page.goto(base + '/' + (hash || ''), {waitUntil: 'load'});
  await page.waitForTimeout(7000);
  await cdp.send('Emulation.setCPUThrottlingRate', {rate: 1});   // full speed again for the control checks
  return {ctx, page, errs};
}
const onMap = page => page.evaluate(() => {
  const M = window.__maps.find(m => m._container.id === 'lmap'); let areas = 0, points = 0;
  M.eachLayer(l => { if (l instanceof L.CircleMarker) points++; else if (l instanceof L.Polygon && l.feature && l.options.fillColor) areas++; });
  return {areas, points};
});

/* Finds text that cannot be read against its background (contrast under 3 to 1). Runs inside the page. */
const SCAN = () => {
  const P = s => { const m = s.match(/rgba?\(([^)]+)\)/); if (!m) return null; const a = m[1].split(/[,\s\/]+/).filter(Boolean).map(Number); return [a[0], a[1], a[2], a.length > 3 ? a[3] : 1]; };
  const L = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
  const over = (t, b) => [0, 1, 2].map(i => t[i] * t[3] + b[i] * (1 - t[3])).concat(1);
  const bgOf = e => {
    const st = []; let img = false;
    for (let n = e; n; n = n.parentElement) { const cs = getComputedStyle(n); const c = P(cs.backgroundColor); if (cs.backgroundImage !== 'none') img = true; if (c && c[3] > 0) { st.push(c); if (c[3] === 1) break; } }
    let b = [255, 255, 255, 1];
    const root = P(getComputedStyle(document.documentElement).backgroundColor) || P(getComputedStyle(document.body).backgroundColor);
    if (!st.length || st[st.length - 1][3] < 1) b = (root && root[3] > 0) ? over(root, b) : b;
    for (let i = st.length - 1; i >= 0; i--) b = over(st[i], b);
    return [b, img];
  };
  const out = {};
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) {
    const t = n.textContent.trim(); if (t.length < 2) continue;
    const e = n.parentElement; if (!e || e.closest('script,style,noscript,svg,option')) continue;
    const cs = getComputedStyle(e); if (cs.visibility === 'hidden' || cs.display === 'none' || +cs.opacity < .2) continue;
    const r = e.getBoundingClientRect(); if (r.width < 2 || r.height < 2) continue;
    if (!e.offsetParent && cs.position !== 'fixed') continue;
    let fg = P(cs.color); if (!fg) continue;
    const [bg, img] = bgOf(e); if (img) continue;
    fg = over(fg, bg); const l1 = L(fg), l2 = L(bg); const cr = (Math.max(l1, l2) + .05) / (Math.min(l1, l2) + .05);
    const big = parseFloat(cs.fontSize) >= 24 || (parseFloat(cs.fontSize) >= 18.66 && +cs.fontWeight >= 700);
    if (cr < 3 && !e.closest('.blabel, #uxcopy')) {
      const path = [];
      for (let x = e, i = 0; x && i < 4; x = x.parentElement, i++) path.push(x.tagName.toLowerCase() + (x.id ? '#' + x.id : '') + (typeof x.className === 'string' && x.className ? '.' + x.className.trim().split(/\s+/).slice(0, 2).join('.') : ''));
      const k = path.slice(0, 3).join(' < ');
      const prev = out[k];
      if (!prev || cr < prev.cr) out[k] = {cr: +cr.toFixed(2), fg: cs.color, bg: 'rgb(' + bg.slice(0, 3).map(Math.round) + ')', t: t.slice(0, 40)};
    }
  }
  return out;
};

(async () => {
  const sha = crypto.createHash('sha256').update(fs.readFileSync(path.join(ROOT, 'vendor/leaflet-1.9.4.js'))).digest('base64');
  console.log('Leaflet file'); check(sha === LEAFLET_SHA256, 'vendor/leaflet-1.9.4.js is the published 1.9.4 file');
  const D = JSON.parse(fs.readFileSync(path.join(ROOT, 'data.json'), 'utf8')), G = JSON.parse(fs.readFileSync(path.join(ROOT, 'dcca.json'), 'utf8'));
  const nCh = D.churches.length, nPts = D.churches.filter(r => r.la).length, nAreas = G.features.length;

  const server = await serve(), base = 'http://127.0.0.1:' + server.address().port;
  const browser = await chromium.launch();
  const screens = [['phone', {viewport: {width: 412, height: 823}, isMobile: true, hasTouch: true, userAgent: devices['Moto G4'].userAgent}], ['desktop', {viewport: {width: 1350, height: 940}}]];

  for (const [name, opt] of screens) {
    console.log(`${name}: home view`);
    let {ctx, page, errs} = await open(browser, base, opt);
    const m = await onMap(page);
    const s = await page.evaluate(() => ({count: document.getElementById('count').textContent, list: document.querySelectorAll('#list > *').length,
      boot: document.documentElement.classList.contains('hkboot'), side: getComputedStyle(document.getElementById('side')).visibility, cls: window.__cls,
      tabs: document.querySelectorAll('.stabs [role=tab]').length}));
    check(errs.length === 0, 'no JavaScript errors' + (errs.length ? ': ' + errs[0] : ''));
    check(m.areas === nAreas, `every area is drawn and coloured (${m.areas} of ${nAreas})`);
    check(s.count.replace(/,/g, '').includes(String(nCh)) && s.list > 0, `the list shows all ${nCh} churches ("${s.count.trim()}")`);
    check(!s.boot && s.side === 'visible' && s.tabs === 3, 'the side panel is built and visible');
    check(s.cls <= CLS_BUDGET, `layout shift ${s.cls.toFixed(3)} within ${CLS_BUDGET}`);
    await page.click('#dotsnow'); await page.waitForTimeout(800);
    const m2 = await onMap(page);
    check(m2.points === nPts, `"Show them now" draws one point for each church with a location (${m2.points} of ${nPts})`);

    console.log(`${name}: controls`);
    const tab = async id => { await page.click(id); return page.$eval(id, e => e.getAttribute('aria-selected')); };
    check(await tab('#tab-ar') === 'true' && await tab('#tab-ly') === 'true' && await tab('#tab-ch') === 'true', 'Churches / Areas / Layers tabs switch the panel');
    await page.click('#uxcmp'); await page.waitForTimeout(400);
    const tv = await page.$eval('#shell', e => e.dataset.view);
    await page.click('.views button[data-v="map"]'); await page.waitForTimeout(400);
    check(tv === 'table' && await page.$eval('#shell', e => e.dataset.view) === 'map', 'Compare opens the table and the map comes back');
    const onScreen = sel => page.evaluate(sel => { const e = document.querySelector(sel); if (!e || getComputedStyle(e).display === 'none') return false; const r = e.getBoundingClientRect(); return r.height > 0 && r.top < innerHeight && r.bottom > 0; }, sel);
    const shown = {};
    for (const [v, sel] of [['research', '#v-research'], ['method', '#v-method, #v-denom']]) {
      await page.click(`.views button[data-v="${v}"]`); await page.waitForTimeout(400); await page.evaluate(() => scrollTo(0, 0));
      shown[v] = await onScreen(sel) && !(await onScreen('#side')) && !(await onScreen('#lmap')); }
    await page.click('#uxcmp'); await page.waitForTimeout(400); await page.evaluate(() => scrollTo(0, 0));
    shown.table = await onScreen('#v-table') && !(await onScreen('#side')) && !(await onScreen('#lmap'));
    await page.click('.views button[data-v="map"]'); await page.waitForTimeout(400);
    check(shown.table && shown.research && shown.method && await onScreen('#lmap'), `Compare, Findings and Method each replace the map and list on screen (${JSON.stringify(shown)})`);

    await page.click('#aboutbtn'); await page.waitForTimeout(300);
    check(await page.evaluate(() => { const a = document.getElementById('aboutsheet'); return !!a && !a.hidden; }), 'the About sheet opens');
    await page.keyboard.press('Escape');
    await page.fill('#q', 'baptist'); await page.waitForTimeout(700);
    const found = parseInt((await page.$eval('#count', e => e.textContent)).replace(/,/g, ''), 10);
    check(found > 0 && found < nCh, `search narrows the list (${found} for "baptist")`);
    await page.click('#list > *'); await page.waitForTimeout(700);
    check(await page.evaluate(() => !document.getElementById('card').hidden), 'a church card opens from the list');
    await page.evaluate(() => { window.__copied = null; navigator.clipboard.writeText = t => { window.__copied = t; return Promise.resolve(); }; });
    await page.click('#sharev'); await page.waitForTimeout(300);
    const copied = await page.evaluate(() => window.__copied);
    check(copied === await page.evaluate(() => location.href) && copied.startsWith(base + '/#v-'), `Copy link copies this page's own address (${String(copied).slice(0, 60)})`);
    const hash = await page.evaluate(() => location.hash);
    check(/^#v-/.test(hash), 'Copy link saves the view in the address');
    check(errs.length === 0, 'no JavaScript errors after using the controls' + (errs.length ? ': ' + errs[0] : ''));
    await ctx.close();

    console.log(`${name}: saved-view link`);
    ({ctx, page, errs} = await open(browser, base, opt, hash));
    check(errs.length === 0, 'no JavaScript errors' + (errs.length ? ': ' + errs[0] : ''));
    check(await page.evaluate(() => !document.getElementById('card').hidden && document.getElementById('q').value === 'baptist'), 'the link reopens the same search and church card');
    const cls = await page.evaluate(() => window.__cls);
    check(cls <= CLS_BUDGET, `layout shift ${cls.toFixed(3)} within ${CLS_BUDGET}`);
    await ctx.close();

    console.log(`${name}: a church card starts with what a visitor needs`);
    ({ctx, page, errs} = await open(browser, base, opt));
    await page.fill('#q', 'Rhenish'); await page.waitForTimeout(900);
    await page.evaluate(() => { const e = document.querySelector('#list .item, #list li, #list [data-i]'); e && e.click(); }); await page.waitForTimeout(900);
    const cc = await page.evaluate(() => { const ci = document.querySelector('#card .card-in'); if (!ci) return null; const k = [...ci.children], ix = q => k.findIndex(x => x.matches(q)), go = ci.querySelector('.go');
      return {h2: k.findIndex(x => x.querySelector(':scope > h2')), go: ix('.go'), big: ix('.big'), tags: ix('.tags'), text: go ? go.innerText : '', links: go ? [...go.querySelectorAll('a')].map(a => a.textContent.trim() + '|' + a.href) : []}; });
    check(cc && cc.h2 === 0 && cc.go === 1 && cc.go < cc.big && cc.big < cc.tags, 'order: name, then where/language/website, then figures, with tradition tags and the correction link lower down');
    check(cc && /Where 地點/.test(cc.text) && /Language 語言/.test(cc.text) && cc.links.some(l => /^Church website 教會網站.*\|https?:/.test(l)) && cc.links.some(l => /^Directions 路線.*google\.com\/maps/.test(l)), 'the first block gives the place, language, the church website and directions');
    check(errs.length === 0, 'no JavaScript errors' + (errs.length ? ': ' + errs[0] : ''));
    await ctx.close();

    console.log(`${name}: the legend and area card say what the colours mean`);
    ({ctx, page, errs} = await open(browser, base, opt));
    const txt = q => page.evaluate(q => { const e = document.querySelector(q); return e ? e.textContent : ''; }, q);
    const setSel = async (id, v) => { await page.evaluate(([id, v]) => { const e = document.querySelector(id); e.value = v; e.dispatchEvent(new Event('change', {bubbles: true})); }, [id, v]); await page.waitForTimeout(400); };
    check(/Darker = fewer churches per 10,000 residents/.test(await txt('#wlmean')) && /顏色越深，每萬名居民的教會越少/.test(await txt('#wlmean')), 'the legend opens with "Darker = fewer churches per 10,000 residents 顏色越深，每萬名居民的教會越少"');
    const zero = await page.evaluate(async () => { const [d, g] = await Promise.all(['data.json', 'dcca.json'].map(f => fetch(f).then(r => r.json()))); const rows = Array.isArray(d) ? d : (d.churches || d.rows || d.ch || Object.values(d).find(Array.isArray)); const have = new Set(rows.map(r => r.ca)); return g.features.filter(f => !have.has(f.properties.code)).length; });
    const zt = await txt('#wlst [data-st="zero"]');
    check(zero > 0 && new RegExp('No recorded church: ' + zero + ' areas').test(zt) && /零間已收錄教會/.test(zt), `the legend counts areas with no recorded church, matching the data (${zero})`);
    await setSel('#wm', 'pop21');
    check(/Darker = higher on this measure/.test(await txt('#wlmean')) && !(await txt('#wlst [data-st="zero"]')), 'a measure drawn the other way says darker is higher, without the no-church row');
    await setSel('#wm', 'ch_per10k');
    const pref = await page.evaluate(() => { const M = window.__maps.find(m => m._container.id === 'lmap'); let L0 = null; M.eachLayer(l => { if (!L0 && l.feature && l.feature.properties && l.feature.properties.code && l.getBounds) L0 = l; }); L0.fire('click', {latlng: L0.getBounds().getCenter()}); return new Promise(r => setTimeout(() => { const e = document.getElementById('pref'); r(e ? e.textContent : ''); }, 700)); });
    check(/This area 本區\s*[\d.]+/.test(pref) && /Hong Kong middle area 全港中位地區\s*[\d.]+/.test(pref) && /Year 年份\s*churches now, population 2021/.test(pref), 'an area card gives this area, the Hong Kong middle area and the year');
    console.log(`${name}: with a filter on, the legend says what the colours count`);
    const ends0 = await txt('#wlegend .wl-ends');
    check(!(await txt('#wlscope')), 'no such line when no filter is on');
    await page.fill('#q', '宣道會'); await page.keyboard.press('Enter'); await page.waitForTimeout(900);
    const s1 = await txt('#wlscope');
    check(/Colours count all 1,555 churches/.test(s1) && /顏色計算全部 1,555 間教會/.test(s1) && (await txt('#wlegend .wl-ends')) === ends0, 'after a search the colours still count all 1,555 churches, and the legend says so');
    await page.evaluate(() => document.getElementById('wlfilt').click()); await page.waitForTimeout(500);
    const s2 = await txt('#wlscope'), t2 = await txt('#wlegend .wl-t');
    check(/Colours count only the \d+ churches matching/.test(s2) && /Matching churches per 10,000/.test(t2) && /符合篩選的教會/.test(t2) && (await txt('#wlegend .wl-ends')) !== ends0, 'the switch recounts with matching churches only, and the legend title changes to say so');
    await page.evaluate(() => document.getElementById('wlfilt').click()); await page.waitForTimeout(400);
    await setSel('#wm', 'pop21');
    check(/Colours are not affected by your filters/.test(await txt('#wlscope')), 'a census measure says colours are not affected by filters');
    console.log(`${name}: "Export image" makes a picture that reads on its own`);
    await setSel('#wm', 'ch_per10k');
    const ex = await page.evaluate(async () => { const r = await window.HKexport(); const cx = r.canvas.getContext('2d'), d = cx.getImageData(0, 104, 1600, 704).data, seen = new Set(); for (let i = 0; i < d.length; i += 4 * 97) seen.add(d[i] + ',' + d[i + 1] + ',' + d[i + 2]);
      return {w: r.canvas.width, h: r.canvas.height, text: r.text, colours: seen.size, hash: location.hash, size: r.blob.size, btn: !!document.getElementById('hkexp')}; });
    check(ex.btn && ex.w === 1600 && ex.h === 900 && ex.size > 20000 && ex.colours > 8, `the button is there and the picture is 1600 x 900 with a drawn map (${ex.colours} colours sampled)`);
    check(/顯示 \d+ 間教會 Showing \d+ churches：.*宣道會/.test(ex.text) && /底色 Colour：每萬人教會數.*計算全部 1,555 間/.test(ex.text), 'its title names the filter and says the colours count all 1,555 churches');
    check(/顏色越深，每萬名居民的教會越少/.test(ex.text) && /資料截至 Data as of \d{4}-\d\d-\d\d/.test(ex.text) && /ODbL/.test(ex.text), 'it carries the legend meaning, the data date and the licence');
    check(ex.text.includes(base + '/' + ex.hash) && /^#v-/.test(ex.hash), 'it carries the link back to this view');
    check(errs.length === 0, 'no JavaScript errors' + (errs.length ? ': ' + errs[0] : ''));
    await ctx.close();
  }
  for (const [name, opt] of screens) {
    console.log(`${name}: dark mode`);
    const {ctx, page, errs} = await open(browser, base, {...opt, colorScheme: 'dark'});
    const bad = {}, add = o => Object.assign(bad, o);
    add(await page.evaluate(SCAN));
    try {
      for (const q of ['金', 'zzzzqq']) { await page.fill('#q', ''); await page.click('#q'); await page.keyboard.type(q, {delay: 30}); await page.waitForTimeout(500); add(await page.evaluate(SCAN)); }
      const sg = await page.evaluate(() => { const e = document.getElementById('sg9'); return !!e && !e.hidden; });
      if (!sg) errs.push('the search suggestions did not open');
      await page.fill('#q', ''); await page.keyboard.press('Escape'); await page.waitForTimeout(400);
      await page.click('#dotsnow'); await page.waitForTimeout(500);
      const n = await page.$$eval('#list > *', e => e.length);
      for (const i of [0, 5, 20, 30, 36, 60]) { if (i < n) { await page.evaluate(i => document.querySelectorAll('#list > *')[i].click(), i); await page.waitForTimeout(250); add(await page.evaluate(SCAN)); } }
      await page.click('#uxcmp'); await page.waitForTimeout(400); add(await page.evaluate(SCAN));
      for (const v of ['research', 'method']) { await page.click(`.views button[data-v="${v}"]`); await page.waitForTimeout(400); add(await page.evaluate(SCAN)); }
    } catch (e) { errs.push(String(e.message).split('\n')[0]); }
    const list = Object.entries(bad).map(([k, v]) => `${v.t} (${v.cr} to 1, ${k.split(' < ')[0]})`);
    check(errs.length === 0, 'no errors in dark mode' + (errs.length ? ': ' + errs[0] : ''));
    check(list.length === 0, 'all text can be read in dark mode' + (list.length ? ': ' + list.slice(0, 4).join('; ') : ''));
    await ctx.close();
  }
  await browser.close(); server.close();
  if (fails.length) { console.log(`\n${fails.length} check(s) failed:`); fails.forEach(f => console.log(' - ' + f)); process.exit(1); }
  console.log('\nAll page checks passed.');
})().catch(e => { console.error(e); process.exit(1); });
