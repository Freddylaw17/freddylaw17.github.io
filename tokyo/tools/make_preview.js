// Redraw tokyo/preview.png (1200 x 630 share image) from the data files, so the listing count is never typed by hand.
// After running, the image is reduced to 128 colours with Pillow: Image.open(p).convert("RGB").quantize(128).save(p, optimize=True)
// Run from tokyo/:  node tools/make_preview.js
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const T=path.join(__dirname,'..'),read=f=>JSON.parse(fs.readFileSync(path.join(T,f),'utf8'));
const D=read('tokyo.json'),wards=read('wards.json'),ctx=read('context.json');
const shades=['#ffffcc','#fed976','#feb24c','#fd8d3c','#fc4e2a','#e31a1c','#bd0026','#800026'];
const pop=Object.fromEntries(D.wards.map(w=>[w.code,w.register_20260101.all])),sorted=Object.values(pop).sort((a,b)=>a-b);
const colour=Object.fromEntries(Object.entries(pop).map(([c,v])=>[c,shades[Math.min(7,Math.floor(sorted.indexOf(v)/sorted.length*8))]]));
const pts=D.churches.map(c=>[(c.lng-139.75)*90000,(35.68-c.lat)*110900]);
const html=`<!doctype html><meta charset="utf-8"><style>body{margin:0;background:#F7F6EF;font-family:"DejaVu Sans",Verdana,sans-serif;color:#10263F}
canvas{position:absolute;left:0;top:0}.t{position:absolute;left:45px}</style><canvas id="c" width="1200" height="630"></canvas>
<div class="t" style="top:88px;font-size:30px;font-weight:700">ChurchMaps</div><div class="t" style="top:128px;font-size:92px;font-weight:700;color:#1D426F;letter-spacing:-2px">Tokyo</div>
<div class="t" style="top:243px;font-size:37px;color:#4a4e69">23 special wards</div>
<div class="t" style="top:353px;font-size:31px"><span style="display:inline-block;width:22px;height:22px;border-radius:50%;background:#1D426F;margin-right:15px"></span>${D.churches.length} listings</div>
<div class="t" style="top:418px;font-size:29px">Residents</div><div class="t" style="top:463px;display:flex">${shades.map(s=>`<i style="width:37px;height:18px;background:${s}"></i>`).join('')}</div>
<div class="t" style="top:492px;font-size:23px;width:296px;display:flex;justify-content:space-between"><span>Fewer</span><span>More</span></div>
<div class="t" style="top:594px;font-size:16px;color:#4a4e69">© OpenStreetMap contributors · MLIT · Geolonia</div>
<script>const W=${JSON.stringify(wards)},C=${JSON.stringify(colour)},P=${JSON.stringify(pts.map(p=>p.map(Math.round)))},X=${JSON.stringify({water:ctx.water,main:ctx.main,parks:ctx.parks})};
const c=document.getElementById('c').getContext('2d');let a=1e9,b=1e9,d=-1e9,e=-1e9;for(const k in W)for(const ring of W[k])for(const [x,y] of ring){a=Math.min(a,x);b=Math.min(b,y);d=Math.max(d,x);e=Math.max(e,y)}
const s=Math.min(640/(d-a),600/(e-b)),ox=440+(720-(d-a)*s)/2-a*s,oy=15+(600-(e-b)*s)/2-b*s;c.setTransform(s,0,0,s,ox,oy);
const shape=new Path2D;for(const k in W){const p=new Path2D;for(const ring of W[k]){ring.forEach(([x,y],i)=>i?p.lineTo(x,y):p.moveTo(x,y));p.closePath()}c.fillStyle=C[k];c.fill(p,'evenodd');shape.addPath(p)}
c.save();c.clip(shape,'evenodd');c.fillStyle='#c9d7e6';c.fill(new Path2D(X.water));c.strokeStyle='#ffffff66';c.lineWidth=1.2/s;c.stroke(new Path2D(X.main));c.restore();
c.strokeStyle='#fff';c.lineWidth=1.6/s;c.lineJoin='round';c.stroke(shape);
for(const [x,y] of P){c.beginPath();c.arc(x,y,4.2/s,0,7);c.fillStyle='#1D426F';c.fill();c.lineWidth=1.3/s;c.strokeStyle='#fff';c.stroke()}
document.title='done'</script>`;
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1200,height:630},deviceScaleFactor:1});await p.setContent(html);await p.waitForFunction(()=>document.title==='done');
 await p.screenshot({path:path.join(T,'preview.png')});await b.close();console.log('preview.png redrawn with '+D.churches.length+' listings')})();
