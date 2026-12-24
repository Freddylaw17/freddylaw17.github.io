// Checks churchmaps.org/ukevents/ (UK Christian events list). Run: node tests/ukevents_check.js
// 1. Data and pages: every event valid, pages generated, no private phone numbers or e-mails, unlisted (noindex,
//    not in sitemap.xml or llms.txt), schema.org Event markup only for dates that are not estimates, with the
//    fields Google requires.
// 2. Submission screening: tests/fixtures/ukevents_submissions.csv holds 1 good row and 11 bad ones (phone number,
//    e-mail, HTML, bad date, end before start, no link, outside the UK, too long, duplicate, bad link, unknown
//    status); the build must publish exactly the good one. A sheet that suddenly loses most rows must stop the build.
// 3. Browser: at 360 and 390 px (phones) and 1280 px nothing is wider than the screen, the filters work and keep
//    their state in the address, and axe-core finds no serious or critical accessibility problems.
// Set SKIP_BROWSER=1 to run only parts 1 and 2 (used by the nightly sync).
const fs = require('fs'), path = require('path'), cp = require('child_process'), os = require('os');
const R = path.join(__dirname, '..'), U = path.join(R, 'ukevents');
let fails = 0;
const bad = (w, m) => { fails++; console.log('FAIL ' + w + ': ' + m); };
const rd = f => fs.readFileSync(f, 'utf8');

// ---------- 1. data and pages
const data = JSON.parse(rd(path.join(U, 'data/events.json')));
const evs = data.events;
// Location (Freddy 23 Dec: "Event needs location showing"): every event has a place; pinned ones sit inside the UK.
for (const e of evs) {
  const g = e.place || {};
  if (!['one', 'area', 'many', 'tbc'].includes(g.kind)) bad('place ' + e.slug, 'no place kind');
  else if ((g.kind === 'one' || g.kind === 'area') && !(g.lat > 49.8 && g.lat < 60.9 && g.lon > -8.7 && g.lon < 1.8)) bad('place ' + e.slug, 'pin outside the UK: ' + g.lat + ',' + g.lon);
}
const pinned = evs.filter(e => e.place && e.place.lat != null);
if (evs.length < 50) bad('events.json', 'only ' + evs.length + ' events');
const ESTIMATE = 'Estimate from past pattern';
const pages = [path.join(U, 'index.html'), path.join(U, 'about/index.html')];
for (const e of evs) {
  const f = path.join(U, 'event', e.slug, 'index.html');
  if (!fs.existsSync(f)) { bad(e.slug, 'no event page'); continue; }
  pages.push(f);
  if (!/^\d{4}-\d\d-\d\d$/.test(e.start) || e.end < e.start) bad(e.slug, 'bad dates');
  if (!/^https?:\/\//.test(e.link)) bad(e.slug, 'no link');
  const h = rd(f), ld = [...h.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)];
  if (e.status === ESTIMATE && ld.length) bad(e.slug, 'estimated date must not carry Event markup');
  if (e.status !== ESTIMATE) {
    if (ld.length !== 1) { bad(e.slug, 'missing Event markup'); continue; }
    const j = JSON.parse(ld[0][1]);
    for (const k of ['name', 'startDate', 'endDate', 'location', 'eventStatus', 'organizer'])
      if (!j[k]) bad(e.slug, 'Event markup lacks ' + k);
    if (j['@type'] !== 'Event' || !j.location.name || !j.location.address) bad(e.slug, 'Event markup location incomplete');
    if (j.startDate !== e.start) bad(e.slug, 'markup date differs from data');
  }
}
const dirs = fs.readdirSync(path.join(U, 'event'));
if (dirs.length !== evs.length) bad('event/', dirs.length + ' folders for ' + evs.length + ' events');
const MOBILE = /(?<!\d)(?:\+44\s?7|\(?07)\d{3}\)?[\s-]?\d{3}[\s-]?\d{3}(?!\d)/, MAIL = /[\w.+-]+@(?!example)[\w-]+\.[a-z]{2,}/i;
for (const f of pages.concat([path.join(U, 'data/events.json'), path.join(U, 'data/events.csv'), path.join(U, 'data/source.csv'), path.join(U, 'data/report.json')])) {
  const h = rd(f), w = path.relative(R, f);
  if (MOBILE.test(h)) bad(w, 'mobile number ' + h.match(MOBILE)[0]);
  if (MAIL.test(h.replace(/https?:\/\/\S+/g, ''))) bad(w, 'e-mail address ' + h.match(MAIL)[0]);
  if (/claude\.ai/.test(h)) bad(w, 'claude.ai link');
  if (/[,;]\s*check\)|\((?:CCNI|OSCR)/.test(h)) bad(w, 'research note left in public text');
  if (/[(,;]\s*check\)|CCNI|OSCR, check/.test(h)) bad(w, 'research note left in public text: ' + h.match(/.{0,40}(?:check\)|CCNI).{0,10}/)[0]);
  if (f.endsWith('.html') && !/<meta name="robots" content="noindex">/.test(h)) bad(w, 'must be noindex while unlisted');
}
for (const f of ['sitemap.xml', 'llms.txt']) if (fs.existsSync(path.join(R, f)) && /ukevents/.test(rd(path.join(R, f)))) bad(f, 'lists ukevents while it is unlisted');
if (/ukevents/.test(rd(path.join(R, 'index.html')))) bad('index.html', 'home page links ukevents while it is unlisted');

