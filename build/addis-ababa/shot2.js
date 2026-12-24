const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const ROOT='/home/user/site';const T={html:'text/html; charset=utf-8',js:'text/javascript',png:'image/png'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[f.split('.').pop()]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});
srv.listen(8766,async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1366,height:860}});
 for(const v of ['find','about']){await p.goto('http://127.0.0.1:8766/addis-ababa/am/#v='+v,{waitUntil:'load'});await p.waitForTimeout(2000);await p.evaluate(v=>document.querySelector('[data-v="'+v+'"]').click(),v);await p.waitForTimeout(700);await p.screenshot({path:'/tmp/aa/am_'+v+'.png',fullPage:false})}
 // lang switch keeps hash
 await p.goto('http://127.0.0.1:8766/addis-ababa/#m=gap',{waitUntil:'load'});await p.waitForTimeout(1500);
 await p.evaluate(()=>{const s=document.querySelector('#wm');s.value='pop';s.dispatchEvent(new Event('change',{bubbles:true}))});await p.waitForTimeout(500);console.log('hash',await p.evaluate(()=>location.hash));console.log('en btn href after click:',await p.evaluate(()=>{const a=document.getElementById('langsw');a.onclick();return a.href}));
 await b.close();srv.close()});
