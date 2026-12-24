const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const ROOT='/home/user/root';
const s=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('.html')?'text/html; charset=utf-8':'text/javascript'});fs.createReadStream(f).pipe(r)}).listen(8766,async()=>{
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:630}});
 await p.goto('http://127.0.0.1:8766/seoul/en/');await p.waitForTimeout(3000);
 await p.addStyleTag({content:'.topbar,.notice,.side,.sidetog,.mapbtns,.wlegend,.zoomhint,.leaflet-control-container{display:none!important}.app{grid-template-columns:1fr!important}#mainmap,#map{position:fixed!important;inset:0!important;width:1200px!important;height:630px!important}'});
 await p.evaluate(()=>{map.invalidateSize();S.pts='all';map.fitBounds(SGB,{padding:[10,10]});drawPts()});await p.waitForTimeout(1500);
 await p.screenshot({path:'/home/user/root/previews/seoul.png'});await b.close();s.close()});
