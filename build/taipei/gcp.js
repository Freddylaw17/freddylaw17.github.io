const {chromium}=require('playwright');const fs=require('fs');
const R=JSON.parse(fs.readFileSync('/tmp/tp/raw/gc_rows.json')).filter(r=>!/宜蘭|Yilan|Keelung|基隆/.test(r.city));
(async()=>{const b=await chromium.launch();const c=await b.newContext({userAgent:'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36'});const p=await c.newPage();const out=[];
for(const r of R){try{await p.goto('https://gcatholic.org/churches/asia-east/'+r.id,{waitUntil:'domcontentloaded',timeout:60000});
 for(let k=0;k<12;k++){const t=await p.title();if(!/moment/i.test(t))break;await p.waitForTimeout(1500);}
 const txt=await p.evaluate(()=>document.body.innerText);const pc=(txt.match(/[23456789CFGHJMPQRVWX]{8}\+[23456789CFGHJMPQRVWX]{2,3}/)||[''])[0];
 const addr=(txt.match(/Address:\s*\n?([^\n]+)/)||['',''])[1];const web=await p.$$eval('a',as=>as.filter(a=>/Website/.test(a.parentElement?.innerText||'')).map(a=>a.href).filter(h=>!/gcatholic/.test(h)).slice(0,1));
 out.push({id:r.id,title:await p.title(),pc,addr,web:web[0]||'',type:(txt.match(/\((Parish[^)]*|Chapel[^)]*|Shrine[^)]*|Mission[^)]*|Church[^)]*)\)/)||['',''])[1]});console.log(r.id,pc,addr.slice(0,30));}catch(e){console.log('ERR',r.id,e.message.slice(0,80))}}
fs.writeFileSync('/tmp/tp/raw/gc_pages.json',JSON.stringify(out,null,0));await b.close()})();
