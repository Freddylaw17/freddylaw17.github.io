const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({userAgent:'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'});
for(const u of process.argv.slice(3)){try{await p.goto(u,{timeout:60000});await p.waitForTimeout(9000);require('fs').writeFileSync(process.argv[2]+'/'+u.replace(/[^a-z0-9]+/gi,'_').slice(-80)+'.html',await p.content());console.log('ok',u,(await p.content()).length)}catch(e){console.log('err',u,e.message.slice(0,100))}}
await b.close()})()
