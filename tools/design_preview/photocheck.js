// Contrast of text that lies over a photograph, measured on the pixels actually behind it.
// A computed-style check cannot do this: the background of such text is a picture plus an overlay, not one colour.
//
// usage: node photocheck.js <url> [css selector ...]      (default: the hero heading, its lead paragraph, photo credits)
// For each window size the page is drawn twice: once as it is (to read where each line of text sits and its colour)
// and once with that text made transparent, so the capture shows only what is behind the letters. Every pixel in
// each line box is then compared with the text colour (WCAG 2.2 contrast ratio).
// A line passes when at least 99% of the pixels behind it reach the threshold (4.5:1, or 3:1 for large text:
// 24 px and up, or 18.66 px and up in bold); the worst single pixel is reported as well.
// needs: playwright, pngjs (see audit.js for NODE_PATH); writes <OUT_DIR>/photocheck-<label>.json when LABEL is set.
const { chromium } = require('playwright');
const { PNG } = require('pngjs');
const fs = require('fs');
const path = require('path');

const [url, ...given] = process.argv.slice(2);
const SELECTORS = given.length ? given : ['.hero h1', '.hero .lead', '.ph figcaption'];
const VIEWS = [[390, 844], [768, 1024], [1440, 900]];
const lin = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
const lum = (r, g, b) => 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
const ratio = (a, b) => (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);

(async () => {
  const browser = await chromium.launch();
  const out = [];
  let failed = 0;
  for (const [w, h] of VIEWS) {
    const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    await page.goto(url, { waitUntil: 'load' });
    await page.evaluate(() => Promise.all([document.fonts.ready, ...[...document.images].filter((i) => i.loading !== 'lazy').map((i) => i.decode().catch(() => {}))]));
    // lazy pictures further down: bring each one in before its credit is measured
    await page.evaluate(async () => { for (const i of document.images) { i.loading = 'eager'; } await Promise.all([...document.images].map((i) => i.decode().catch(() => {}))); });
    const lines = await page.evaluate((sels) => {
      const rows = [];
      for (const sel of sels) {
        document.querySelectorAll(sel).forEach((el, n) => {
          const cs = getComputedStyle(el);
          if (cs.display === 'none' || cs.visibility === 'hidden') return;
          const m = cs.color.match(/[\d.]+/g).map(Number);
          const size = parseFloat(cs.fontSize), bold = parseInt(cs.fontWeight, 10) >= 700;
          const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
          let t;
          while ((t = walker.nextNode())) {
            if (!t.nodeValue.trim()) continue;
            const r = document.createRange(); r.selectNodeContents(t);
            for (const b of r.getClientRects()) {
              if (b.width < 2 || b.height < 2) continue;
              rows.push({ sel, n, text: t.nodeValue.trim().slice(0, 40), colour: m.slice(0, 3), size, large: size >= 24 || (bold && size >= 18.66),
                          x: b.left + scrollX, y: b.top + scrollY, w: b.width, h: b.height });
            }
          }
          el.setAttribute('data-photocheck', '1');
        });
      }
      return rows;
    }, SELECTORS);
    await page.addStyleTag({ content: '[data-photocheck],[data-photocheck] *{color:transparent!important;text-shadow:none!important;-webkit-text-fill-color:transparent!important}' });
    const png = PNG.sync.read(await page.screenshot({ fullPage: true }));
    const bySel = {};
    for (const l of lines) {
      const text = lum(...l.colour), need = l.large ? 3 : 4.5;
      let worst = Infinity, below = 0, count = 0;
      for (let y = Math.max(0, Math.floor(l.y)); y < Math.min(png.height, Math.ceil(l.y + l.h)); y++) {
        for (let x = Math.max(0, Math.floor(l.x)); x < Math.min(png.width, Math.ceil(l.x + l.w)); x++) {
          const i = (y * png.width + x) * 4;
          const c = ratio(text, lum(png.data[i], png.data[i + 1], png.data[i + 2]));
          if (c < worst) worst = c;
          if (c < need) below++;
          count++;
        }
      }
      if (!count) continue;
      const key = l.sel;
      const s = bySel[key] || (bySel[key] = { selector: key, lines: 0, need, worst: Infinity, worstShareBelow: 0, pass: true });
      s.lines++;
      s.need = Math.max(s.need, need);
      if (worst < s.worst) { s.worst = worst; s.worstText = l.text; }
      s.worstShareBelow = Math.max(s.worstShareBelow, below / count);
      if (below / count > 0.01) s.pass = false;
    }
    for (const s of Object.values(bySel)) {
      s.worst = Math.round(s.worst * 100) / 100;
      s.worstShareBelow = Math.round(s.worstShareBelow * 1000) / 10;
      if (!s.pass) failed++;
      console.log(`${w}x${h}  ${s.pass ? 'pass' : 'FAIL'}  ${s.selector}  lines ${s.lines}  needs ${s.need}:1  worst pixel ${s.worst}:1  (${s.worstShareBelow}% of pixels below, worst line "${s.worstText}")`);
    }
    out.push({ width: w, height: h, results: Object.values(bySel) });
    await page.close();
  }
  await browser.close();
  if (process.env.LABEL) {
    const dir = process.env.OUT_DIR || '.';
    fs.writeFileSync(path.join(dir, `photocheck-${process.env.LABEL}.json`), JSON.stringify({ url, checked: new Date().toISOString(), views: out }, null, 1));
  }
  process.exit(failed ? 1 : 0);
})();
