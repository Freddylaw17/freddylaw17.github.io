const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const ROOT='/home/user/site';const T={html:'text/html; charset=utf-8',js:'text/javascript',json:'application/json',png:'image/png',csv:'text/csv'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[f.split('.').pop()]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});
srv.listen(8765,async()=>{const b=await chromium.launch();const page=process.argv[2]||'/cairo/';
 for(const [w,h,n] of [[1366,860,'desk'],[390,844,'phone']]){const p=await b.newPage({viewport:{width:w,height:h}});const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()=='error')errs.push(m.text())});
 await p.goto('http://127.0.0.1:8765'+page,{waitUntil:'load'});await p.waitForTimeout(3000);await p.screenshot({path:'/tmp/cai/'+(process.argv[3]||'')+n+'.png'});
 if(n=='desk'){await p.evaluate(()=>{document.querySelector('#wm').value='gap';document.querySelector('#wm').dispatchEvent(new Event('change',{bubbles:true}))});await p.waitForTimeout(800);await p.screenshot({path:'/tmp/cai/'+(process.argv[3]||'')+'desk_gap.png'});
  await p.evaluate(()=>openCong(D.cong.find(c=>c.ti=='g'),true));await p.waitForTimeout(800);await p.screenshot({path:'/tmp/cai/'+(process.argv[3]||'')+'desk_card.png'});
  await p.evaluate(()=>document.querySelector('[data-go="find"],[data-v="find"]')?.click());}
 console.log(n,'errors',errs.slice(0,5),'scrollW',await p.evaluate(()=>document.documentElement.scrollWidth));await p.close()}
 await b.close();srv.close()});
