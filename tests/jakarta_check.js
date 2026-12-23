// Checks the Jakarta map (English /jakarta/ and Bahasa Indonesia /jakarta/id/):
//   both pages load without script errors and share one data file; the language button keeps the
//   selected church, filters and map view; no phone numbers, e-mail addresses or flat numbers in residential
//   blocks in the data or downloads; left-out bodies (Jehovah's Witnesses, Latter-day Saints, True Jesus Church,
//   Witness Lee local church, Shincheonji) are absent and Seventh-day Adventists present; residents add up to the
//   2025 register total; the Gap Index has no "not Christian" part and does not rank the Thousand Islands.
// Run from the repository root:  node tests/jakarta_check.js   (needs: npm i --no-save playwright@1)
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const ROOT=path.join(__dirname,'..');
const TYPES={html:'text/html; charset=utf-8',js:'text/javascript',css:'text/css',json:'application/json',png:'image/png',csv:'text/csv',geojson:'application/json'};
let fails=0;const ok=(c,m)=>{console.log((c?'  ok   ':'  FAIL ')+m);if(!c)fails++};
const PHONE=/(\+62|\b0)8\d{2}[\s.-]?\d{3,4}[\s.-]?\d{3,5}\b|\(021\)|\b021[\s-]?\d{7,8}\b/;
const MAIL=/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}/;
const FLAT=/(RUSUN|APARTEMEN|APARTMENT)[^,]*\b(LT\.? ?([2-9]|1\d)|LANTAI ([2-9]|1\d)|UNIT)\b/i;
const SHARED=/RUANG|AULA|BALAI|SERBA ?GUNA|LOBBY|OFFICE|KAV/i;const isFlat=a=>FLAT.test(a)&&!SHARED.test(a);
const BAD=/SIDANG KERAJAAN|SAKSI.?SAKSI YEHUWA|ORANG SUCI ZAMAN AKHIR|YESUS SEJATI|SHINCHEONJI|GEREJA DI JAKARTA\b/i;
// data and download files
{const s=fs.readFileSync(path.join(ROOT,'jakarta/d.js'),'utf8');const D=JSON.parse(s.slice(s.indexOf('{'),s.lastIndexOf('}')+1));
 const txt=JSON.stringify(D.cong);
 ok(!PHONE.test(txt)&&!MAIL.test(txt),'no phone numbers or e-mail addresses in the church data');
 ok(!D.cong.some(c=>isFlat(c.a)),'no flat in a residential block shown as an address');
 ok(!D.cong.some(c=>BAD.test(c.n)),'left-out bodies are absent');
 ok(D.cong.some(c=>c.g=='A'),'Seventh-day Adventist churches are kept');
 const pop=D.nta.features.reduce((s,f)=>s+(f.properties.m.pop[0]||0),0);ok(Math.round(pop)===10881514,'kelurahan residents add up to the 2025 register total (10,881,514)');
 ok(D.nta.features.length===267&&D.boro.length===44,'267 kelurahan and 44 kecamatan');
 ok(D.nta.features.filter(f=>f.properties.r=='Kep. Seribu').every(f=>!f.properties.gr),'Thousand Islands are not ranked');
 ok(!Object.keys(D.gap.drop).some(k=>/not christian/i.test(k)),'Gap Index has no "not Christian" part');
 for(const f of ['jakarta_churches.csv','jakarta_churches.geojson','jakarta_kelurahan.csv']){const t=fs.readFileSync(path.join(ROOT,'jakarta/data',f),'utf8');ok(!PHONE.test(t)&&!MAIL.test(t)&&!t.split('\n').some(isFlat),'download '+f+' has no phones, e-mails or flat numbers')}}
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);
 if(!f.startsWith(ROOT)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}
 r.writeHead(200,{'content-type':TYPES[f.split('.').pop()]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});
srv.listen(0,'127.0.0.1',async()=>{const base='http://127.0.0.1:'+srv.address().port,b=await chromium.launch();
 try{const p=await b.newPage({viewport:{width:1366,height:860}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
  await p.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
  for(const [u,lang,btn] of [['/jakarta/','en','Bahasa Indonesia'],['/jakarta/id/','id','English']]){
   await p.goto(base+u,{waitUntil:'load'});await p.waitForTimeout(2000);
   ok((await p.getAttribute('html','lang'))===lang,u+' has lang="'+lang+'"');
   ok((await p.textContent('#uxlang')).includes(btn),u+' has a visible "'+btn+'" button');
   ok(await p.evaluate(()=>D.cong.length===1706&&document.querySelector('#ntot').textContent.replace(/\D/g,'')=='1706'),u+' shows all 1,706 churches');
   ok(!(await p.content()).includes('noindex'),u+' is not noindex');
   for(const v of ['find','table','about']){await p.evaluate(v=>setView(v),v);await p.waitForTimeout(150)}
   await p.evaluate(()=>setView('map'))}
  // language switch keeps church, filter and view
  await p.goto(base+'/jakarta/',{waitUntil:'load'});await p.waitForTimeout(1500);
  await p.evaluate(()=>{const e=document.querySelector('#fs');e.value='HKBP (Huria Kristen Batak Protestan)';e.dispatchEvent(new Event('change',{bubbles:true}));const c=D.cong.find(c=>c.t.startsWith('HKBP')&&c.la!=null);openCong(c,false);map.setView([c.la,c.lo],15)});
  const sel=await p.evaluate(()=>S.sel);await p.click('#uxlang');await p.waitForURL(/\/jakarta\/id\//);await p.waitForTimeout(1500);
  const after=await p.evaluate(()=>({sel:S.sel,fs:document.querySelector('#fs').value,z:map.getZoom(),card:!document.querySelector('#card').hidden}));
  ok(after.sel===sel&&after.card,'language button keeps the selected church');
  ok(after.fs.startsWith('HKBP'),'language button keeps the synod filter');
  ok(after.z===15,'language button keeps the map view');
  ok(errs.length===0,'no script errors'+(errs.length?': '+errs.join(' | '):''));
 }catch(e){ok(false,'run: '+e.message)}
 await b.close();srv.close();console.log(fails?fails+' check(s) failed':'Jakarta checks passed');process.exit(fails?1:0)});
