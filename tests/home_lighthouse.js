// Speed, accessibility and search budget for the home page (README "Home page cards").
// Serves the repository on a local port, runs Lighthouse (mobile, then desktop) and fails if:
//   performance < 0.90, accessibility < 1, best practices < 0.95, SEO < 1,
//   or the page downloads more than 900 KB on first load (images below the fold load lazily).
// Lighthouse scores move from run to run on shared CI machines, so each mode runs 3 times
// (LH_RUNS to change) and the run with the median performance score is judged, as Lighthouse's
// own guidance on variability recommends. All other limits apply to that same run.
// Run from the repository root: npm install --no-save lighthouse@12 && node tests/home_lighthouse.js
const http=require('http'),fs=require('fs'),path=require('path'),{execFile}=require('child_process'),run=(c,a)=>new Promise((res,rej)=>{const ch=execFile(c,a,{maxBuffer:1e8},e=>e?rej(e):res());ch.stderr.pipe(process.stderr)});
const ROOT=path.join(__dirname,'..');
const RUNS=Math.max(1,parseInt(process.env.LH_RUNS||'3',10));
const types={'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.png':'image/png','.webp':'image/webp','.ico':'image/x-icon','.json':'application/json','.jpg':'image/jpeg','.txt':'text/plain'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);
 if(!f.startsWith(ROOT)||!fs.existsSync(f)){r.writeHead(404);return r.end('not found')}
 r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream','cache-control':'max-age=600'});fs.createReadStream(f).pipe(r)});
srv.listen(0,async()=>{
 const url=`http://localhost:${srv.address().port}/`,errors=[];
 const bin=path.join(ROOT,'node_modules','.bin','lighthouse');
 for(const mode of ['mobile','desktop']){
  const reports=[];
  for(let i=0;i<RUNS;i++){
   const out=path.join(require('os').tmpdir(),`lh-${mode}-${i}.json`);
   const args=[url,'--quiet','--output=json','--output-path='+out,'--only-categories=performance,accessibility,best-practices,seo',
    '--chrome-flags=--headless=new --no-sandbox','--blocked-url-patterns=*googletagmanager.com*','--blocked-url-patterns=*cloudflareinsights.com*'];
   if(mode==='desktop')args.push('--preset=desktop');
   try{await run(fs.existsSync(bin)?bin:'lighthouse',args)}catch(e){errors.push(mode+': Lighthouse did not run: '+e.message);break}
   reports.push(JSON.parse(fs.readFileSync(out,'utf8')));
  }
  if(reports.length<RUNS)continue;
  reports.sort((a,b)=>a.categories.performance.score-b.categories.performance.score);
  console.log(`${mode}: performance over ${RUNS} runs: ${reports.map(x=>x.categories.performance.score).join(', ')} (median judged)`);
  const r=reports[Math.floor(RUNS/2)],s=k=>r.categories[k].score;
  const bytes=r.audits['total-byte-weight'].numericValue;
  const line=`${mode}: performance ${s('performance')}, accessibility ${s('accessibility')}, best practices ${s('best-practices')}, SEO ${s('seo')}, ${Math.round(bytes/1024)} KB, LCP ${r.audits['largest-contentful-paint'].displayValue}`;
  console.log(line);
  if(s('performance')<0.9)errors.push(line+' (performance below 0.90)');
  if(s('accessibility')<1)errors.push(line+' (accessibility below 1)');
  if(s('best-practices')<0.95)errors.push(line+' (best practices below 0.95)');
  if(s('seo')<1)errors.push(line+' (SEO below 1)');
  if(bytes>900*1024)errors.push(line+' (more than 900 KB on first load)');
 }
 srv.close();
 if(errors.length){console.error('Home page budget failed:\n- '+errors.join('\n- '));process.exit(1)}
 console.log('Home page budget OK');
});
