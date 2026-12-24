const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const ROOT='/home/user/site';
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('.html')?'text/html; charset=utf-8':'application/octet-stream'});fs.createReadStream(f).pipe(r)});
srv.listen(8766,async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1366,height:900}});
await p.goto('http://127.0.0.1:8766/cairo/ar/');await p.waitForTimeout(2500);
const out=new Set();
for(const v of ['map','find','table','about']){await p.evaluate(v=>{const b=document.querySelector('[data-go="'+v+'"],[data-v="'+v+'"]');if(b)b.click()},v);await p.waitForTimeout(800);
 for(const t of ['churches','areas','layers']){await p.evaluate(t=>{const b=[...document.querySelectorAll('button')].find(x=>x.dataset.tab==t||x.dataset.p==t);if(b)b.click()},t).catch(()=>{});}
 const txt=await p.evaluate(()=>document.body.innerText);txt.split('\n').forEach(l=>{if(/[A-Za-z]{4,}/.test(l)&&!/[\u0600-\u06ff]/.test(l))out.add(l.trim().slice(0,120))})}
console.log([...out].slice(0,80).join('\n'));await b.close();srv.close()});
