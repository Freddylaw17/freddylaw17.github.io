#!/usr/bin/env node
// Accessibility check for every map on the home page and its language versions (README "Accessibility").
// Opens each page at laptop (1366 px) and phone (390 px) size and runs axe-core with the WCAG 2.0/2.1/2.2
// A and AA rules. Fails on any violation. Fixes for what it found on 24 Dec 2026 are in tools/a11y_fix.py.
// Needs:  npm i --no-save playwright axe-core     Run from the repository root:  node tests/a11y_check.js [city ...]
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const AXE=fs.readFileSync(require.resolve('axe-core/axe.min.js'),'utf8');
const ROOT=path.join(__dirname,'..');
const types={html:'text/html; charset=utf-8',js:'text/javascript',css:'text/css',json:'application/json',svg:'image/svg+xml',png:'image/png',webp:'image/webp',jpg:'image/jpeg'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);
 if(!f.startsWith(ROOT)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}
 r.writeHead(200,{'content-type':types[f.split('.').pop()]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});
const home=fs.readFileSync(path.join(ROOT,'index.html'),'utf8');
const cities=process.argv.slice(2).length?process.argv.slice(2):[...new Set([...home.matchAll(/<a class="card" href="\/([a-z0-9-]+)\/"/g)].map(m=>m[1]))]
 .filter(c=>fs.existsSync(path.join(ROOT,c,'index.html')));   // London and Hong Kong are served from their own repositories
const pages=[];for(const c of cities){pages.push('/'+c+'/');for(const d of fs.readdirSync(path.join(ROOT,c))){const f=path.join(ROOT,c,d,'index.html');
 if(/^[a-z]{2}$/.test(d)&&fs.existsSync(f)&&/<div[^>]+id="map"|class="mapbtns"|id="canvas"/.test(fs.readFileSync(f,'utf8')))pages.push('/'+c+'/'+d+'/')}}
srv.listen(0,async()=>{const port=srv.address().port,b=await chromium.launch();let fail=0,runs=0;
 for(const u of pages)for(const [vn,vp] of [['laptop',{width:1366,height:768}],['phone',{width:390,height:844}]]){
  const p=await b.newPage({viewport:vp});await p.route('**/*',r=>new URL(r.request().url()).port===String(port)?r.continue():r.abort());
  try{await p.goto(`http://localhost:${port}${u}`,{waitUntil:'load',timeout:90000});await p.waitForTimeout(600);await p.addScriptTag({content:AXE});
   const v=await p.evaluate(async()=>(await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})).violations
    .map(v=>v.id+' ['+v.impact+'] x'+v.nodes.length+' e.g. '+v.nodes[0].target.join(' ')));runs++;
   if(v.length){fail++;console.log('FAIL '+u+' '+vn+': '+v.join(' ; '))}}catch(e){fail++;console.log('FAIL '+u+' '+vn+': page did not load: '+e.message.split('\n')[0])}
  await p.close()}
 await b.close();srv.close();console.log(`${runs} page checks on ${pages.length} pages, ${fail} failing`);process.exit(fail?1:0)});
