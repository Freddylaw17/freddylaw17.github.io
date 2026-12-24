const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const ROOT='/home/user/freddylaw17.github.io';
const s=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('.html')?'text/html; charset=utf-8':'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8765,async()=>{
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1366,height:860}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.goto('http://127.0.0.1:8765/sydney/');await p.waitForTimeout(2500);await p.screenshot({path:'/tmp/syd/shots/1_default.png'});
 await p.evaluate(()=>{const c=D.cong.find(c=>c.rev&&c.est&&c.p=='building');openCong(c,true)});await p.waitForTimeout(1500);await p.screenshot({path:'/tmp/syd/shots/2_church.png'});
 await p.evaluate(()=>{const n=NT.find(x=>x.gr&&x.gr[0]==1);openNta(n,n._l)});await p.waitForTimeout(800);await p.screenshot({path:'/tmp/syd/shots/3_area.png'});
 await p.evaluate(()=>{document.querySelector('#card').hidden=true;const s=document.querySelector('#wm');s.value='man';s.dispatchEvent(new Event('change'));document.querySelector('#xsub').click()});await p.waitForTimeout(800);await p.screenshot({path:'/tmp/syd/shots/4_mandarin.png'});
 await p.evaluate(()=>setView('find'));await p.waitForTimeout(500);await p.screenshot({path:'/tmp/syd/shots/5_find.png',fullPage:true});
 await p.evaluate(()=>setView('about'));await p.waitForTimeout(500);await p.screenshot({path:'/tmp/syd/shots/6_about.png',fullPage:true});
 const m=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:1});await m.goto('http://127.0.0.1:8765/sydney/');await m.waitForTimeout(2500);await m.screenshot({path:'/tmp/syd/shots/7_mobile.png'});
 console.log('errors',errs);await b.close();s.close()});
