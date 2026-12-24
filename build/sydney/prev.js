const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const ROOT='/home/user/freddylaw17.github.io';
const s=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('.html')?'text/html; charset=utf-8':'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(8766,async()=>{
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:630}});
 await p.goto('http://127.0.0.1:8766/sydney/');await p.waitForTimeout(2500);
 await p.getByText('Show them now').click();await p.waitForTimeout(800);
 await p.addStyleTag({content:'body *{visibility:hidden!important} #map,#map *{visibility:visible!important} #map{position:fixed!important;left:0!important;top:0!important;width:1200px!important;height:630px!important;z-index:9999!important} .leaflet-control-zoom,.leaflet-tooltip{display:none!important}'});
 await p.evaluate(()=>{map.invalidateSize();map.fitBounds([[-34.05,150.62],[-33.55,151.32]],{padding:[0,0]})});
 await p.waitForTimeout(3000);await p.screenshot({path:ROOT+'/previews/sydney.png'});await b.close();s.close()});
