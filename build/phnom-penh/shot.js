const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const ROOT='/home/user/freddylaw17.github.io';
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('.html')?'text/html; charset=utf-8':f.endsWith('.js')?'text/javascript':'application/octet-stream'});fs.createReadStream(f).pipe(r)});
srv.listen(8765,async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1366,height:860}});const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()=='error')errs.push(m.text())});
await p.goto('http://127.0.0.1:8765/phnom-penh/',{waitUntil:'load'});await p.waitForTimeout(3000);await p.screenshot({path:'/tmp/pp/s1.png'});
for(const t of ['find','about']){await p.evaluate(t=>{const b=document.querySelector('[data-go="'+t+'"]');if(b)b.click()},t);await p.waitForTimeout(800);await p.screenshot({path:'/tmp/pp/s_'+t+'.png',fullPage:false});}
console.log('errors',errs.slice(0,5));await b.close();srv.close()});
