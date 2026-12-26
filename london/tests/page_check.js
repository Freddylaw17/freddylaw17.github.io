/* Page check for the London map (added 9 Dec 2026).
   Opens the real page in a headless browser, on a phone and a desktop screen, and fails if:
   - the page throws a JavaScript error;
   - the markers or ward areas on the map do not match the data;
   - the markers are drawn more than once while the page starts (start-up speed);
   - the page jumps while loading (Cumulative Layout Shift above the budget);
   - an attendance estimate appears in the data or on a church card;
   - a ward card stops saying how many churches have no confirmed meeting place;
   - text cannot be read in dark mode (contrast under 3 to 1);
   - the main controls (tabs, search, church card, compare table) stop working.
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
  // count how many times the church markers are cleared and redrawn
  await page.route('**/vendor/leaflet-1.9.4.js', r => r.fulfill({contentType: 'application/javascript',
    body: fs.readFileSync(path.join(ROOT, 'vendor/leaflet-1.9.4.js'), 'utf8') +
      '\n;(function(){var c=L.LayerGroup.prototype.clearLayers;window.__clears=new Map();L.LayerGroup.prototype.clearLayers=function(){window.__clears.set(this,(window.__clears.get(this)||0)+1);return c.apply(this,arguments)}})();'}));
  await page.goto(base + '/' + (hash || ''), {waitUntil: 'load'});
  await page.waitForTimeout(7000);
  await cdp.send('Emulation.setCPUThrottlingRate', {rate: 1});   // full speed again for the control checks
  return {ctx, page, errs};
}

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

  const server = await serve(), base = 'http://127.0.0.1:' + server.address().port;
  const browser = await chromium.launch();
  const screens = [['phone', devices['Moto G4']], ['desktop', {viewport: {width: 1350, height: 940}}]];

  for (const [name, opt] of screens) {
    // 1. home view
    console.log(`${name}: home view`);
    let {ctx, page, errs} = await open(browser, base, opt);
    const s = await page.evaluate(() => {
      let markers = 0; mk.eachLayer(() => markers++);
      let wards = 0, coloured = 0; wLayer.eachLayer(l => { wards++; if (l.options.fillColor) coloured++; });
      return {markers, churches: DATA.length, top: TOP.length, wards, coloured, wardData: WG.features.length,
        redraws: window.__clears.get(mk) || 0, list: document.querySelectorAll('#list > *').length, cls: window.__cls,
        uxmain: document.getElementById('uxmain').children.length, boot: __boot};
    });
    check(errs.length === 0, 'no JavaScript errors' + (errs.length ? ': ' + errs[0] : ''));
    check(s.markers === s.top && s.top === s.churches, `one marker for each church (${s.markers} markers, ${s.churches} churches)`);
    check(s.wards === s.wardData && s.coloured === s.wards, `every ward is drawn and coloured (${s.coloured} of ${s.wardData})`);
    check(s.redraws === 1 && s.boot === false, `markers drawn once at start-up (drawn ${s.redraws} time(s))`);
    check(s.list > 0 && s.uxmain > 0, 'church list and main filters are filled');
    check(s.cls <= CLS_BUDGET, `layout shift ${s.cls.toFixed(3)} within ${CLS_BUDGET}`);

    // 2. controls
    console.log(`${name}: no attendance estimates`);
    const att = await page.evaluate(() => { const none = TOP.find(d => !d.att), rep = TOP.find(d => d.att);
      const card = d => { select(d.n); return document.getElementById('card').innerText; };
      return {notRep: Object.values(AT).filter(a => a.t !== 'Reported').length, n: Object.keys(AT).length, none: card(none), rep: card(rep),
        opts: FILTERS.filter(f => f.g === 'Sunday attendance').flatMap(f => f.order).join('|'), main: document.getElementById('uxmain').innerText}; });
    const EST = /estimat|likely range|rough|about \d/i, line = t => (t.match(/Sunday attendance:[^\n]*\n?[^\n]*/i) || [''])[0];
    check(att.notRep === 0 && att.n > 0, `the data holds published figures only (${att.n})`);
    check(/not published/i.test(line(att.none)) && !EST.test(line(att.none)), 'a church with no published figure shows "not published" and no estimate');
    check(/Reported/i.test(line(att.rep)) && !EST.test(line(att.rep)), 'a church with a published figure shows it as reported');
    check(!EST.test(att.opts) && /Income/i.test(att.main) && !/Attendance/i.test(att.main), 'filters offer no estimated sizes; the main row shows income');
    await page.evaluate(() => { const c = document.querySelector('#card .cx, #card [aria-label="Close"]'); c && c.click(); });

    console.log(`${name}: a church card starts with what a visitor needs`);
    const cardOf = async pick => { await page.evaluate(pick); await page.waitForTimeout(700);
      return page.evaluate(() => { const ci = document.querySelector('#card .card-in'), k = [...ci.children], ix = q => k.findIndex(x => x.matches(q)), go = ci.querySelector('.uxgo');
        return {go: ix('.uxgo'), att: ix('.att'), big: ix('.big'), money: k.findIndex(x => x.matches('details') && /^Money/.test(x.querySelector('summary').textContent)), text: go ? go.innerText : '', links: go ? [...go.querySelectorAll('a')].map(a => a.textContent.trim() + '|' + a.href) : [], attH: (ci.querySelector('.att') || {offsetHeight: 0}).offsetHeight}; }); };
    const cA = await cardOf(() => select(TOP.find(d => !d.att && d.website && d.services && /^Worship place/.test(d.ps)).n));
    check(cA.go === 1 && cA.go < cA.att && cA.att < cA.big && cA.big < cA.money, 'order: name, then where/when/website, then attendance, with money near the end');
    check(/Where/.test(cA.text) && /Sunday/.test(cA.text) && cA.links.some(l => /^Church website/.test(l)) && cA.links.some(l => /^Directions.*google\.com\/maps/.test(l)), 'the first block gives the place, Sunday times, the church website and directions');
    check(cA.attH > 0 && cA.attH < 90, `"attendance not published" is a short line, not a large block (${cA.attH}px)`);
    const cB = await cardOf(() => select(TOP.find(d => /^Not confirmed/.test(d.ps)).n));
    check(/Meeting place not confirmed/.test(cB.text) && !cB.links.some(l => /^Directions/.test(l)), 'a church with no confirmed meeting place says so and offers no directions');
    await page.evaluate(() => { const c = document.querySelector('#card .cx, #card [aria-label="Close"]'); c && c.click(); });

    console.log(`${name}: "Show them" shows every nearby church`);
    await page.evaluate(() => { S.f = {rk: 'Top 100'}; update(); select(DATA.find(d => /^Southwark Cathedral/.test(d.name)).n); }); await page.waitForTimeout(800);
    const nearN = await page.evaluate(() => { const a = document.querySelector('#card [data-near]'); const n = +(a.closest('.uxnear').innerText.match(/(\d+) other church/) || [])[1]; a.click(); return n; });
    await page.waitForTimeout(900);
    const nearS = await page.evaluate(() => ({list: document.querySelectorAll('#list .item').length, chips: document.getElementById('chips').innerText, toast: (document.querySelector('.xtoast') || {}).innerText || ''}));
    check(nearN > 0 && nearS.list === nearN + 1, `with another filter on, the list still holds the church and all ${nearN} nearby ones (${nearS.list})`);
    check(/Within 500 m of/.test(nearS.chips) && !/Rank/.test(nearS.chips) && /filters were cleared/.test(nearS.toast), 'the other filter is cleared and a message says so');
    await page.evaluate(() => { S.near = null; S.f = {}; update(); const c = document.querySelector('#card .cx, #card [aria-label="Close"]'); c && c.click(); });

    console.log(`${name}: with a filter on, the legend says what the colours count`);
    const sc = await page.evaluate(async () => { const g = () => (document.getElementById('uxscope') || {}).textContent || '', w = () => new Promise(f => setTimeout(f, 250)), col = () => JSON.stringify(WD.slice(0, 40).map(wcol)); const r = {none: g(), c0: col()};
      S.f = {lang: 'Cantonese'}; update(); await w(); r.idx = g(); r.n = S.rows.length; r.c1 = col(); S.wm = 'chr'; update(); await w(); r.chr = g(); S.f = {}; S.wm = 'idx'; update(); await w(); r.after = g(); return r; });
    check(sc.none === '' && sc.after === '', 'no such line when no filter is on');
    check(sc.n > 0 && sc.n < 5090 && new RegExp('still use all 5,090 churches, not only the ' + sc.n + ' in your list').test(sc.idx), `with Language: Cantonese the legend says colours still use all 5,090 churches, not the ${sc.n} listed`);
    check(sc.c0 === sc.c1, 'and the ward colours really are unchanged by the filter');
    check(/not affected by your filters/.test(sc.chr), 'a census measure says colours are not affected by filters');

    console.log(`${name}: "Export image" makes a picture that reads on its own`);
    const ex = await page.evaluate(async () => { S.f = {lang: 'Cantonese'}; update(); wardCard(WD.find(x => x.n === 'Old Kent Road').c); await new Promise(f => setTimeout(f, 500));
      const r = await window.LDexport(); const cx = r.canvas.getContext('2d'), d = cx.getImageData(0, 104, 1600, 704).data, seen = new Set(); for (let i = 0; i < d.length; i += 4 * 97) seen.add(d[i] + ',' + d[i + 1] + ',' + d[i + 2]);
      const o = {w: r.canvas.width, h: r.canvas.height, text: r.text, colours: seen.size, n: S.rows.length, hash: location.hash, size: r.blob.size, btn: !!document.getElementById('ux12exp'), theme: document.documentElement.dataset.theme || ''};
      S.f = {}; S.wsel = null; update(); const c = document.querySelector('#card .cx, #card [aria-label="Close"]'); c && c.click(); return o; });
    check(ex.btn && ex.w === 1600 && ex.h === 900 && ex.size > 20000 && ex.colours > 8, `the button is there and the picture is 1600 x 900 with a drawn map (${ex.colours} colours sampled)`);
    check(/^Old Kent Road, Southwark ｜ Showing \d+ churches: .*Cantonese ｜ Colour: Church Presence Gap Index.*\(all 5,090 churches\)/.test(ex.text), 'its title names the area, the filter, and that the colours count all 5,090 churches');
    check(/Darker areas have a higher/.test(ex.text) && /Data updated \d+ \w+ \d{4}/.test(ex.text) && /ODbL/.test(ex.text), 'it carries the legend meaning, the data date and the licence');
    check(ex.text.includes(base + '/' + ex.hash) && /^#v-/.test(ex.hash), 'it carries the link back to this view');

    console.log(`${name}: the legend says what dark means`);
    const lg = await page.evaluate(async () => { const r = {}; for (const k of ['chr', 'idx']) { S.wm = k; update(); await new Promise(f => setTimeout(f, 150)); r[k] = (document.getElementById('uxmean') || {}).textContent || ''; } return r; });
    check(/Darker areas have a higher Church Presence Gap Index/.test(lg.idx), 'the index legend opens with "Darker areas have a higher Church Presence Gap Index"');
    check(/Darker areas are lower on this measure/.test(lg.chr), 'a measure drawn the other way round says darker is lower');

    console.log(`${name}: unconfirmed churches are shown`);
    const settle = async f => { await page.evaluate(f); await page.waitForTimeout(700);
      return page.evaluate(() => { const t = q => { const e = document.querySelector(q); return e && e.getBoundingClientRect().height > 0 ? e.innerText : ''; }; return {unc: t('#card .wunc'), ref: t('#card .wref')}; }); };
    const uw = await page.evaluate(() => { const w = WD.filter(x => x.ch - x.chc > x.chc).sort((a, b) => b.ch - a.ch)[0]; return {n: w.ch - w.chc, sum: WD.reduce((t, x) => t + x.ch - x.chc, 0)}; });
    const c1 = await settle(() => wardCard(WD.filter(x => x.ch - x.chc > x.chc).sort((a, b) => b.ch - a.ch)[0].c));
    const c2 = await settle(() => wardCard(WD.find(x => x.ch === x.chc && x.chc > 0).c));
    const unc = {n: uw.n, sum: uw.sum, more: c1.unc, none: c2.unc};
    check(/this ward .+ · middle ward in London .+/.test(c1.ref) && /this ward/.test(c2.ref), 'a ward card gives this ward\'s value beside the London middle value, after the page has settled');
    check(new RegExp(unc.n + ' more churches are registered in this ward').test(unc.more) && /more than the confirmed ones/.test(unc.more), `a ward card says how many churches have no confirmed place (${unc.n})`);
    check(!/registered in this ward/.test(unc.none), 'a ward where every church is confirmed has no such note');
    await page.evaluate(() => { const c = document.querySelector('#card .cx, #card [aria-label="Close"]'); c && c.click(); });

    console.log(`${name}: controls`);
    const row = await page.evaluate(() => { const d = TOP.find(x => x.rank && x.spend3 != null); const e = document.querySelector(`#list .item[data-n="${d.n}"]`) || document.querySelector('#list .item');
      return {rk: e.querySelector('.rk').innerText, mn: e.querySelector('.mn').innerText, key: (document.getElementById('listkey') || {}).innerText || ''}; });
    check(/rank/i.test(row.rk) && /avg spend\/yr/i.test(row.mn) && /not income or attendance/i.test(row.key), `a list row labels its rank and its £ figure (${row.rk.replace(/\s+/g, ' ')}; ${row.mn.replace(/\s+/g, ' ')})`);

    await page.evaluate(() => { window.__copied = null; navigator.clipboard.writeText = t => { window.__copied = t; return Promise.resolve(); }; });
    await page.click('#uxcopy'); await page.waitForTimeout(400);
    const copied = await page.evaluate(() => window.__copied);
    check(typeof copied === 'string' && copied.startsWith(base + '/') && copied === await page.evaluate(() => location.href), `Copy link copies this page's own address (${String(copied).slice(0, 60)})`);

    const panel = async k => { await page.click(`.uxtab[data-p="${k}"]`); return page.$eval('#shell', e => e.dataset.ldp); };
    check(await panel('w') === 'w' && await panel('x') === 'x' && await panel('c') === 'c', 'Churches / Wards / Layers tabs switch the panel');
    await page.click('#vTable'); await page.waitForTimeout(400);
    const tv = await page.$eval('#shell', e => e.dataset.view);
    await page.click('#vMap'); await page.waitForTimeout(300);
    check(tv === 'table' && await page.$eval('#shell', e => e.dataset.view) === 'map', 'Compare table opens and the map comes back');
    await page.fill('#q', 'baptist'); await page.waitForTimeout(800);
    const found = await page.evaluate(() => S.rows.length);
    check(found > 0 && found < s.churches, `search narrows the list (${found} for "baptist")`);
    await page.fill('#q', ''); await page.waitForTimeout(600);
    await page.evaluate(() => select(TOP[0].n)); await page.waitForTimeout(500);
    check(await page.evaluate(() => !document.getElementById('card').hidden && document.querySelector('#card h2').textContent === TOP[0].name), 'a church card opens with the church name');
    check(errs.length === 0, 'no JavaScript errors after using the controls' + (errs.length ? ': ' + errs[0] : ''));
    const churchN = await page.evaluate(() => TOP[0].n), wardC = await page.evaluate(() => WG.features[0].properties.ward24_code);
    await ctx.close();

    // 3. direct links
    for (const [label, hash, test] of [
      ['church link', '#c' + encodeURIComponent(churchN), () => !document.getElementById('card').hidden && S.sel === TOP[0].n],
      ['ward link', '#w' + wardC, () => !document.getElementById('card').hidden && S.wsel === WG.features[0].properties.ward24_code]]) {
      console.log(`${name}: ${label}`);
      ({ctx, page, errs} = await open(browser, base, opt, hash));
      check(errs.length === 0, 'no JavaScript errors' + (errs.length ? ': ' + errs[0] : ''));
      check(await page.evaluate(test), 'the card for the linked item is open');
      const cls = await page.evaluate(() => window.__cls);
      check(cls <= CLS_BUDGET, `layout shift ${cls.toFixed(3)} within ${CLS_BUDGET}`);
      await ctx.close();
    }
  }
  for (const [name, opt] of screens) {
    console.log(`${name}: dark mode`);
    const {ctx, page, errs} = await open(browser, base, {...opt, colorScheme: 'dark'});
    const bad = {}, add = o => Object.assign(bad, o);
    add(await page.evaluate(SCAN));
    try {
      for (const q of ['st mary', 'zzzzqq']) { await page.fill('#q', ''); await page.click('#q'); await page.keyboard.type(q, {delay: 30}); await page.waitForTimeout(500); add(await page.evaluate(SCAN)); }
      const sg = await page.evaluate(() => { const e = document.getElementById('sg9'); return !!e && !e.hidden; });
      if (!sg) errs.push('the search suggestions did not open');
      await page.fill('#q', ''); await page.keyboard.press('Escape'); await page.waitForTimeout(400);
      for (const f of [() => select(TOP[0].n), () => select(TOP.find(d => d.att).n), () => select(TOP.find(d => !d.att).n), () => wardCard(WD.filter(x => x.ch - x.chc > x.chc)[0].c)]) { await page.evaluate(f); await page.waitForTimeout(400); add(await page.evaluate(SCAN)); }
      for (const v of ['#vFind', '#vTable', '#vAbout']) { await page.click(v); await page.waitForTimeout(500); add(await page.evaluate(SCAN)); }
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
