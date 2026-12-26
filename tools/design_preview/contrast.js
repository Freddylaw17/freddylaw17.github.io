// Contrast report: every text element axe-core can measure, on a list of pages, in light and dark colour schemes.
// usage: AXE_PATH=<axe.min.js> node contrast.js <base url> <file with one path per line> <out.json>
// For each page and scheme: how many text elements pass WCAG 1.4.3 (4.5:1, or 3:1 for large text), how many fail,
// how many axe could not measure (text over pictures or gradients), and the lowest measured ratio.
// Also lists every distinct colour pair seen, with its lowest ratio and where it was found.
const { chromium } = require('playwright'); const fs = require('fs');
const axe = fs.readFileSync(process.env.AXE_PATH, 'utf8');
const [base, list, out] = process.argv.slice(2);
const paths = fs.readFileSync(list, 'utf8').trim().split('\n');
(async () => {
  const b = await chromium.launch(); const rows = []; const pairs = {};
  for (const scheme of ['light', 'dark']) for (const [w, h] of [[390, 844], [1440, 900]]) {
    const c = await b.newContext({ viewport: { width: w, height: h }, colorScheme: scheme }); const p = await c.newPage();
    await p.route(/googletagmanager|cloudflareinsights/, r => r.abort());
    for (const u of paths) {
      await p.goto(base + u, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready); await p.evaluate(axe);
      const r = await p.evaluate(() => axe.run(document, { runOnly: ['color-contrast'], resultTypes: ['passes', 'violations', 'incomplete'] }));
      const take = (set, kind) => set.flatMap(x => x.nodes).map(n => { const d = (n.any[0] || {}).data || {}; return { kind, fg: d.fgColor, bg: d.bgColor, ratio: d.contrastRatio, need: d.expectedContrastRatio, sel: n.target.join(' '), size: d.fontSize, why: d.messageKey }; });
      const all = [...take(r.passes, 'pass'), ...take(r.violations, 'fail'), ...take(r.incomplete, 'unmeasured')];
      const meas = all.filter(x => x.ratio);
      rows.push({ path: u, scheme, width: w, pass: all.filter(x => x.kind === 'pass').length, fail: all.filter(x => x.kind === 'fail').length,
        unmeasured: all.filter(x => x.kind === 'unmeasured').length, lowest: meas.length ? Math.min(...meas.map(x => x.ratio)) : null,
        fails: all.filter(x => x.kind === 'fail').slice(0, 5), unmeasuredWhy: [...new Set(all.filter(x => x.kind === 'unmeasured').map(x => x.why))] });
      for (const x of meas) { const k = scheme + ' ' + x.fg + ' on ' + x.bg; const q = pairs[k] || (pairs[k] = { scheme, fg: x.fg, bg: x.bg, ratio: x.ratio, need: 0, count: 0, example: u + ' ' + x.sel });
        q.count++; q.need = Math.max(q.need, parseFloat(x.need) || 0); }
    }
    await c.close();
  }
  await b.close();
  fs.writeFileSync(out, JSON.stringify({ rows, pairs: Object.values(pairs).sort((a, b) => a.ratio - b.ratio) }, null, 1));
  const t = rows.reduce((a, r) => (a.pass += r.pass, a.fail += r.fail, a.unmeasured += r.unmeasured, a), { pass: 0, fail: 0, unmeasured: 0 });
  console.log('page views', rows.length, t, 'lowest', Math.min(...rows.filter(r => r.lowest).map(r => r.lowest)));
})();
