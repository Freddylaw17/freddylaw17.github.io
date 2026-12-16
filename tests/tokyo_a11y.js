// Accessibility checks for the Tokyo map and its text pages: axe-core rules (WCAG 2.2 A and AA plus best practice)
// on phone and laptop sizes, then a keyboard-only walk-through.
// Needs:  npm i --no-save playwright axe-core     Run from the repository root:  node tests/tokyo_a11y.js
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const AXE=fs.readFileSync(require.resolve('axe-core/axe.min.js'),'utf8');
const ROOT=path.join(__dirname,'..'),PORT=8792;let BASE=process.env.BASE,server;
const types={html:'text/html',js:'text/javascript',css:'text/css',json:'application/json',svg:'image/svg+xml',png:'image/png'};
if(!BASE){server=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);
 if(!f.startsWith(ROOT)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}
 r.writeHead(200,{'content-type':types[f.split('.').pop()]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(PORT);BASE='http://localhost:'+PORT}
const pages=[['map','/tokyo/'],['map in Japanese','/tokyo/?lang=ja'],['church card','/tokyo/#church=C001'],['ward profile','/tokyo/#area=13104'],['layers','/tokyo/#p=x'],['areas','/tokyo/#p=w'],
 ['findings','/tokyo/#v=find'],['ward table','/tokyo/#v=table'],['church table','/tokyo/#v=table&table=churches'],['method','/tokyo/#v=about'],['index dialog','/tokyo/#v=about',1],
 ['key facts','/tokyo/facts/'],['ward page','/tokyo/ward/shinjuku/'],['ward index','/tokyo/ward/'],['key facts ja','/tokyo/ja/facts/'],['ward page ja','/tokyo/ja/ward/shinjuku/']];
let fail=0;const ok=(c,m)=>{if(!c){fail++;console.log('FAIL '+m)}};
(async()=>{const b=await chromium.launch(),host=new URL(BASE).host,open=async(vp,u)=>{const p=await b.newPage({viewport:vp});await p.route('**/*',r=>new URL(r.request().url()).host===host?r.continue():r.abort());await p.goto(BASE+u,{waitUntil:'networkidle'});await p.waitForTimeout(250);return p};
 let runs=0;
 for(const [vn,vp] of [['laptop',{width:1366,height:768}],['phone',{width:390,height:844}]])for(const [n,u,dlg] of pages){
  const p=await open(vp,u);if(dlg){await p.locator('button[data-act="index"]:visible').first().click();await p.waitForTimeout(200)}
  await p.addScriptTag({content:AXE});runs++;
  const v=await p.evaluate(async()=>(await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}})).violations.map(v=>v.id+' ['+v.impact+'] x'+v.nodes.length+' e.g. '+v.nodes[0].target.join(' ')));
  ok(!v.length,vn+' '+n+': '+v.join(' ; '));await p.close()}
 // keyboard only
 {const p=await open({width:1366,height:768},'/tokyo/');const at=()=>p.evaluate(()=>{const e=document.activeElement;return (e.id||e.className||e.tagName)+'|'+(e.closest('[id]')||{}).id+'|'+(e.dataset.church||e.dataset.profile||'')});
  await p.keyboard.press('Tab');ok((await at()).startsWith('skip'),'first Tab stop is the skip link');await p.keyboard.press('Enter');await p.waitForTimeout(150);ok((await at()).startsWith('canvas'),'skip link moves focus to the map');
  ok(await p.evaluate(()=>!!document.querySelector('#canvas').getAttribute('aria-label')),'map has a text label');
  const before=await p.evaluate(()=>location.hash);await p.keyboard.press('ArrowRight');await p.keyboard.press('+');await p.waitForTimeout(200);ok(await p.evaluate(()=>location.hash)!==before,'arrow and plus keys move the map');
  let seen=0,ring=0;for(let i=0;i<30;i++){await p.keyboard.press('Tab');seen++;if(await p.evaluate(()=>{const e=document.activeElement,o=getComputedStyle(e),w=e.closest('#search');return e===document.body/* end of the page: focus passes to the browser */||o.outlineStyle!=='none'||(w&&getComputedStyle(w).outlineStyle!=='none')}))ring++}
  ok(ring===seen,'focus ring visible on '+ring+' of '+seen+' Tab stops');
  await p.focus('#results button[data-church]');const id=await p.evaluate(()=>document.activeElement.dataset.church);await p.keyboard.press('Enter');await p.waitForTimeout(400);
  ok((await at()).startsWith('details'),'opening a church moves focus into its card');await p.keyboard.press('Escape');await p.waitForTimeout(300);ok((await at()).endsWith('|'+id),'Escape closes the card and returns focus to the list item');
  await p.click('button[data-panel="w"]');await p.focus('#results button[data-profile]');await p.keyboard.press('Enter');await p.waitForTimeout(300);ok((await at()).startsWith('details'),'opening a ward moves focus into its profile');
  await p.keyboard.press('Escape');await p.waitForTimeout(300);ok((await at()).includes('|results|'),'Escape returns focus to the ward list');
  await p.goto(BASE+'/tokyo/#v=about');await p.reload({waitUntil:'networkidle'});await p.locator('button[data-act="index"]:visible').first().focus();await p.keyboard.press('Enter');await p.waitForTimeout(250);
  ok(await p.evaluate(()=>document.querySelector('#modal').open&&document.querySelector('#modal').contains(document.activeElement)),'dialog opens with focus inside');
  await p.keyboard.press('Escape');await p.waitForTimeout(250);ok(await p.evaluate(()=>!document.querySelector('#modal').open&&document.activeElement.dataset.act==='index'),'Escape closes the dialog and returns focus to its button');await p.close()}
 await b.close();if(server)server.close();console.log(fail?fail+' FAILED':'PASS tokyo_a11y: '+runs+' page states with no axe violations, keyboard walk-through passed');process.exit(fail?1:0)})()