// ---------- 2. submission screening
const run = (args, env) => cp.spawnSync('python3', [path.join(R, 'tools/ukevents_build.py'), ...args], { encoding: 'utf8', env: { ...process.env, ...env } });
const fx = run(['--check-only', '--today', '2026-12-23', '--csv', path.join(__dirname, 'fixtures/ukevents_submissions.csv')]);
if (fx.status !== 0) bad('screening', fx.stderr);
else {
  const rep = JSON.parse(fx.stdout);
  if (rep.published !== 1 || rep.rejected.length !== 11) bad('screening', `published ${rep.published}, rejected ${rep.rejected.length} (want 1 and 11)`);
}
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'ukev-'));
fs.mkdirSync(path.join(tmp, 'data'));
fs.copyFileSync(path.join(U, 'data/events.json'), path.join(tmp, 'data/events.json'));
fs.copyFileSync(path.join(U, 'config.json'), path.join(tmp, 'config.json'));
const g = run(['--today', '2026-12-23', '--csv', path.join(__dirname, 'fixtures/ukevents_submissions.csv')], { UKEVENTS_OUT: tmp });
if (g.status === 0 || !/sheet looks broken/.test(g.stderr)) bad('guard', 'a sheet that lost most rows was published');
fs.rmSync(tmp, { recursive: true, force: true });

