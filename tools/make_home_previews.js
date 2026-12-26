// Redraws the home-page preview images (previews/<city>.png, 1200 x 630) in the London style:
// "ChurchMaps", city name, area count, "N mapped" dot, legend title and Lower/Higher ramp on the left,
// the map's own default area colours and church points on the right, short attribution at the bottom.
// Counts and colours are read from each live map page, so nothing is typed by hand.
// Works for maps built on the London/NYC page template (D.nta, D.cong, ntaLayer).
// Run from the repository root while it is served on port 8765:
//   python3 -m http.server 8765 &  node tools/make_home_previews.js [city ...]
// It also records what each image says in previews/previews.json, so a stale image can be caught:
//   node tools/make_home_previews.js --check [city ...]   (reads the live pages, draws nothing, exits 1 if a count changed)
// Then reduce colours: python3 -c "from PIL import Image;import sys;[Image.open(p).convert('RGB').quantize(128).save(p,optimize=True) for p in sys.argv[1:]]" previews/*.png
const {chromium}=require('playwright'),path=require('path');
const ROOT=path.join(__dirname,'..');
const CITIES={
 nyc:{page:'nyc/',name:'New York City',areas:'197 neighbourhoods',legend:'Foreign-born share',attr:'NYC DCP · U.S. Census Bureau, ACS 2020–24 · © OpenStreetMap contributors'},
 singapore:{page:'singapore/',name:'Singapore',areas:'332 subzones',legend:'Church Presence Gap Index',attr:'SingStat · URA · Commissioner of Charities · © OpenStreetMap contributors'},
 sydney:{page:'sydney/',name:'Sydney',areas:'359 local areas',legend:'Church Presence Gap Index',attr:'ABS (CC BY 4.0) · ACNC · © OpenStreetMap contributors',resOnly:true},
 seoul:{page:'seoul/',name:'Seoul',areas:'425 dongs',legend:'Church Presence Gap Index',attr:'Seoul Metropolitan Government · church directories · © OpenStreetMap contributors'},
 paris:{page:'paris/',name:'Paris',areas:'2,752 neighbourhoods',legend:'Church Presence Gap Index',attr:'INSEE · IGN · Île-de-France Mobilités · © OpenStreetMap contributors'},
 frankfurt:{page:'frankfurt/',name:'Frankfurt',areas:'Rhine-Main · 587 areas',legend:'Church Presence Gap Index',attr:'Zensus 2022 · BKG · Wikidata · © OpenStreetMap contributors'},
 geneva:{page:'geneva/',name:'Grand Genève',areas:'224 communes and sectors',legend:'Church Presence Gap Index',attr:'FSO · OCSTAT · swisstopo · INSEE · IGN · © OpenStreetMap contributors'},
 jakarta:{page:'jakarta/',name:'Jakarta',areas:'267 kelurahan',legend:'Church Presence Gap Index',attr:'Satu Data Jakarta · Jakarta Satu · © OpenStreetMap contributors',bounds:[[-6.375,106.68],[-6.085,106.98]]},
 bangkok:{page:'bangkok/',name:'Bangkok',areas:'169 subdistricts',legend:'Church Presence Gap Index',attr:'NSO 2025 Census · WorldPop · Overture Maps · © OpenStreetMap contributors'},
 brussels:{page:'brussels/',name:'Brussels',areas:'145 neighbourhoods',legend:'Church Presence Gap Index',attr:'Statbel · IBSA/perspective.brussels · Eurostat · WorldPop · CACPE · © OpenStreetMap contributors'},
 amsterdam:{page:'amsterdam/',name:'Amsterdam',size:66,areas:'110 districts',legend:'Church Presence Gap Index',attr:'CBS · Kadaster/PDOK · church lists · © OpenStreetMap contributors'},
 santiago:{page:'santiago/',name:'Santiago',areas:'1,660 census zones',legend:'Church Presence Gap Index',dotR:1.1,noStroke:true,bounds:[[-33.68,-70.86],[-33.21,-70.42]],attr:'INE Censo 2024 · Archdiocese of Santiago · GCatholic · Overture Maps · © OpenStreetMap contributors'},
 bogota:{page:'bogota/',name:'Bogotá',areas:'1,230 cadastral sectors',legend:'Church Presence Gap Index',dotR:1.1,noStroke:true,bounds:[[4.46,-74.23],[4.84,-73.99]],attr:'DANE Census 2018 · Catastro/IDECA · Archdiocese of Bogotá · Overture Maps · © OpenStreetMap contributors'},
 caracas:{page:'caracas/',name:'Caracas',areas:'731 small areas',legend:'Church Presence Gap Index',dotR:1.3,noStroke:true,bounds:[[10.38,-67.08],[10.56,-66.72]],attr:'INE Census 2011 · Kontur 2026 · GCatholic · Wikidata · Overture Maps · © OpenStreetMap contributors'},
 havana:{page:'havana/',name:'Havana',areas:'1,344 small areas',legend:'Church Presence Gap Index',dotR:1.4,noStroke:true,bounds:[[22.97,-82.50],[23.18,-82.12]],attr:'ONEI 2023 · Kontur 2026 · GCatholic · Wikidata · Overture Maps · © OpenStreetMap contributors'},
 lima:{page:'lima/',name:'Lima',areas:'Lima and Callao · 2,160 areas',legend:'Church Presence Gap Index',dotR:1.1,noStroke:true,bounds:[[-12.52,-77.20],[-11.57,-76.62]],attr:'INEI Censos 2017 and 2025 · Kontur · Archdiocese of Lima · GCatholic · Overture Maps · © OpenStreetMap contributors'},
 'mexico-city':{page:'mexico-city/',name:'Mexico City',areas:'2,453 neighbourhoods',legend:'Church Presence Gap Index',attr:'INEGI (Census 2020, DENUE, Marco Geoestadístico) · © OpenStreetMap contributors'},
 auckland:{page:'auckland/',name:'Auckland',areas:'626 statistical areas',legend:'Church Presence Gap Index',attr:'Stats NZ 2023 Census · NZDep2023 · Charities Register · church lists · © OpenStreetMap contributors'},
 dublin:{page:'dublin/',name:'Dublin',areas:'322 electoral divisions',legend:'Church Presence Gap Index',attr:'CSO Census 2022 · Tailte Éireann · church lists · © OpenStreetMap contributors'},
 lisbon:{page:'lisbon/',name:'Lisbon',areas:'118 parishes',legend:'Church Presence Gap Index',attr:'INE (Census 2021) · GCatholic.org · Overture Maps · © OpenStreetMap contributors'},
 madrid:{page:'madrid/',name:'Madrid',areas:'131 neighbourhoods',legend:'Church Presence Gap Index',attr:'Ayuntamiento de Madrid · INE · Archdiocese · RER · © OpenStreetMap contributors'},
 'buenos-aires':{page:'buenos-aires/',name:'Buenos Aires',areas:'1,376 census tracts',legend:'Church Presence Gap Index',attr:'INDEC Census 2022 · GCatholic.org · Secretaría de Culto · Overture Maps · © OpenStreetMap contributors'},
 milan:{page:'milan/',name:'Milan',areas:'88 neighbourhoods',legend:'Church Presence Gap Index',attr:'Comune di Milano open data · MEF · Archdiocese of Milan · © OpenStreetMap contributors'},
 istanbul:{page:'istanbul/',name:'Istanbul',areas:'963 neighbourhoods',legend:'Distance to a church',attr:'TÜİK via citypopulation.de · TeK · © OpenStreetMap contributors',resOnly:true},
 toronto:{page:'toronto/',name:'Toronto',areas:'158 neighbourhoods',legend:'Church Presence Gap Index',attr:'City of Toronto · Statistics Canada · CRA · © OpenStreetMap contributors'},
 manila:{page:'manila/',name:'Manila',areas:'1,710 barangays',legend:'Church Presence Gap Index',attr:'PSA Census 2020 via HDX · GCatholic.org · Overture Maps · © OpenStreetMap contributors'},
 'kuala-lumpur':{page:'kuala-lumpur/',name:'Kuala Lumpur',size:58,areas:'52 constituencies',legend:'Church Presence Gap Index',attr:'DOSM (CC BY 4.0) · WorldPop · church directories · © OpenStreetMap contributors'},
 luxembourg:{page:'luxembourg/',name:'Luxembourg',size:74,areas:'99 communes · 24 quartiers',legend:'Church Presence Gap Index',attr:'STATEC · Ville de Luxembourg · ACT · Wikidata · © OpenStreetMap contributors'},
 vienna:{page:'vienna/',name:'Vienna',areas:'250 census districts',legend:'Church Presence Gap Index',attr:'Stadt Wien – data.wien.gv.at (CC BY 4.0) · Wikidata · © OpenStreetMap contributors'},
 lagos:{page:'lagos/',name:'Lagos',areas:'376 wards',legend:'Church Presence Gap Index',dotR:1.2,noStroke:true,attr:'WorldPop · GRID3 · Archdiocese of Lagos · Overture Maps · © OpenStreetMap contributors'},
 mumbai:{page:'mumbai/',name:'Mumbai',areas:'227 electoral wards',legend:'Church Presence Gap Index',attr:'Census of India 2011 · DataMeet · Archdiocese of Bombay · © OpenStreetMap contributors'},
 'sao-paulo':{page:'sao-paulo/',name:'São Paulo',areas:'96 districts',legend:'Church Presence Gap Index',dotR:.9,noStroke:true,attr:'IBGE Census 2022 · GeoSampa · Overture Maps · © OpenStreetMap contributors'},
 doha:{page:'doha/',name:'Doha',areas:'91 census zones · all of Qatar',legend:'Road distance to a church',dot:n=>'1 church site',dotR:7,attr:'Qatar Planning and Statistics Authority · citypopulation.de · © OpenStreetMap contributors',resOnly:true},
 dubai:{page:'dubai/',name:'Dubai',areas:'222 communities',legend:'Road distance to a church',dot:n=>'2 church sites',dotR:7,attr:'Dubai Statistics Center · Dubai Municipality · © OpenStreetMap contributors',resOnly:true},
 stockholm:{page:'stockholm/',name:'Stockholm',areas:'127 areas · 11 districts',legend:'Church Presence Gap Index',attr:'SCB (Statistics Sweden) · Wikidata · Overture Maps · © OpenStreetMap contributors'},
 oslo:{page:'oslo/',name:'Oslo',areas:'98 sub-districts · 15 districts',legend:'Church Presence Gap Index',attr:'Oslo kommune · SSB · Kirkesøk · Brønnøysund · Overture Maps · © OpenStreetMap contributors'},
 copenhagen:{page:'copenhagen/',name:'Copenhagen',areas:'128 parishes · 17 municipalities',legend:'Church Presence Gap Index',bounds:[[55.55,11.93],[55.81,12.80]],attr:'Statistics Denmark · Ministry of Church Affairs · migrantmenigheder.dk · SDFI · © OpenStreetMap contributors'},
 helsinki:{page:'helsinki/',name:'Helsinki',areas:'147 areas · 8 districts',bounds:[[60.14,24.82],[60.30,25.26]],legend:'Church Presence Gap Index',attr:'City of Helsinki · Wikidata · Overture Maps · © OpenStreetMap contributors'},
 prague:{page:'prague/',name:'Prague',areas:'131 areas · 22 districts',legend:'Church Presence Gap Index',attr:'ČSÚ · ČÚZK · Archdiocese of Prague · Overture Maps · © OpenStreetMap contributors'},
 athens:{page:'athens/',name:'Athens',areas:'102 areas · Attica',bounds:[[37.62,23.08],[38.36,24.14]],legend:'Church Presence Gap Index',attr:'ELSTAT 2021 census · Eurostat census grid · Overture Maps · Wikidata · © OpenStreetMap contributors'},
 kyiv:{page:'kyiv/',name:'Kyiv',areas:'107 areas · 10 districts',legend:'Church Presence Gap Index',attr:'Derzhstat · WorldPop · Wikipedia list of Kyiv churches · Overture Maps · © OpenStreetMap contributors'},
 bucharest:{page:'bucharest/',name:'Bucharest',areas:'133 areas · 6 sectors and Ilfov',legend:'Church Presence Gap Index',attr:'INS · Eurostat census grid · Archdiocese of Bucharest · CIMEC · Overture Maps · © OpenStreetMap contributors'},
 budapest:{page:'budapest/',name:'Budapest',areas:'203 neighbourhoods',legend:'Church Presence Gap Index',attr:'KSH · Eurostat census grid · miserend.hu · church lists · Overture Maps · © OpenStreetMap contributors'},
 warsaw:{page:'warsaw/',name:'Warsaw',areas:'143 areas · 18 districts',legend:'Church Presence Gap Index',attr:'GUS · Archdiocese of Warsaw · Wikidata · © OpenStreetMap contributors'},
 almaty:{page:'almaty/',name:'Almaty',areas:'143 areas · 8 city districts',legend:'Church Presence Gap Index',attr:'Almaty Department of Religious Affairs · Bureau of National Statistics · Overture Maps · © OpenStreetMap contributors'},
 moscow:{page:'moscow/',name:'Moscow',areas:'132 districts · 12 okrugs',legend:'Church Presence Gap Index',attr:'Rosstat via citypopulation.de · Moscow City Diocese · Wikidata · © OpenStreetMap contributors'},
 taipei:{page:'taipei/',name:'Taipei',areas:'1,495 villages',bounds:[[24.86,121.32],[25.24,121.74]],legend:'Church Presence Gap Index',attr:'MOI · MOF · CCNDA · GCatholic · © OpenStreetMap contributors'},
 johannesburg:{page:'johannesburg/',name:'Johannesburg',size:66,areas:'135 wards',legend:'Church Presence Gap Index',attr:'Stats SA Census 2011 · 2022 · Kontur · Overture Maps · © OpenStreetMap contributors'},
 'dar-es-salaam':{page:'dar-es-salaam/',name:'Dar es Salaam',areas:'102 wards',legend:'Church Presence Gap Index',attr:'NBS Census 2022 · WorldPop · GCatholic · Overture Maps · © OpenStreetMap contributors',bounds:[[-7.15,39.03],[-6.58,39.50]]},
 accra:{page:'accra/',name:'Accra',areas:'583 areas · 29 districts',legend:'Church Presence Gap Index',attr:'GSS Census 2021 · WorldPop · Overture Maps · © OpenStreetMap contributors',bounds:[[5.50,-0.40],[5.78,0.05]]},
 kampala:{page:'kampala/',name:'Kampala',areas:'96 parishes',legend:'Church Presence Gap Index',attr:'UBOS Census 2024 · WorldPop · Overture Maps · © OpenStreetMap contributors',bounds:[[0.235,32.52],[0.405,32.67]]},
 nairobi:{page:'nairobi/',name:'Nairobi',areas:'85 wards',legend:'Church Presence Gap Index',attr:'KNBS Census 2019 · WorldPop · GCatholic · Overture Maps · © OpenStreetMap contributors',bounds:[[-1.445,36.66],[-1.16,37.11]]},
 luanda:{page:'luanda/',name:'Luanda',areas:'561 areas · 16 municipalities',legend:'Church Presence Gap Index',attr:'INE Angola Census 2024 · OCHA COD-AB · WorldPop · Meta RWI · GCatholic · Overture Maps · © OpenStreetMap contributors',bounds:[[-9.17,12.98],[-8.72,13.45]]},
 kinshasa:{page:'kinshasa/',name:'Kinshasa',areas:'404 health areas',legend:'Church Presence Gap Index',attr:'GRID3 · WorldPop · Meta RWI · Overture Maps · © OpenStreetMap contributors',bounds:[[-4.56,15.15],[-4.30,15.52]]},
 jerusalem:{page:'jerusalem/',name:'Jerusalem',size:80,areas:'200 census areas · 28 quarters',legend:'No listed church within 15 min walk',attr:'Israel CBS Census 2022 · WorldPop · Overture Maps · © OpenStreetMap contributors',bounds:[[31.695,35.10],[31.895,35.27]]},
 'addis-ababa':{page:'addis-ababa/',name:'Addis Ababa',size:74,areas:'116 woredas · 11 sub-cities',legend:'Church Presence Gap Index',attr:'WorldPop · SSGI · Meta RWI · Overture Maps · © OpenStreetMap contributors',bounds:[[8.83,38.64],[9.10,38.91]]},
 cairo:{page:'cairo/',name:'Cairo',areas:'445 shiakhas · 64 districts',legend:'Church Presence Gap Index',attr:'WorldPop · CAPMAS/OCHA · Meta RWI · Overture Maps · © OpenStreetMap contributors',bounds:[[29.86,31.05],[30.20,31.55]]},
 yangon:{page:'yangon/',name:'Yangon',areas:'655 wards',legend:'No church in 15-min walk',attr:'DoP/OCHA · MIMU · WorldPop · Overture Maps · © OpenStreetMap contributors',bounds:[[16.76,96.04],[17.02,96.28]]},
 baghdad:{page:'baghdad/',name:'Baghdad',size:80,areas:'517 areas',legend:'No church in 15-min walk',attr:'WorldPop · Overture Maps · © OpenStreetMap contributors',bounds:[[33.22,44.28],[33.42,44.52]]},
 karachi:{page:'karachi/',name:'Karachi',areas:'184 union councils',legend:'No church in 15-min walk',attr:'WorldPop · Alhasan Systems · Meta RWI · Overture Maps · © OpenStreetMap contributors',bounds:[[24.80,66.92],[25.06,67.25]]},
 casablanca:{page:'casablanca/',name:'Casablanca',size:80,areas:'33 areas',legend:'Road distance to a church',dot:n=>n+' recognised church buildings',dotR:6,attr:'HCP RGPH 2024 · WorldPop · Meta RWI · Archdiocese of Rabat · © OpenStreetMap contributors',resOnly:true},
 niamey:{page:'niamey/',name:'Niamey',areas:'160 quartiers and villages',legend:'Road distance to a church',dot:n=>n+' churches shown',dotR:5,attr:'WorldPop · Meta RWI · Archdiocese of Niamey · GCatholic · © OpenStreetMap contributors',resOnly:true},
 tunis:{page:'tunis/',name:'Tunis',areas:'332 areas',legend:'Road distance to a church',dot:n=>n+' open church buildings',dotR:6,attr:'WorldPop · Meta RWI · Archdiocese of Tunis · Wikipedia · © OpenStreetMap contributors',resOnly:true},
 algiers:{page:'algiers/',name:'Algiers',areas:'57 communes',legend:'Road distance to a church',dot:n=>n+' open church buildings',dotR:6,attr:'WorldPop · Meta RWI · Wikipedia · GCatholic · © OpenStreetMap contributors',resOnly:true},
 dhaka:{page:'dhaka/',name:'Dhaka',areas:'110 areas · 41 thanas',legend:'Church Presence Gap Index',attr:'BBS Census 2022 · WorldPop · Meta RWI · GCatholic · Overture Maps · © OpenStreetMap contributors',bounds:[[23.67,90.33],[23.90,90.51]]},
 khartoum:{page:'khartoum/',name:'Khartoum',size:70,areas:'614 areas',legend:'Walk to nearest church',attr:'WorldPop · OCHA · GCatholic · Overture Maps · © OpenStreetMap contributors',bounds:[[15.42,32.40],[15.76,32.70]]},
 'phnom-penh':{page:'phnom-penh/',name:'Phnom Penh',size:70,areas:'105 sangkats',legend:'Church Presence Gap Index',attr:'OCHA COD-AB · NIS · WorldPop · Overture Maps · © OpenStreetMap contributors'},
 'ho-chi-minh-city':{page:'ho-chi-minh-city/',name:'Ho Chi Minh City',size:52,areas:'168 wards and communes',legend:'Church Presence Gap Index',attr:'WorldPop · GCatholic · Overture Maps · © OpenStreetMap contributors',bounds:[[10.35,105.95],[11.35,107.6]]},
 tehran:{page:'tehran/',name:'Tehran',areas:'374 neighbourhoods',legend:'Distance to a church',attr:'WorldPop · Wikidata · © OpenStreetMap contributors',bounds:[[35.55,50.98],[35.85,51.62]]},
 riyadh:{page:'riyadh/',name:'Riyadh',areas:'189 districts',legend:'Road distance to a church',dot:n=>'0 public churches',attr:'GASTAT Census 2022 · Kontur · Saudi National Address · © OpenStreetMap contributors',resOnly:true},
 sanaa:{page:'sanaa/',name:'Sana’a',areas:'473 areas · 10 districts',legend:'Residents per km²',dot:n=>'0 public churches',attr:'Yemen Population Taskforce 2025 · OCHA · WorldPop · © OpenStreetMap contributors',resOnly:true},
 kabul:{page:'kabul/',name:'Kabul',areas:'22 districts · 1,278 cells',legend:'Road distance to a church',dot:n=>'0 public churches',attr:'WorldPop R2025A · NSIA · © OpenStreetMap contributors',resOnly:true},
};
const RAMP=['#ffffcc','#ffeda0','#fed976','#feb24c','#fd8d3c','#fc4e2a','#bd0026','#800026'];
async function grab(page,cfg){
 await page.goto('http://localhost:8765/'+cfg.page,{waitUntil:'load'});await page.waitForTimeout(800);
 return page.evaluate(()=>{const polys=[];ntaLayer.eachLayer(l=>{const ll=l.getLatLngs();const rings=[];
  const walk=a=>{if(a.length&&a[0].lat!=null)rings.push(a.map(p=>[+p.lng.toFixed(5),+p.lat.toFixed(5)]));else a.forEach(walk)};walk(ll);
  polys.push({c:l.options.fillColor,r:rings})});
  return {polys,pts:D.cong.filter(c=>c.la!=null).map(c=>[c.lo,c.la]),all:D.cong.length}});
}
function html(cfg,d){
 const pinned=d.pts.length,dot=cfg.dot?cfg.dot(pinned):pinned.toLocaleString('en-GB')+' mapped';
 const size=cfg.size||(cfg.name.length<=8?92:cfg.name.length<=10?80:62);
 return `<!doctype html><meta charset="utf-8"><style>body{margin:0;background:#eef0f5;font-family:"DejaVu Sans",Verdana,sans-serif;color:#17192a}
canvas{position:absolute;left:0;top:0}.t{position:absolute;left:45px}</style><canvas id="c" width="1200" height="630"></canvas>
<div class="t" style="top:88px;font-size:30px;font-weight:700">ChurchMaps</div>
<div class="t" style="top:${128+(92-size)/2}px;font-size:${size}px;font-weight:700;color:#3b2a8c;letter-spacing:-2px;white-space:nowrap">${cfg.name}</div>
<div class="t" style="top:243px;font-size:37px;color:#4a4e69">${cfg.areas}</div>
<div class="t" style="top:353px;font-size:31px"><span style="display:inline-block;width:22px;height:22px;border-radius:50%;background:#3b2a8c;margin-right:15px"></span>${dot}</div>
<div class="t" style="top:418px;font-size:29px">${cfg.legend}</div><div class="t" style="top:463px;display:flex">${RAMP.map(s=>`<i style="width:37px;height:18px;background:${s}"></i>`).join('')}</div>
<div class="t" style="top:492px;font-size:23px;width:296px;display:flex;justify-content:space-between"><span>Lower</span><span>Higher</span></div>
<div class="t" style="top:594px;font-size:16px;color:#4a4e69">${cfg.attr}</div>
<script>const P=${JSON.stringify(cfg.resOnly?d.polys.filter(p=>p.c!=='#d4d7de'&&p.c!=='#f4f2ec'):d.polys)},Q=${JSON.stringify(d.pts)},B=${JSON.stringify(cfg.bounds||null)};
const c=document.getElementById('c').getContext('2d');let a=1e9,b=1e9,dd=-1e9,e=-1e9;
const lat0=B?(B[0][0]+B[1][0])/2:null;
if(B){a=B[0][1];dd=B[1][1];b=B[0][0];e=B[1][0]}else for(const p of P)for(const r of p.r)for(const [x,y] of r){a=Math.min(a,x);dd=Math.max(dd,x);b=Math.min(b,y);e=Math.max(e,y)}
const k=Math.cos((b+e)/2*Math.PI/180),X=x=>x*k,Y=y=>-y;
const w=(dd-a)*k,h=e-b,s=Math.min(690/w,590/h),ox=475+(690-w*s)/2-X(a)*s,oy=20+(590-h*s)/2-Y(e)*s;
c.save();c.beginPath();c.rect(460,0,740,630);c.clip();c.setTransform(s,0,0,s,ox,oy);
const shape=new Path2D;for(const p of P){const q=new Path2D;for(const r of p.r){r.forEach(([x,y],i)=>i?q.lineTo(X(x),Y(y)):q.moveTo(X(x),Y(y)));q.closePath()}c.fillStyle=p.c;c.fill(q,'evenodd');shape.addPath(q)}
c.strokeStyle='#fff';c.lineWidth=1.1/s;c.lineJoin='round';c.stroke(shape);
const R=${cfg.dotR||0}||Math.max(1.7,Math.min(4.2,4.2/Math.sqrt(Q.length/450)));
for(const [x,y] of Q){c.beginPath();c.arc(X(x),Y(y),R/s,0,7);c.fillStyle='#3b2a8c';c.fill();if(!${!!cfg.noStroke}){c.lineWidth=(R>2.5?1.3:.7)/s;c.strokeStyle='#fff';c.stroke()}}
c.restore();
document.title='done'</script>`;
}
const MANIFEST=path.join(ROOT,'previews','previews.json'),fs=require('fs');
(async()=>{const args=process.argv.slice(2),check=args.includes('--check'),ids=args.filter(a=>a!=='--check');
 const list=ids.length?ids:Object.keys(CITIES);const bad=ids.filter(id=>!CITIES[id]);if(bad.length){console.error('Unknown city:',bad.join(' '));process.exit(2)}
 const man=fs.existsSync(MANIFEST)?JSON.parse(fs.readFileSync(MANIFEST,'utf8')):{};const stale=[];
 const br=await chromium.launch();
 for(const id of list){const cfg=CITIES[id];const p=await br.newPage({viewport:{width:1200,height:630},deviceScaleFactor:1});
  await p.route(/^https?:\/\/(?!localhost)/,r=>r.abort());const d=await grab(p,cfg);
  const pinned=d.pts.length,said={dot:cfg.dot?cfg.dot(pinned):pinned.toLocaleString('en-GB')+' mapped',areas:cfg.areas,mapped:pinned,listings:d.all};
  if(check){const was=man[id];
   if(!was)stale.push(id+': no entry in previews/previews.json');
   else if(was.dot!==said.dot||was.areas!==said.areas)stale.push(`${id}: image says "${was.dot}, ${was.areas}", page now gives "${said.dot}, ${said.areas}"`);
   await p.close();continue}
  const q=await br.newPage({viewport:{width:1200,height:630},deviceScaleFactor:1});await q.setContent(html(cfg,d));await q.waitForFunction(()=>document.title==='done');
  await q.screenshot({path:path.join(ROOT,'previews',id+'.png')});man[id]=said;console.log(id,pinned,'mapped of',d.all);await p.close();await q.close()}
 await br.close();
 if(check){if(stale.length){console.error('Share images out of date (redraw with node tools/make_home_previews.js <city>):\n  '+stale.join('\n  '));process.exit(1)}
  console.log('share images match their maps:',list.length,'checked');return}
 const sorted={};for(const k of Object.keys(man).sort())sorted[k]=man[k];fs.writeFileSync(MANIFEST,JSON.stringify(sorted,null,1)+'\n')})();
