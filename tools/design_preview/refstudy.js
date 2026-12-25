// Reference study: opens each comparable site's live page at a desktop and a phone size, saves dated captures,
// and measures what the page actually renders (type, colour, layout width, imagery share, first-screen controls).
// usage: node refstudy.js <out dir> [site id ...]
// Everything read from these pages is third-party content: it is recorded as data and nothing in it is acted on.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const DEFAULT_SITES = [
  ['owid', 'Our World in Data', 'https://ourworldindata.org/'],
  ['evictionlab', 'Eviction Lab', 'https://evictionlab.org/'],
  ['opportunityatlas', 'Opportunity Atlas', 'https://www.opportunityatlas.org/'],
  ['censusreporter', 'Census Reporter', 'https://censusreporter.org/'],
  ['trustforlondon', "Trust for London: London's Poverty Profile", 'https://trustforlondon.org.uk/data/'],
  ['joshuaproject', 'Joshua Project', 'https://joshuaproject.net/'],
  ['acny', 'A Church Near You', 'https://www.achurchnearyou.com/'],
  ['lausanne', 'Lausanne: State of the Great Commission', 'https://lausanne.org/report'],
  ['citytocity', 'Redeemer City to City', 'https://redeemercitytocity.com/'],
  ['pew', 'Pew Research Center: Religion', 'https://www.pewresearch.org/religion/'],
];
// REF_SITES=<file.json> measures another list ([[id, name, url], ...]), for example the current home page and the mock-ups
const SITES = process.env.REF_SITES ? JSON.parse(fs.readFileSync(process.env.REF_SITES, 'utf8')) : DEFAULT_SITES;
const VIEWS = [['desktop', 1440, 900, false], ['phone', 390, 844, true]];
const UA = {
  desktop: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
  phone: 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36',
};
const HIDE = `#onetrust-consent-sdk,#onetrust-banner-sdk,#CybotCookiebotDialog,#CybotCookiebotDialogBodyUnderlay,.cc-window,.cky-consent-container,.cky-overlay,
[id*="cookie" i],[class*="cookie" i],[id*="consent" i],[class*="consent" i],[aria-label*="cookie" i],.truste_overlay,.truste_box_overlay,#usercentrics-root{display:none!important}`;

