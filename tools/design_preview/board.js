// usage: node board.js <out.png> <desktop.png> <phone.png> <title> <subtitle>
// Lays a desktop capture (1440 wide) and a phone capture (390 wide) side by side with the first-screen line marked.
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [out, desk, phone, title, sub] = process.argv.slice(2);
  const b64 = f => 'data:image/png;base64,' + fs.readFileSync(f).toString('base64');
  const html = `<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;700&family=DM+Sans:wght@400;700&display=swap">
<style>body{margin:0;background:#ECEEF1;font-family:"DM Sans","Noto Sans TC",sans-serif;color:#10263F}
.b{padding:40px 48px 48px;display:inline-block}
h1{font:700 30px/40px "DM Sans","Noto Sans TC",sans-serif;margin:0}
p{font:400 17px/26px "DM Sans","Noto Sans TC",sans-serif;margin:4px 0 24px;color:#455C72}
.row{display:flex;gap:48px;align-items:flex-start}
figure{margin:0;position:relative;box-shadow:0 1px 0 #c9ced6,0 0 0 1px #c9ced6;background:#fff}
figure img{display:block}
figcaption{font:700 15px/22px "DM Sans","Noto Sans TC",sans-serif;padding:0 0 10px;position:absolute;top:-32px;left:0;color:#455C72}
.fold{position:absolute;left:0;right:0;border-top:2px dashed #C83C28}
.fold span{position:absolute;right:0;bottom:2px;background:#C83C28;color:#fff;font:700 13px/20px "DM Sans","Noto Sans TC",sans-serif;padding:1px 8px}
.row{margin-top:44px}</style></head><body><div class="b"><h1>${title}</h1><p>${sub}</p>
<div class="row"><figure><figcaption>桌面 1440 px</figcaption><img src="${b64(desk)}" width="1440"><div class="fold" style="top:900px"><span>首屏界線 900 px</span></div></figure>
<figure><figcaption>手機 390 px</figcaption><img src="${b64(phone)}" width="390"><div class="fold" style="top:844px"><span>首屏界線 844 px</span></div></figure></div></div></body></html>`;
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 2100, height: 1200 }, deviceScaleFactor: 2 });
  const page = await ctx.newPage();
  await page.setContent(html, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  const el = await page.$('.b');
  await el.screenshot({ path: out });
  await browser.close();
  console.log(out, Math.round(fs.statSync(out).size / 1024), 'KB');
})();
