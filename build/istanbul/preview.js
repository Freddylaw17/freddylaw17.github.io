const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:630},deviceScaleFactor:1});
await p.goto('http://localhost:8765/istanbul/#m=gap&at=41.035,28.99,11',{waitUntil:'networkidle'});
await p.waitForTimeout(2000);
await p.addStyleTag({content:'#map{position:fixed!important;left:0!important;top:0!important;width:1200px!important;height:630px!important;z-index:99999!important} .leaflet-top.leaflet-left,.leaflet-top.leaflet-right,.leaflet-bottom.leaflet-left{display:none!important}'});
await p.evaluate(()=>window.dispatchEvent(new Event('resize')));
await p.waitForTimeout(1500);
await p.screenshot({path:process.argv[2]});
await b.close()})();
