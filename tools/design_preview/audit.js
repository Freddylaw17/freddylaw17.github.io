// Baseline audit of rendered pages: axe (WCAG A/AA), text contrast from computed styles, type/colour/spacing inventory, layout widths.
// usage: [OUT_DIR=<dir>] [AXE_PATH=<axe.min.js>] node audit.js <label> <url> [more urls]
// Needs playwright and axe-core (npm): add the folder that holds axe-core to NODE_PATH, keeping what NODE_PATH already has.
// Writes audit-<label>.json to OUT_DIR.
const { chromium } = require('playwright');
const fs = require('fs');
const AXE = fs.readFileSync(process.env.AXE_PATH || require.resolve('axe-core/axe.min.js'), 'utf8');
const OUT_DIR = process.env.OUT_DIR || '.';
(async () => {
  const [label, ...urls] = process.argv.slice(2);
  const browser = await chromium.launch();
  const out = [];
  for (const url of urls) {
    for (const scheme of ['light', 'dark']) {
      for (const [w, h, mobile] of [[390, 844, true], [1440, 900, false]]) {
        const ctx = await browser.newContext({ viewport: { width: w, height: h }, isMobile: mobile, hasTouch: mobile, colorScheme: scheme });
        await ctx.route('**/*', r => /googletagmanager|cloudflareinsights/.test(r.request().url()) ? r.abort() : r.continue());
        const page = await ctx.newPage();
        await page.goto(url, { waitUntil: 'load', timeout: 60000 });
        await page.waitForTimeout(1200);
        await page.addScriptTag({ content: AXE });
        const axe = await page.evaluate(async () => {
          const r = await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] } });
          return r.violations.map(v => ({ id: v.id, impact: v.impact, n: v.nodes.length, ex: v.nodes[0].html.slice(0, 120) }));
        });
        const inv = await page.evaluate(() => {
          const lum = c => { const a = c.map(v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4) }); return .2126 * a[0] + .7152 * a[1] + .0722 * a[2] };
          const parse = s => { const m = s.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(',').map(x => parseFloat(x)); return { rgb: p.slice(0, 3), a: p.length > 3 ? p[3] : 1 } };
          const bgOf = el => { let e = el; while (e) { const c = parse(getComputedStyle(e).backgroundColor); if (c && c.a > 0.99) return c.rgb; if (getComputedStyle(e).backgroundImage !== 'none') return null; e = e.parentElement } return [255, 255, 255] };
          const hex = c => '#' + c.map(v => Math.round(v).toString(16).padStart(2, '0')).join('').toUpperCase();
          const sizes = {}, fams = {}, cols = {}, bgs = {}, radii = {}, low = [];
          const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
          let n, textNodes = 0;
          while ((n = walker.nextNode())) {
            const t = n.nodeValue.trim(); if (!t) continue;
            const el = n.parentElement; const cs = getComputedStyle(el);
            if (cs.display === 'none' || cs.visibility === 'hidden') continue;
            const r = el.getBoundingClientRect(); if (r.width === 0 || r.height === 0) continue;
            if (el.closest('svg')) continue;
            textNodes++;
            const fs = parseFloat(cs.fontSize), fw = parseInt(cs.fontWeight), key = `${fs}/${parseFloat(cs.lineHeight) || cs.lineHeight} ${fw} ${cs.fontFamily.split(',')[0].replace(/"/g, '')}`;
            sizes[key] = (sizes[key] || 0) + t.length;
            const fg = parse(cs.color), bg = bgOf(el);
            if (fg) cols[hex(fg.rgb)] = (cols[hex(fg.rgb)] || 0) + t.length;
            if (fg && bg) {
              const L1 = lum(fg.rgb), L2 = lum(bg), ratio = (Math.max(L1, L2) + .05) / (Math.min(L1, L2) + .05);
              const large = fs >= 24 || (fs >= 18.66 && fw >= 700), need = large ? 3 : 4.5;
              if (ratio < need) low.push({ t: t.slice(0, 40), fg: hex(fg.rgb), bg: hex(bg), ratio: +ratio.toFixed(2), fs, fw });
            }
          }
          for (const el of document.querySelectorAll('body *')) { const cs = getComputedStyle(el); const b = parse(cs.backgroundColor); if (b && b.a > 0.99) { const r = el.getBoundingClientRect(); bgs[hex(b.rgb)] = (bgs[hex(b.rgb)] || 0) + Math.round(r.width * r.height) } if (cs.borderTopLeftRadius !== '0px') radii[cs.borderTopLeftRadius] = (radii[cs.borderTopLeftRadius] || 0) + 1 }
          const top = (o, k = 12) => Object.entries(o).sort((a, b) => b[1] - a[1]).slice(0, k).map(([a, b]) => a + ' ×' + b);
          const main = document.querySelector('main'); const mr = main ? main.getBoundingClientRect() : null;
          return { textNodes, typeStyles: Object.keys(sizes).length, topType: top(sizes, 14), colours: top(cols, 10), bgs: top(bgs, 8), radii: top(radii, 6), low: low.slice(0, 12), lowCount: low.length, mainWidth: mr ? Math.round(mr.width) : null, sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight, dom: document.querySelectorAll('*').length };
        });
        out.push({ url, scheme, w, axe, inv });
        await ctx.close();
      }
    }
  }
  await browser.close();
  fs.writeFileSync(`${OUT_DIR}/audit-${label}.json`, JSON.stringify(out, null, 1));
  for (const o of out) {
    console.log(`\n== ${o.url} | ${o.scheme} | ${o.w}px | main ${o.inv.mainWidth}px | page ${o.inv.sw}×${o.inv.sh} | DOM ${o.inv.dom} | text nodes ${o.inv.textNodes} | distinct type styles ${o.inv.typeStyles}`);
    console.log('   axe:', o.axe.length ? JSON.stringify(o.axe) : 'no violations');
    console.log('   contrast below AA:', o.inv.lowCount, JSON.stringify(o.inv.low.slice(0, 5)));
    if (o.scheme === 'light') { console.log('   type:', o.inv.topType.join(' | ')); console.log('   text colours:', o.inv.colours.join(' | ')); console.log('   backgrounds by area:', o.inv.bgs.join(' | ')); console.log('   radii:', o.inv.radii.join(' | ')) }
  }
})();
