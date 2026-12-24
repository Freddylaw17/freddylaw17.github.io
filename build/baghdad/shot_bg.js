// Screenshots of the Karachi page (desktop + phone) and JS error check, served from the repo root.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const ROOT='/home/user/freddylaw17.github.io';const T={html:'text/html; charset=utf-8',js:'text/javascript',json:'application/json',png:'image/png',csv:'text/csv'};
const O='/tmp/bg/shots/';
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[f.split('.').pop()]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});
srv.listen(8765,async()=>{const b=await chromium.launch();const page=process.argv[2]||'/baghdad/';
 for(const [w,h,n] of [[1366,860,'desk'],[390,844,'phone']]){const p=await b.newPage({viewport:{width:w,height:h}});const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()=='error')errs.push(m.text())});
 await p.goto('http://127.0.0.1:8765'+page,{waitUntil:'load'});await p.waitForTimeout(3000);await p.screenshot({path:O+n+'.png'});
 if(n=='desk'){
  await p.evaluate(()=>openCong(D.cong.find(c=>c.nl),true));await p.waitForTimeout(800);await p.screenshot({path:O+'desk_card.png'});
  await p.evaluate(()=>{document.querySelector('#wm').value='pop';document.querySelector('#wm').dispatchEvent(new Event('change',{bubbles:true}))});await p.waitForTimeout(800);
  await p.evaluate(()=>openNta(NT.find(n=>n.n.startsWith('Mahalla 9'))));await p.waitForTimeout(600);await p.screenshot({path:O+'desk_uc.png'});
  for(const v of ['find','table','about']){await p.evaluate(v=>document.querySelector('[data-v="'+v+'"]').click(),v);await p.waitForTimeout(700);await p.screenshot({path:O+'desk_'+v+'.png',fullPage:false})}}
 console.log(n,'errors',errs.slice(0,5),'scrollW',await p.evaluate(()=>document.documentElement.scrollWidth));await p.close()}
 await b.close();srv.close()});