// ---------- 3. browser
(async () => {
  if (process.env.SKIP_BROWSER) return done();
  let chromium; try { ({ chromium } = require('playwright')); } catch (e) { bad('browser', 'playwright missing'); return done(); }
  let axe = null; try { axe = rd(require.resolve('axe-core/axe.min.js')); } catch (e) { console.log('note: axe-core not installed, accessibility scan skipped'); }
  const http = require('http');
  const srv = http.createServer((q, s) => {
    let p = decodeURIComponent(q.url.split(/[?#]/)[0]); if (p.endsWith('/')) p += 'index.html';
    const f = path.join(R, p); if (!f.startsWith(R) || !fs.existsSync(f)) { s.writeHead(404); return s.end(); }
    s.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.js') ? 'text/javascript' : f.endsWith('.css') ? 'text/css' : f.endsWith('.png') ? 'image/png' : 'text/plain' }); s.end(fs.readFileSync(f));
  }).listen(0);
  const base = 'http://localhost:' + srv.address().port;
  const b = await chromium.launch();
  const urls = ['/ukevents/', '/ukevents/about/', '/ukevents/event/' + evs[0].slug + '/', '/ukevents/event/' + evs.find(e => e.status === ESTIMATE).slug + '/'];
  for (const w of [360, 390, 1280]) {
    const p = await b.newPage({ viewport: { width: w, height: 800 } });
    await p.route(/googletagmanager|arcgisonline|tile/, r => r.abort());
    const errs = []; p.on('pageerror', e => errs.push(e.message));
    for (const u of urls) {
      await p.goto(base + u);
      const sw = await p.evaluate(() => document.documentElement.scrollWidth);
      if (sw > w) bad(u + ' @' + w, 'page is ' + sw + ' px wide');
      if (axe && w !== 1280) {
        await p.addScriptTag({ content: axe });
        const v = await p.evaluate(async () => (await axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa', 'best-practice'] })).violations
          .filter(x => x.impact === 'serious' || x.impact === 'critical').map(x => x.id + ' (' + x.nodes.length + ')'));
        if (v.length) bad(u + ' @' + w, 'axe: ' + v.join(', '));
      }
    }
    // filters
    await p.goto(base + '/ukevents/');
    const total = evs.length;
    if (!(await p.textContent('#count')).includes(String(total))) bad('filters @' + w, 'count does not show all ' + total);
    if (!(await p.$eval('#more', d => d.open))) bad('filters @' + w, 'filter panel should start open (Freddy 23 Dec)');
    if (!(await p.$$eval('.ev .org', l => l.length === l.filter(x => x.textContent.trim().length > 12).length && l.length))) bad('cards @' + w, 'every card must name its organiser');
    const wantN = evs.filter(e => e.remark).length;
    const gotN = await p.$$eval('.ev .note', l => l.filter(x => x.textContent.trim().length > 12).length);
    if (!wantN || gotN !== wantN) bad('cards @' + w, `remarks: ${gotN} cards show a note, want ${wantN} (Freddy 24 Dec)`);
    await p.selectOption('#f-m', '2027-07'); await p.check('#f-free');
    const want = evs.filter(e => e.start.slice(0, 7) <= '2027-07' && e.end.slice(0, 7) >= '2027-07' && e.free).length;
    const shown = await p.$$eval('.ev', l => l.filter(x => !x.hidden && x.offsetParent !== null).length);
    if (shown !== want) bad('filters @' + w, `July + free shows ${shown}, want ${want}`);
    if (!/m=2027-07/.test(p.url()) || !/free=1/.test(p.url())) bad('filters @' + w, 'state not kept in the address');
    const org = evs[0].organiser, wantO = evs.filter(e => e.organiser === org).length;
    await p.goto(base + '/ukevents/#o=' + encodeURIComponent(org)); await p.reload();
    const so = await p.$$eval('.ev', l => l.filter(x => !x.hidden && x.offsetParent !== null).length);
    if (so !== wantO) bad('filters @' + w, `organiser filter shows ${so}, want ${wantO}`);
    await p.goto(base + '/ukevents/#n=Scotland&s=open'); await p.reload();
    const sc = await p.$$eval('.ev', l => l.filter(x => !x.hidden && x.offsetParent !== null).length);
    const wantSc = evs.filter(e => /Scotland|^UK|Great Britain/.test(e.nation)).length;
    if (sc !== wantSc) bad('filters @' + w, `Scotland shows ${sc}, want ${wantSc}`);
    // location: card line, map view, event-page map
    await p.goto(base + '/ukevents/'); await p.reload();
    if (!(await p.$$eval('.ev', l => l.every(x => x.querySelector('.where')))) ) bad('location @' + w, 'every card must show a location line');
    await p.click('#v-map'); await p.waitForSelector('#map .leaflet-interactive', { timeout: 10000 }).catch(() => {});
    const places = new Set(pinned.map(e => e.place.lat + ',' + e.place.lon)).size;
    const mk = await p.$$eval('#map .leaflet-interactive', l => l.length);
    if (mk !== places) bad('map @' + w, `map shows ${mk} pins, want ${places} places`);
    if (!/v=map/.test(p.url())) bad('map @' + w, 'map view not kept in the address');
    const one = evs.find(e => e.place.kind === 'one');
    await p.goto(base + '/ukevents/event/' + one.slug + '/'); await p.waitForSelector('.evmap .leaflet-interactive', { timeout: 10000 }).catch(() => {});
    if (!(await p.$('.evmap .leaflet-interactive'))) bad('event map @' + w, one.slug + ' has no pin');
    if (!(await p.$('a[href*="google.com/maps"]'))) bad('event map @' + w, one.slug + ' has no Google Maps link');
    const many = evs.find(e => e.place.kind === 'many');
    if (many) { await p.goto(base + '/ukevents/event/' + many.slug + '/'); if (!(await p.$('.nopin'))) bad('event map @' + w, many.slug + ' should explain why there is no pin'); }
    if (errs.length) bad('errors @' + w, errs.slice(0, 3).join(' | '));
    await p.close();
  }
  await b.close(); srv.close(); done();
})();
function done() { console.log(fails ? fails + ' problem(s)' : 'ukevents: all checks passed (' + evs.length + ' events, ' + pages.length + ' pages)'); process.exit(fails ? 1 : 0); }