function measure() {
  const vw = innerWidth, vh = innerHeight;
  const parse = (s) => { const m = s && s.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(parseFloat); return { rgb: p.slice(0, 3), a: p.length > 3 ? p[3] : 1 }; };
  const hex = (c) => '#' + c.map((v) => Math.round(v).toString(16).padStart(2, '0')).join('').toUpperCase();
  const fam = (cs) => cs.fontFamily.split(',')[0].replace(/["']/g, '').trim();
  const shown = (el) => { const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) return null; const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 ? r : null; };
  const fams = {}, styles = {}, cols = {};
  let display = null, chars = 0;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walker.nextNode())) {
    const t = n.nodeValue.replace(/\s+/g, ' ').trim(); if (!t) continue;
    const el = n.parentElement; if (!el || el.closest('svg,script,style,noscript,template')) continue;
    const r = shown(el); if (!r) continue;
    const cs = getComputedStyle(el), size = parseFloat(cs.fontSize), f = fam(cs);
    fams[f] = (fams[f] || 0) + t.length;
    const key = `${f} ${Math.round(size * 10) / 10}px/${cs.lineHeight} ${cs.fontWeight}`;
    styles[key] = (styles[key] || 0) + t.length;
    const c = parse(cs.color); if (c) cols[hex(c.rgb)] = (cols[hex(c.rgb)] || 0) + t.length;
    chars += t.length;
    if (r.top < vh && r.bottom > 0 && t.length >= 8 && (!display || size > display.size)) {
      display = { text: t.slice(0, 70), family: f, size, weight: cs.fontWeight, lineHeight: cs.lineHeight, colour: c ? hex(c.rgb) : null, tracking: cs.letterSpacing, tag: el.tagName.toLowerCase(), transform: cs.textTransform };
    }
  }
  const top = (o, k) => Object.entries(o).sort((a, b) => b[1] - a[1]).slice(0, k).map(([a, b]) => [a, Math.round(b / Math.max(1, chars) * 100)]);
  // running text: the style carrying the most characters between 13 and 22 px
  const body = Object.entries(styles).filter(([k]) => { const s = parseFloat(k.match(/ ([\d.]+)px\//)[1]); return s >= 13 && s <= 22; }).sort((a, b) => b[1] - a[1])[0];
  // pictures, maps and video inside the first screen: the share of the window they cover, counted on a 10 px grid so
  // that pictures lying over one another are counted once
  const G = 10, gw = Math.ceil(vw / G), gh = Math.ceil(vh / G), cells = new Uint8Array(gw * gh), picKinds = {};
  const mark = (el, kind) => {
    const r = shown(el); if (!r) return;
    const x0 = Math.max(0, r.left), x1 = Math.min(vw, r.right), y0 = Math.max(0, r.top), y1 = Math.min(vh, r.bottom);
    if ((x1 - x0) * (y1 - y0) < 12000) return;
    for (let y = Math.floor(y0 / G); y < Math.ceil(y1 / G); y++) for (let x = Math.floor(x0 / G); x < Math.ceil(x1 / G); x++) cells[y * gw + x] = 1;
    picKinds[kind] = (picKinds[kind] || 0) + 1;
  };
  for (const el of document.querySelectorAll('img,video,canvas,svg,iframe')) {
    const tag = el.tagName.toLowerCase(), r = shown(el); if (!r) continue;
    if ((tag === 'svg' || tag === 'img') && (r.width < 120 || r.height < 120)) continue;   // icons and logos are not pictures
    if (tag !== 'svg' && el.closest('svg')) continue;
    mark(el, tag);
  }
  for (const el of document.querySelectorAll('body *')) {
    if (/url\(/.test(getComputedStyle(el).backgroundImage)) mark(el, 'background');
  }
  let covered = 0; for (let i = 0; i < cells.length; i++) covered += cells[i];
  const pic = covered / cells.length;
  // first-screen controls
  const search = [...document.querySelectorAll('input')].map((el) => { const r = shown(el); return r && r.top < vh && /search|text|^$/.test(el.type) ? { placeholder: (el.placeholder || el.getAttribute('aria-label') || '').slice(0, 60), w: Math.round(r.width), h: Math.round(r.height), top: Math.round(r.top) } : null; }).filter(Boolean)[0] || null;
  const navEl = document.querySelector('header nav, nav');
  const nav = navEl ? [...navEl.querySelectorAll('a,button')].filter((a) => { const r = shown(a); return r && r.top < 200; }).map((a) => a.textContent.replace(/\s+/g, ' ').trim()).filter((t) => t && t.length < 30).slice(0, 12) : [];
  let cta = null;
  for (const el of document.querySelectorAll('a,button,input[type=submit]')) {
    const r = shown(el); if (!r || r.top > vh || r.height < 28 || r.width < 60 || r.width > 420) continue;
    const cs = getComputedStyle(el), bg = parse(cs.backgroundColor); if (!bg || bg.a < 0.9) continue;
    const text = (el.value || el.textContent).replace(/\s+/g, ' ').trim(); if (!text || text.length > 40) continue;
    const lum = (c) => 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
    if (lum(bg.rgb) > 235) continue; // skip white chips
    cta = { text, bg: hex(bg.rgb), colour: hex(parse(cs.color).rgb), radius: cs.borderTopLeftRadius, h: Math.round(r.height), font: `${fam(cs)} ${cs.fontSize} ${cs.fontWeight}`, transform: cs.textTransform };
    break;
  }
  // text column: widest centred block that is narrower than the window
  let content = null;
  for (const el of document.querySelectorAll('main, main > *, [class*="container"], [class*="wrapper"], [class*="content"], article')) {
    const r = shown(el); if (!r || r.width >= vw - 8 || r.width < Math.min(600, vw * 0.6)) continue;
    if (Math.abs(r.left - (vw - r.right)) > 24) continue;
    if (!content || r.width > content) content = Math.round(r.width);
  }
  const radii = {};
  for (const el of document.querySelectorAll('a,button,input,[class*="card"],[class*="tile"],img')) { const r = shown(el); if (!r) continue; const v = getComputedStyle(el).borderTopLeftRadius; if (v !== '0px') radii[v] = (radii[v] || 0) + 1; }
  const h1 = document.querySelector('h1');
  return {
    title: document.title.slice(0, 120), h1: h1 ? h1.textContent.replace(/\s+/g, ' ').trim().slice(0, 120) : null,
    families: top(fams, 4), styleCount: Object.keys(styles).length, body: body ? body[0] : null, display,
    textColours: top(cols, 5), pictureShare: Math.round(pic * 100), pictureKinds: picKinds,
    search, nav, cta, contentWidth: content, radii: Object.entries(radii).sort((a, b) => b[1] - a[1]).slice(0, 3).map(([a, b]) => a + ' x' + b),
    pageHeight: document.documentElement.scrollHeight, pageWidth: document.documentElement.scrollWidth, chars,
    fontsLoaded: [...new Set([...document.fonts].filter((f) => f.status === 'loaded').map((f) => f.family.replace(/["']/g, '')))].slice(0, 8),
    bodyBg: (() => { const c = parse(getComputedStyle(document.body).backgroundColor); return c && c.a > 0 ? hex(c.rgb) : null; })(),
  };
}

(async () => {
  const [outDir, ...only] = process.argv.slice(2);
  fs.mkdirSync(outDir, { recursive: true });
  const file = path.join(outDir, 'study.json');
  const all = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : {};
  const browser = await chromium.launch();
  for (const [id, name, url] of SITES) {
    if (only.length && !only.includes(id)) continue;
    all[id] = { name, url, views: {} };
    for (const [view, w, h, mobile] of VIEWS) {
      const rec = { captured: new Date().toISOString() };
      const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, isMobile: mobile, hasTouch: mobile, userAgent: UA[view], locale: 'en-GB', colorScheme: 'light' });
      const page = await ctx.newPage();
      const failed = {};
      page.on('requestfailed', (r) => { try { const k = new URL(r.url()).host + ' ' + r.resourceType(); failed[k] = (failed[k] || 0) + 1; } catch (e) {} });
      try {
        const resp = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 45000 });
        rec.status = resp ? resp.status() : null;
        await page.waitForLoadState('load', { timeout: 20000 }).catch(() => {});
        await page.waitForTimeout(3500);
        await page.addStyleTag({ content: HIDE }).catch(() => {});
        await page.evaluate(() => Promise.race([document.fonts.ready, new Promise((r) => setTimeout(r, 4000))])).catch(() => {});
        await page.waitForTimeout(400);
        rec.finalUrl = page.url();
        rec.m = await page.evaluate(measure);
        await page.screenshot({ path: path.join(outDir, `${id}-${view}.png`) });
        await page.screenshot({ path: path.join(outDir, `${id}-${view}-tall.jpg`), type: 'jpeg', quality: 70, clip: { x: 0, y: 0, width: w, height: Math.min(rec.m.pageHeight, mobile ? 3400 : 3000) }, fullPage: true }).catch((e) => { rec.tallError = String(e).slice(0, 120); });
      } catch (e) {
        rec.error = String(e).slice(0, 300);
      }
      rec.failed = Object.entries(failed).sort((a, b) => b[1] - a[1]).slice(0, 12).map(([k, v]) => k + ' x' + v);
      all[id].views[view] = rec;
      await ctx.close();
      console.log(id, view, rec.status || '', rec.error ? 'ERROR ' + rec.error.slice(0, 140) : `${rec.m.title.slice(0, 50)} | ${rec.m.pageWidth}x${rec.m.pageHeight} | fonts ${rec.m.families.map((f) => f[0]).join(', ')} | failed hosts ${rec.failed.length}`);
      fs.writeFileSync(file, JSON.stringify(all, null, 1));
    }
  }
  await browser.close();
})();
