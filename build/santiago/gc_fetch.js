const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({userAgent:'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'});
for(const k of process.argv.slice(2)){
 for(const u of ['https://gcatholic.org/churches/local/'+k,'https://gcatholic.org/churches/parishes/'+k]){
  try{await p.goto(u,{waitUntil:'domcontentloaded',timeout:60000});await p.waitForTimeout(4000);const h=await p.content();
  require('fs').writeFileSync('/tmp/sc/raw/gc_'+k+'_'+u.split('/')[4]+'.html',h);console.log(u,h.length,(h.match(/','c/g)||[]).length);}catch(e){console.log(u,'ERR',e.message)}
 }}
await b.close();})();
