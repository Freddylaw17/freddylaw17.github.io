// Link previews: what WhatsApp, iMessage, Facebook, LinkedIn, Slack and X show when someone shares a page.
// Every public page must point at a ChurchMaps branded preview (previews/<name>.png, or a map's own preview.png
// drawn the same way), never a screenshot, and that image must be safe for every app to fetch.
//   node tests/share_check.js
// Checks, for each index.html that is not a redirect and not an unlisted section:
//   - og:title, og:description, og:image and twitter:card="summary_large_image" are present
//   - og:image is an absolute https://churchmaps.org/ URL to a branded preview that exists in this repository
//     (London and HK pages live in their own repos but use previews/london.png and previews/hk.png from here)
//   - the image is a 1200 x 630 PNG under 300 KB (WhatsApp drops the thumbnail on large images)
//   - twitter:image, when given, is the same image
// Whether each image still shows the map's current counts is checked by
//   node tools/make_home_previews.js --check
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..');
const SKIP_DIRS = new Set(['.git', 'node_modules', 'build', 'tests', 'tools', 'vendor', 'brand']);
// Unlisted sections (noindex, not on the home page): checked only if they declare an image.
const UNLISTED = [/^ukchinese\//, /^ukevents\//, /^ppt\//];
const BRANDED = [/^previews\/(?!world-land)[a-z0-9-]+\.png$/, /^[a-z0-9-]+\/preview\.png$/];
const MAX_BYTES = 300 * 1024;

function pages(dir, rel = '') {
  const out = [];
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (e.isDirectory()) { if (!SKIP_DIRS.has(e.name) && !e.name.startsWith('.')) out.push(...pages(path.join(dir, e.name), rel + e.name + '/')); }
    else if (e.name === 'index.html') out.push(rel + 'index.html');
  }
  return out;
}
const meta = (s, key) => {
  const re = new RegExp(`<meta\\s+(?:property|name)="${key.replace(/[:]/g, '\\:')}"\\s+content="([^"]*)"`, 'i');
  const m = s.match(re); return m ? m[1] : null;
};
const imgCache = new Map();
function pngInfo(rel) {
  if (imgCache.has(rel)) return imgCache.get(rel);
  const f = path.join(ROOT, rel); let info;
  if (!fs.existsSync(f)) info = { err: 'file not found' };
  else {
    const b = fs.readFileSync(f);
    if (b.readUInt32BE(0) !== 0x89504e47) info = { err: 'not a PNG' };
    else info = { w: b.readUInt32BE(16), h: b.readUInt32BE(20), bytes: b.length };
  }
  imgCache.set(rel, info); return info;
}

const errors = [], used = new Map();
let checked = 0;
for (const rel of pages(ROOT)) {
  const s = fs.readFileSync(path.join(ROOT, rel), 'utf8').slice(0, 30000);
  if (/http-equiv="refresh"/i.test(s)) continue;
  const unlisted = UNLISTED.some(r => r.test(rel));
  const img = meta(s, 'og:image');
  if (unlisted && !img) continue;
  checked++;
  const where = '/' + rel.replace(/index\.html$/, '');
  for (const k of ['og:title', 'og:description']) if (!meta(s, k)) errors.push(`${where}: no ${k}`);
  if (meta(s, 'twitter:card') !== 'summary_large_image') errors.push(`${where}: twitter:card should be summary_large_image`);
  if (!img) { errors.push(`${where}: no og:image`); continue; }
  const m = img.match(/^https:\/\/churchmaps\.org\/(.+)$/);
  if (!m) { errors.push(`${where}: og:image must be an absolute https://churchmaps.org/ URL (${img})`); continue; }
  const file = m[1].split('?')[0];
  used.set(file, (used.get(file) || 0) + 1);
  if (!BRANDED.some(r => r.test(file))) { errors.push(`${where}: og:image ${file} is not a branded preview (draw one with tools/make_home_previews.js)`); continue; }
  const tw = meta(s, 'twitter:image');
  if (tw && tw !== img) errors.push(`${where}: twitter:image differs from og:image`);
  const info = pngInfo(file);
  if (info.err) errors.push(`${where}: ${file}: ${info.err}`);
  else {
    if (info.w !== 1200 || info.h !== 630) errors.push(`${where}: ${file} is ${info.w} x ${info.h}, needs 1200 x 630`);
    if (info.bytes > MAX_BYTES) errors.push(`${where}: ${file} is ${Math.round(info.bytes / 1024)} KB, keep under 300 KB`);
  }
}
if (errors.length) {
  console.error(`share_check: ${errors.length} problem(s)\n  ` + [...new Set(errors)].slice(0, 80).join('\n  '));
  process.exit(1);
}
console.log(`share_check: ${checked} pages, ${used.size} preview images, all branded 1200 x 630 PNGs under 300 KB`);
