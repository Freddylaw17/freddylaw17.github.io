const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:630}});
await p.goto('file:///tmp/gva/out/preview.svg');await p.screenshot({path:'/home/user/freddylaw17.github.io/previews/geneva.png'});await b.close()})();
