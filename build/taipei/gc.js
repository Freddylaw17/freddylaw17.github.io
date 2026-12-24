const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({userAgent:'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36'});
await p.goto(process.argv[2],{waitUntil:'domcontentloaded',timeout:60000});await p.waitForTimeout(9000);
const t=await p.content();require('fs').writeFileSync(process.argv[3],t);console.log(t.length,await p.title());
const links=await p.$$eval('a',as=>as.map(a=>a.href+' | '+a.textContent.trim().slice(0,40)));console.log(links.filter(l=>/diocese|list|church/i.test(l)).slice(0,40).join('\n'));await b.close()})();
