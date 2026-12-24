const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:630},deviceScaleFactor:1});
await p.goto('http://localhost:8765/paris/en/');await p.waitForTimeout(2000);
await p.addStyleTag({content:'.topbar,.notice,.side,.sidetog,.mapbtns,.wlegend,.zoomhint,.leaflet-control-container{display:none!important}.app{grid-template-columns:1fr!important;height:630px!important}#map{height:630px!important}'});
await p.evaluate(()=>{document.getElementById('app').classList.add('noside');map.invalidateSize();S.pts='all';S.dot='dark';drawPts();map.fitBounds([[48.73,2.20],[48.99,2.57]],{padding:[4,4]})});
await p.waitForTimeout(1500);await p.screenshot({path:'/home/user/freddylaw17.github.io/previews/paris.png'});await b.close()})();
