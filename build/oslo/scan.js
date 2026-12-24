const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const ROOT=process.cwd();
const s=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('.html')?'text/html; charset=utf-8':f.endsWith('.js')?'text/javascript':f.endsWith('.css')?'text/css':'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8765,async()=>{
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1366,height:860}});
 await p.route('**/*',r=>r.request().url().startsWith('http://localhost:8765')||r.request().url().includes('tile')?r.continue():r.abort());
 await p.goto('http://localhost:8765/oslo/no/');await p.waitForTimeout(2500);
 const grab=async()=>p.evaluate(()=>{const a=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(n.parentElement.closest('script,style'))continue;const t=n.textContent.trim();if(t)a.push(t)}return a});
 let all=[];all=all.concat(await grab());
 await p.evaluate(()=>{const c=D.cong.find(c=>c.sk);openCong(c,false)});all=all.concat(await p.evaluate(()=>document.querySelector('#card').innerText.split('\n')));
 await p.evaluate(()=>{const c=D.cong.find(c=>c.ho);openCong(c,false)});all=all.concat(await p.evaluate(()=>document.querySelector('#card').innerText.split('\n')));
 await p.evaluate(()=>{const n=NT.find(x=>x.gr);openNta(n,n._l)});all=all.concat(await p.evaluate(()=>document.querySelector('#card').innerText.split('\n')));
 await p.click('.views button[data-v="find"]');await p.waitForTimeout(400);all=all.concat(await p.evaluate(()=>document.querySelector('#findIn').innerText.split('\n')));
 await p.click('.views button[data-v="table"]');await p.waitForTimeout(400);all=all.concat(await p.evaluate(()=>document.body.innerText.split('\n')));
 const EN=/\b(the|and|of|with|churches|church|area|areas|residents|show|hide|walk|source|sources|per|district|from|this|map)\b/i;
 console.log([...new Set(all.filter(t=>EN.test(t)))].slice(0,80).join('\n'));
 await p.click('.views button[data-v="map"]');await p.setViewportSize({width:1366,height:860});await p.screenshot({path:'/tmp/os/nb.png'});
 await p.goto('http://localhost:8765/oslo/');await p.waitForTimeout(2500);await p.evaluate(()=>{const c=D.cong.find(c=>c.sk);openCong(c,false)});await p.screenshot({path:'/tmp/os/en.png'});
 await b.close();s.close()});
