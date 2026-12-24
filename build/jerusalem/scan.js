const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:850}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()=='error')errs.push(m.text())});
const path=process.argv[2];
await p.goto('http://localhost:8765/'+path,{waitUntil:'networkidle'});await p.waitForTimeout(1500);
let txt=await p.evaluate(()=>document.body.innerText);
await p.screenshot({path:'/tmp/jlm/l_map_'+path.replace(/\W/g,'')+'.png'});
for(const v of ['find','about','table']){await p.click(`[data-v="${v}"]`).catch(()=>{});await p.waitForTimeout(500);txt+='\n'+await p.evaluate(()=>document.body.innerText)}
await p.click('[data-v="map"]');await p.waitForTimeout(300);
// open a church card and an area card via app functions
txt+='\n'+await p.evaluate(()=>{try{openCong(D.cong[0],1)}catch(e){};return document.querySelector('#card')?.innerText||''});
await p.waitForTimeout(800);
txt+='\n'+await p.evaluate(()=>{try{const n=NT.find(n=>n.res);openNta(n)}catch(e){return 'ERR '+e.message};return document.querySelector('#card')?.innerText||''});
await p.screenshot({path:'/tmp/jlm/l_card_'+path.replace(/\W/g,'')+'.png'});
// legend / measure select options
txt+='\n'+await p.evaluate(()=>[...document.querySelectorAll('select option,button,label,[title]')].map(e=>e.textContent+' '+(e.title||'')).join('\n'));
console.log('errors',JSON.stringify(errs));
const ok=/^(OpenStreetMap|Overture|Maps|Church|CSV|GeoJSON|WorldPop|Leaflet|JavaScript|CBS|ArcGIS|English|Freddy|Law|CDLA|Permissive|ODbL|CC|BY|Statistical_Areas_2022|data|gov|il|km|R2025A|JIL|ISO|PNG|OSM|Esri|CARTO|Google|Express)$/;
const lines=txt.split('\n').filter(l=>/[A-Za-z]{3,}/.test(l)).filter(l=>!(l.match(/[A-Za-z][A-Za-z']+/g)||[]).every(w=>ok.test(w)));
console.log([...new Set(lines)].slice(0,200).join('\n'));
await b.close()})();
