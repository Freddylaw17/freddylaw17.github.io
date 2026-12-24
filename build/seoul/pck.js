const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('https://www.pck.or.kr/address.php',{waitUntil:'domcontentloaded',timeout:60000});
await p.selectOption('#sel1','churchAddress');await p.fill('input[name=sch]','종로');
await Promise.all([p.waitForLoadState('domcontentloaded'),p.click('button.btn-secondary')]);await p.waitForTimeout(2000);
console.log(p.url());const t=await p.content();console.log(t.length,(await p.title()));
const txt=await p.evaluate(()=>document.body.innerText);const i=txt.indexOf('교회명');console.log(txt.slice(i,i+2000));
await b.close();})();
