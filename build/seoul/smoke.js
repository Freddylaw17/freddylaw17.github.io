const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const ROOT='/home/user/root';
const s=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('.html')?'text/html; charset=utf-8':'text/javascript'});fs.createReadStream(f).pipe(r)}).listen(8765,async()=>{
 const b=await chromium.launch();
 for(const u of ['/seoul/','/seoul/en/']){const p=await b.newPage({viewport:{width:1366,height:860}});const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()=='error')errs.push('console '+m.text())});
  await p.goto('http://127.0.0.1:8765'+u);await p.waitForTimeout(4000);
  await p.screenshot({path:'/tmp/seoul/shot'+(u.includes('en')?'_en':'_ko')+'.png'});
  await p.evaluate(()=>{const n=NT.find(x=>x.gr&&x.gr[0]==1);openNta(n,n._l)});await p.waitForTimeout(500);
  await p.screenshot({path:'/tmp/seoul/shot'+(u.includes('en')?'_en':'_ko')+'_nta.png'});
  await p.evaluate(()=>openCong(D.cong.find(c=>c.ti=='d'&&c.g=='C'),true));await p.waitForTimeout(1200);
  await p.screenshot({path:'/tmp/seoul/shot'+(u.includes('en')?'_en':'_ko')+'_ch.png'});
  await p.evaluate(()=>setView('find'));await p.waitForTimeout(300);await p.screenshot({path:'/tmp/seoul/shot'+(u.includes('en')?'_en':'_ko')+'_find.png',fullPage:false});
  await p.evaluate(()=>setView('about'));await p.waitForTimeout(300);
  console.log(u,'errors',errs.filter(e=>!/fonts|tile|ERR_/.test(e)).slice(0,5));await p.close()}
 await b.close();s.close()});
