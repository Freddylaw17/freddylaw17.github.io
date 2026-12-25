// Draws previews/home-share.png and previews/page-share.png (1200 x 630) from share/home.html and share/page.html.
// usage: node tools/design_preview/share_cards.js <abs path of tools/design_preview/share> <abs path of previews>
const { chromium } = require('playwright');
(async()=>{const b=await chromium.launch();const p=await (await b.newContext({viewport:{width:1200,height:630},deviceScaleFactor:1})).newPage();
for(const [f,o] of [['home','home-share.png'],['page','page-share.png']]){await p.goto('file://'+process.argv[2]+'/'+f+'.html');await p.evaluate(()=>document.fonts.ready);
 console.log(o,await p.evaluate(()=>[document.fonts.check('104px Lora'),document.fonts.check('700 26px "DM Sans"'),document.querySelector('h1').getBoundingClientRect().height]));
 await p.screenshot({path:process.argv[3]+'/'+o});}
await b.close()})();
