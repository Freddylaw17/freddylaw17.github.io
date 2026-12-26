;
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const LOC='en-GB',LANG='en';const DEN=Object.fromEntries(D.fam.map(f=>[f[0],[f[1],f[2]]]));
const BORO=[...new Set(D.nta.features.filter(f=>f.properties.res).map(f=>f.properties.b))].sort();
const RAMPS={cb:['#ffffcc','#ffeda0','#fed976','#feb24c','#fd8d3c','#fc4e2a','#bd0026','#800026'],mono:['#f2f0f7','#dadaeb','#bcbddc','#9e9ac8','#807dba','#6a51a3','#54278f','#3f007d']};
const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Three parts, each ranked 0–100 across the '+D.gap.n.toLocaleString(LOC)+' areas with 1,000 or more residents, then averaged: need (social assistance rate in Switzerland, poverty rate in France, each ranked within its own country), residents per church within a 15-minute walk, and population growth. Higher = a larger gap. Neither country counts religion by commune, so there is no “not Christian” part. Tap an area for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap path network: 1,200 m on foot from homes to churches on this map. Blank where no resident can reach any church in 15 minutes','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','1,200 m on foot along OpenStreetMap streets and paths, from residents placed on their residential buildings, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the area, latest residents. The list is incomplete: read it with the walk measures','Churches and access'],
 pop:['Residents (Switzerland 2025, France 2022)','','Swiss Federal Statistical Office STATPOP and OCSTAT Geneva (end of 2025); INSEE census 2022','People'],
 u15:['Aged under 15','%','STATPOP / OCSTAT 2025; INSEE census 2022','People'],o65:['Aged 65 or over','%','STATPOP / OCSTAT 2025; INSEE census 2022','People'],
 etr:['Foreign nationals (Swiss side only)','%','STATPOP / OCSTAT 2025. Not shown for French communes. Shown to help churches serve newcomers; not a measure of religion or of need','People'],
 sa:['Social assistance rate (Swiss side)','%','Swiss Federal Statistical Office, regional portraits (rate for 2019). The City of Geneva rate is not published by sector, so all city sectors carry the city figure; small communes without a figure carry their district or canton average (marked)','Need'],
 pov:['Poverty rate (French side, 60% of median income)','%','INSEE Filosofi 2021. Where INSEE withholds the figure for a small commune, the average of its intercommunality is used and marked','Need'],
 med:['Median disposable income per consumption unit, per year (French side)','€','INSEE Filosofi 2021','Need'],
 chg:['Residents, average change per year','%','Switzerland 2015–2025 (STATPOP, OCSTAT); France 2011–2022 (INSEE censuses). Average yearly change, compounded','Growth']};
const PCT=new Set(['beyond','u15','o65','etr','sa','pov','chg']),SURVEY=new Set();const N1=new Intl.NumberFormat(LOC,{minimumFractionDigits:1,maximumFractionDigits:1}),N0=new Intl.NumberFormat(LOC,{maximumFractionDigits:0});
const S={view:'map',tier:'',den:'',bor:'',lang:'',prec:'',q:'',sort:'n',m:'gap',m2:'',cc:false,sch:'cb',unit:'nta',pts:'auto',dot:'auto',force:false,cls:null,sel:null,limit:60};
const fmt=(k,v)=>v==null?(k=='ppc'?'no listed church within a 15-minute walk':'no figure'):k=='med'?'€'+N0.format(Math.round(v/10)*10):k=='pop'?N0.format(Math.round(v)):k=='ppc'?(v>=50000?'50,000 or more':N0.format(Math.round(v))):k=='chg'?(v>0?'+':'')+N1.format(v)+'%':PCT.has(k)?N1.format(v)+'%':N1.format(v);
const NT=D.nta.features.map(f=>f.properties);const ntaByName=Object.fromEntries(NT.map(n=>[n.n,n]));

D.cong.forEach(c=>{c.L=c.lt||[]});
$('#ntot').textContent=D.cong.length.toLocaleString(LOC);$('#nd').textContent=D.cong.filter(c=>c.ti=='d').length.toLocaleString(LOC);$('#ns').textContent=D.cong.filter(c=>c.ti=='s').length.toLocaleString(LOC);

/* ---------- planning-area figures (residents-weighted mean of subzone values) */
const BV={};BORO.forEach(b=>{BV[b]={};Object.keys(MEAS).forEach(k=>{if(k=='none')return;let s=0,w=0;NT.forEach(n=>{if(n.b!=b||!n.res)return;const a=n.m[k],p=n.m.pop[0];if(a&&a[0]!=null&&a[2]&&p){if(k=='pop'){s+=a[0];w=1}else{s+=a[0]*p;w+=p}}});BV[b][k]=w?s/w:null})});

/* ---------- map */
const SGB=[[45.97,5.80],[46.50,6.55]];
const map=L.map('map',{zoomControl:false,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[45.70,5.30],[46.80,7.05]],minZoom:9});
L.control.zoom({position:'bottomright'}).addTo(map);map.attributionControl.setPrefix('');
map.attributionControl.addAttribution('Data: Swiss Federal Statistical Office, OCSTAT Geneva, swisstopo, INSEE (census 2022, Filosofi 2021, Sirene), IGN, © OpenStreetMap contributors (ODbL)');
['psat','pnta','pbor','ppts'].forEach((p,i)=>{map.createPane(p).style.zIndex=300+i*20});map.createPane('plyr').style.zIndex=350;map.getPane('pbor').style.pointerEvents='none';
const sat=L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',{pane:'psat',maxZoom:19,attribution:'Imagery © Esri, Maxar, Earthstar Geographics'});
let breaks=[],vals=[];
function cols(){const r=RAMPS[S.sch];return S.unit=='bor'?[r[0],r[2],r[4],r[6],r[7]].slice(0,breaks.length+1):r}
function valOf(n){if(S.m=='none')return null;if(S.unit=='bor')return BV[n.b][S.m];const a=n.m[S.m];return a&&a[2]&&a[0]!=null?a[0]:null}
function classOf(v){let c=0;for(const b of breaks)if(v>=b)c++;return c}
let Q2=null;
function nv(n,k){const a=n.m[k];return n.res&&a&&a[2]&&a[0]!=null?a[0]:null}
function both(){Q2=null;if(!S.m2||S.m=='none'||S.m2==S.m||S.unit!='nta')return;const P=NT.map(n=>[nv(n,S.m),nv(n,S.m2),n]).filter(p=>p[0]!=null&&p[1]!=null);if(P.length<20)return;
  const q=i=>{const s=P.map(p=>p[i]).sort((a,b)=>a-b);return s[Math.floor(s.length*.75)]},qa=q(0),qb=q(1);
  const rk=i=>{const o=P.map((p,j)=>[p[i],j]).sort((a,b)=>a[0]-b[0]),r=[];for(let a=0;a<o.length;){let b=a;while(b+1<o.length&&o[b+1][0]==o[a][0])b++;for(let c=a;c<=b;c++)r[o[c][1]]=(a+b)/2;a=b+1}return r},ra=rk(0),rb=rk(1);
  const mean=x=>x.reduce((s,v)=>s+v,0)/x.length,ma=mean(ra),mb=mean(rb);let sab=0,saa=0,sbb=0;ra.forEach((v,i)=>{sab+=(v-ma)*(rb[i]-mb);saa+=(v-ma)**2;sbb+=(rb[i]-mb)**2});
  Q2={P,qa,qb,rs:sab/Math.sqrt(saa*sbb),hi:new Set(P.filter(p=>p[0]>=qa&&p[1]>=qb).map(p=>p[2].id))}}
function outlined(n){return (Q2&&Q2.hi.has(n.id))||(S.cc&&n.cc=='l'&&S.unit=='nta')}
function front(){NT.forEach(n=>{if(outlined(n)&&n._l)n._l.bringToFront()})}
function scatter(){const W=250,H=120,p=6,a=Q2.P.map(x=>x[0]),b=Q2.P.map(x=>x[1]),a0=Math.min(...a),a1=Math.max(...a),b0=Math.min(...b),b1=Math.max(...b);
  const X=v=>p+(W-2*p)*(v-a0)/((a1-a0)||1),Y=v=>H-p-(H-2*p)*(v-b0)/((b1-b0)||1);
  return '<svg viewBox="0 0 '+W+' '+H+'" width="100%" role="img" aria-label="Each dot is an area: first measure left to right, second measure bottom to top" style="background:#f6f7fa;border:1px solid var(--line);border-radius:4px;margin-top:6px">'+
   '<line x1="'+X(Q2.qa)+'" y1="0" x2="'+X(Q2.qa)+'" y2="'+H+'" stroke="#c3c7d3" stroke-dasharray="3 3"/><line x1="0" y1="'+Y(Q2.qb)+'" x2="'+W+'" y2="'+Y(Q2.qb)+'" stroke="#c3c7d3" stroke-dasharray="3 3"/>'+
   Q2.P.map(x=>'<circle cx="'+X(x[0]).toFixed(1)+'" cy="'+Y(x[1]).toFixed(1)+'" r="2.4" fill="'+(Q2.hi.has(x[2].id)?'#17192a':'#8a8fa3')+'"/>').join('')+'</svg>'}
function ntaStyle(f){const n=f.properties,satOn=$('#xbase').value=='sat';let fill='#f4f2ec',op=satOn?.45:1;
  if(!n.res){fill='#d4d7de';if($('#xnp').checked)op=.35}
  else if(S.m!='none'){const v=valOf(n);if(v==null)fill='#f4f2ec';else{const c=classOf(v);fill=cols()[c];if(S.cls!=null&&S.cls!=c)op=.15}}
  const o=outlined(n);return {pane:'pnta',fillColor:fill,fillOpacity:op,color:o?'#17192a':'#fff',weight:o?2.6:.7,opacity:o?1:.9}}
const ntaLayer=L.geoJSON(D.nta,{style:ntaStyle,onEachFeature:(f,l)=>{l.bindTooltip(()=>{const n=f.properties,v=valOf(n);return '<b>'+esc(n.n)+'</b>'+(S.m!='none'&&n.res?'<br>'+esc(MEAS[S.m][0])+': '+(v==null?'too uncertain to show':fmt(S.m,v)):'')},{sticky:true,direction:'top',opacity:.95});
  l.on('click',()=>openNta(f.properties,l));l.on('mouseover',()=>l.setStyle({color:'#17192a',weight:2}));l.on('mouseout',()=>{ntaLayer.resetStyle(l);front()});f.properties._l=l}}).addTo(map);
const borLayer=L.geoJSON({type:'FeatureCollection',features:D.boro},{pane:'pbor',style:{fill:false,color:'#17192a',weight:1.6,opacity:.85},interactive:false}).addTo(map);
const labLayer=L.layerGroup();
borLayer.eachLayer(l=>{const n=l.feature.properties.n,c=l.feature.properties.c||l.getBounds().getCenter();
  L.marker(c,{pane:'pbor',interactive:false,icon:L.divIcon({className:'blabel',html:esc(n),iconSize:[0,0]})}).addTo(labLayer)});
function labZ(){if(!$('#xlab').checked)return;const z=map.getZoom()>=12;if(z&&!map.hasLayer(labLayer))labLayer.addTo(map);if(!z&&map.hasLayer(labLayer))map.removeLayer(labLayer)}labZ();
const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at the address given by its directory, register or website, geocoded with the Swiss (swisstopo) or French (Base Adresse Nationale) address service. It may be an office rather than the hall where the church meets.',area:'at the centre of its commune, because no public meeting address was found or the registered address is a private home, which is not shown.',none:'not placed on the map.'};
const PLN={building:'church building',address:'directory or register address',area:'commune centre (no public address)',none:'not placed'},TITLE='Grand Genève Churches and Data';
const ptLayer=L.layerGroup();
D.cong.forEach(c=>{if(c.la==null)return;c.mk=L.circleMarker([c.la,c.lo],{pane:'ppts'});c.mk.bindTooltip(esc(c.n),{direction:'top',offset:[0,-4]});c.mk.on('click',e=>{L.DomEvent.stopPropagation(e);openCong(c)})});
const LY=D.lay;
const subLayer=L.layerGroup(LY.lines.map(x=>L.polyline(x.g.map(q=>q.map(p=>[p[1],p[0]])),{pane:'plyr',color:x.c,weight:2.6,opacity:.95,interactive:false})));
const stLayer=L.layerGroup();
function drawSt(){stLayer.clearLayers();const v=$('#xst').value;if(v=='none'){map.removeLayer(stLayer);return}const z=map.getZoom();
  LY.st.forEach(s=>{if(v=='ada'&&!s[4])return;L.circleMarker([s[0],s[1]],{pane:'plyr',radius:z>=13?4.5:z>=11.5?3:2,color:'#17192a',weight:1,fillColor:'#fff',fillOpacity:1}).bindTooltip('<b>'+esc(s[2])+'</b><br>'+esc(s[3]),{direction:'top'}).addTo(stLayer)});stLayer.addTo(map)}
const SCG=['Catholic','Methodist','Anglican','Presbyterian','Seminary'],SCC=['#b23a3a','#2e8b57','#7d3c98','#0f7c86','#17192a'],SCK=['k','m','e','p','y'];
const scLayer=L.layerGroup();
function scShown(s){const v=$('#xsc').value;return v=='c'||SCK[s[3]]==v}
function drawSc(){scLayer.clearLayers();if(!$('#xsc').value){map.removeLayer(scLayer);return}
  LY.sch.forEach(s=>{if(!scShown(s))return;const sem=s[3]==4;L.marker([s[0],s[1]],{pane:'plyr',keyboard:false,icon:L.divIcon({className:'',iconSize:[12,12],iconAnchor:[6,6],html:'<div class="scm'+(sem?' sem':'')+'" style="background:'+SCC[s[3]]+'"></div>'})})
    .bindTooltip('<b>'+esc(s[2])+'</b><br>'+(sem?'Theological college, seminary or Bible school; a registered charity':esc(s[4])+' school · '+esc(s[5])+'<br>'+esc(SCG[s[3]])+' by its name and history')+'<br>Postcode '+esc(s[6]),{direction:'top'}).addTo(scLayer)});scLayer.addTo(map)}
const nhLayer=L.layerGroup(),NHC='#e8890c';
function nhShown(s){return $('#xnh').value=='b'}
function nhR(s){return map.getZoom()>=14?6:map.getZoom()>=12?4:2.5}
function drawNh(){nhLayer.clearLayers();if(!$('#xnh').value){map.removeLayer(nhLayer);return}
  LY.hs.forEach(s=>{if(!nhShown(s))return;L.circleMarker([s[0],s[1]],{pane:'plyr',radius:nhR(s),color:s[4]?NHC:'#fff',weight:s[4]?2:1,fillColor:NHC,fillOpacity:s[4]?.08:.75})
    .bindTooltip('<b>'+esc(s[2])+'</b><br>'+esc(s[3])+' · new station, works under way<br>'+(s[7]?s[7]+' church'+(s[7]>1?'es':'')+' on this map within 500 m':'No church on this map within 500 m (the list is incomplete)'),{direction:'top'}).addTo(nhLayer)});nhLayer.addTo(map)}
const DATA_DATE=(document.querySelector('script[type="application/ld+json"]')?.textContent.match(/"dateModified": "([0-9-]+)"/)||[])[1]||'';
function fdesc(){const a=[['#fd','Family'],['#ft','Evidence'],['#fb','Commune'],['#fl','Language'],['#fp','Placed']].filter(([i])=>$(i)&&$(i).value).map(([i,l])=>l+': '+$(i).selectedOptions[0].textContent);if(S.q)a.push('Search: "'+S.q+'"');return a.length?'Showing '+F.length.toLocaleString(LOC)+' churches · '+a.join(' · '):''}
function exportPng(){const sz=map.getSize(),sc=2,cv=document.createElement('canvas');cv.width=sz.x*sc;cv.height=sz.y*sc;const g=cv.getContext('2d');g.scale(sc,sc);g.fillStyle='#c9d6e6';g.fillRect(0,0,sz.x,sz.y);g.lineJoin='round';
  const P=c=>{const p=map.latLngToContainerPoint([c[1],c[0]]);return [p.x,p.y]};
  const poly=gm=>{g.beginPath();(gm.type=='Polygon'?[gm.coordinates]:gm.coordinates).forEach(pg=>pg.forEach(r=>{r.forEach((c,i)=>{const p=P(c);i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1])});g.closePath()}))};
  const late=[];D.nta.features.forEach(f=>{const s=ntaStyle(f);poly(f.geometry);g.globalAlpha=1;g.fillStyle='#fff';g.fill('evenodd');g.globalAlpha=$('#xbase').value=='sat'?1:s.fillOpacity;g.fillStyle=s.fillColor;g.fill('evenodd');g.globalAlpha=1;if(s.weight>1)late.push(f);else{g.strokeStyle=s.color;g.lineWidth=s.weight;g.stroke()}});
  if($('#xbor').checked){g.strokeStyle='#17192a';g.lineWidth=1.6;D.boro.forEach(f=>{poly(f.geometry);g.stroke()})}
  late.forEach(f=>{poly(f.geometry);g.strokeStyle='#17192a';g.lineWidth=2.6;g.stroke()});
  if($('#xsub').checked)LY.lines.forEach(x=>{g.strokeStyle=x.c;g.lineWidth=2.6;x.g.forEach(q=>{g.beginPath();q.forEach((c,i)=>{const p=P(c);i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1])});g.stroke()})});
  if($('#xst').value!='none')LY.st.forEach(s=>{if($('#xst').value=='ada'&&!s[4])return;const p=P([s[1],s[0]]),z=map.getZoom();g.beginPath();g.arc(p[0],p[1],z>=13?4.5:z>=11.5?3:2,0,7);g.fillStyle='#fff';g.fill();g.strokeStyle='#17192a';g.lineWidth=1;g.stroke()});
  if($('#xnh').value)LY.hs.forEach(s=>{if(!nhShown(s))return;const p=P([s[1],s[0]]);g.beginPath();g.arc(p[0],p[1],nhR(s),0,7);if(s[4]){g.fillStyle='rgba(27,122,61,.08)';g.fill();g.strokeStyle=NHC;g.lineWidth=2}else{g.fillStyle='rgba(232,137,12,.85)';g.fill();g.strokeStyle='#fff';g.lineWidth=1}g.stroke()});
  if($('#xsc').value)LY.sch.forEach(s=>{if(!scShown(s))return;const p=P([s[1],s[0]]);g.save();g.translate(p[0],p[1]);if(s[3]==4)g.rotate(Math.PI/4);g.fillStyle=SCC[s[3]];g.strokeStyle='#fff';g.lineWidth=1.5;g.fillRect(-4.5,-4.5,9,9);g.strokeRect(-4.5,-4.5,9,9);g.restore()});
  if(ptsVisible()){const dark=S.dot=='dark'||(S.dot=='auto'&&S.m!='none'),z=map.getZoom(),r=dark?(z>=13?4.5:3):(z>=13?6:4.5);F.forEach(c=>{if(c.la==null)return;const p=P([c.lo,c.la]);g.beginPath();g.arc(p[0],p[1],r,0,7);g.fillStyle=dark?'#17192a':DEN[c.g][1];g.fill();g.strokeStyle='#fff';g.lineWidth=1;g.stroke()})}
  if($('#xlab').checked){g.font='700 13px "Public Sans",system-ui,sans-serif';g.textAlign='center';g.lineWidth=4;g.strokeStyle='#fff';g.fillStyle='#17192a';D.boro.forEach(f=>{const n=f.properties.n,c=[f.properties.c[1],f.properties.c[0]],p=P(c);g.strokeText(n,p[0],p[1]);g.fillText(n,p[0],p[1])})}
  const any=S.den||S.tier||S.bor||S.lang||S.prec||S.q,cl=S.m=='none'?[]:cols(),ml=S.m=='none'?'':(S.unit=='bor'?'Groups: ':'Areas: ')+MEAS[S.m][0];g.font='12px "Public Sans",system-ui,sans-serif';const bw=Math.min(sz.x-24,Math.max(330,g.measureText(ml).width+24)),bh=(S.m=='none'?62:120)+(fdesc()?16:0),x0=12,y0=sz.y-bh-12;g.textAlign='left';
  g.fillStyle='rgba(255,255,255,.95)';g.fillRect(x0,y0,bw,bh);g.strokeStyle='#d9dce6';g.lineWidth=1;g.strokeRect(x0,y0,bw,bh);g.fillStyle='#17192a';g.font='700 14px "Public Sans",system-ui,sans-serif';
  g.fillText(TITLE,x0+10,y0+20);g.font='12px "Public Sans",system-ui,sans-serif';let y=y0+38;if(fdesc()){g.fillText(fdesc(),x0+10,y,bw-20);y+=16}
  if(S.m!='none'){g.fillText(ml,x0+10,y,bw-20);y+=8;const w=(bw-20)/cl.length;cl.forEach((c,i)=>{g.fillStyle=c;g.fillRect(x0+10+i*w,y,w,12)});g.strokeStyle='#d9dce6';g.strokeRect(x0+10,y,bw-20,12);y+=26;g.fillStyle='#5d6278';g.fillText('Lowest: under '+fmt(S.m,breaks[0]??vals[0]),x0+10,y);g.textAlign='right';g.fillText(fmt(S.m,breaks[breaks.length-1]??vals[vals.length-1])+' or more',x0+bw-10,y);g.textAlign='left';y+=16;g.fillText('Darker = higher. '+(CHM.has(S.m)?'Colours count all '+D.cong.length.toLocaleString(LOC)+' churches, not only those shown.':'Colours are not affected by filters.'),x0+10,y,bw-20);y+=16}
  g.fillStyle='#5d6278';g.fillText((ptsVisible()?(any?F.length.toLocaleString(LOC)+' of ':'')+D.cong.length.toLocaleString(LOC)+' churches with a source · ':'')+'churchmaps.org/geneva · data '+DATA_DATE+' · ODbL · exported '+new Date().toISOString().slice(0,10),x0+10,y,bw-20);
  cv.toBlob(b=>{const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='grand_geneve_church_map.png';a.click()},'image/png')}
const SMALL=matchMedia('(max-width:860px)').matches;
function fit(){map.fitBounds(SGB,{paddingTopLeft:[SMALL?8:230,8],paddingBottomRight:[8,SMALL?40:8]})}fit();

/* ---------- filters */
function pass(c){if(S.den&&c.g!=S.den)return false;if(S.tier&&c.ti!=S.tier)return false;if(S.bor&&c.b!=S.bor)return false;if(S.prec&&c.p!=S.prec)return false;if(S.lang&&!c.L.includes(S.lang))return false;
  if(S.q){const q=S.q.toLowerCase();if(!(c.n+' '+(c.nl||'')+' '+c.a+' '+c.nt+' '+c.b+' '+c.z+' '+c.dn+' '+c.fm+' '+c.L.join(' ')).toLowerCase().includes(q))return false}return true}
let F=[];
const anyFilter=()=>!!(S.den||S.tier||S.bor||S.lang||S.prec||S.q);
const CHM=new Set(['ch','chu']);
function scopeNote(){if(S.m=='none'||!anyFilter())return '';return '<div class="scope" role="note">'+(CHM.has(S.m)?'Area colours still count all '+D.cong.length.toLocaleString(LOC)+' churches, not only the '+F.length.toLocaleString(LOC)+' in your list.':'Area colours come from public data and are not affected by your filters.')+' Filters change the list and the dots only.</div>'}
const MED={};function medOf(k){if(k in MED)return MED[k];const v=NT.map(n=>nv(n,k)).filter(x=>x!=null).sort((a,b)=>a-b);return MED[k]=v.length?(v.length%2?v[(v.length-1)/2]:(v[v.length/2-1]+v[v.length/2])/2):null}
function sorted(){const k=S.sort;return F.slice().sort((a,b)=>(k=='g'?a.fm.localeCompare(b.fm):String(a[k]).localeCompare(String(b[k])))||a.n.localeCompare(b.n))}
function ptsVisible(){return S.pts=='none'?false:S.pts=='all'||S.force||S.m=='none'||map.getZoom()>=12}
function drawPts(){ptLayer.clearLayers();const vis=ptsVisible();const dark=S.dot=='dark'||(S.dot=='auto'&&S.m!='none');const z=map.getZoom();
  if(vis){F.forEach(c=>{if(!c.mk)return;const sel=S.sel==c.id;c.mk.setStyle({radius:sel?8:dark?(z>=13?4.5:3):(z>=13?6:4.5),fillColor:dark?'#17192a':DEN[c.g][1],fillOpacity:1,color:sel?'#17192a':'#fff',weight:sel?3:1});ptLayer.addLayer(c.mk)});if(!map.hasLayer(ptLayer))map.addLayer(ptLayer)}
  else if(map.hasLayer(ptLayer))map.removeLayer(ptLayer);
  $('#zoomhint').hidden=vis||S.pts=='none';$('#bpts').textContent=S.pts=='none'?'Show churches':'Hide churches'}
function render(){F=D.cong.filter(pass);const any=S.den||S.tier||S.bor||S.lang||S.prec||S.q;
  $('#count').textContent=(any?F.length.toLocaleString(LOC)+' of '+D.cong.length.toLocaleString(LOC):'All '+D.cong.length.toLocaleString(LOC))+' churches shown';
  const L2=$('#list');L2.innerHTML='';const rows=sorted();
  rows.slice(0,S.limit).forEach(c=>{const b=document.createElement('button');b.className='rowb'+(S.sel==c.id?' sel':'');b.setAttribute('role','listitem');
    b.innerHTML='<i class="dt" style="background:'+DEN[c.g][1]+'"></i><span><b>'+esc(c.n)+'</b><span>'+esc(c.fm)+' · '+esc(c.nt||'not placed')+(c.b?', '+esc(c.b):'')+'</span></span><span class="r">'+(c.ti=='d'?'Directory':'OpenStreetMap')+'</span>';
    b.onclick=()=>openCong(c,true);L2.appendChild(b)});
  if(rows.length>S.limit){const m=document.createElement('button');m.className='xbtn more';m.textContent='Show '+Math.min(60,rows.length-S.limit)+' more';m.onclick=()=>{S.limit+=60;render()};L2.appendChild(m)}
  if(!rows.length)L2.innerHTML='<p class="pad hint">No church shown here matches. It may simply not be collected yet.</p>';
  drawPts();legend();if(S.view=='table')drawTable();hash()}

/* ---------- area colours + legend */
function recolour(){vals=[];if(S.m!='none'){if(S.unit=='bor')vals=BORO.map(b=>BV[b][S.m]).filter(v=>v!=null);else NT.forEach(n=>{if(n.res){const v=valOf(n);if(v!=null)vals.push(v)}});vals.sort((a,b)=>a-b)}
  const k=S.unit=='bor'?Math.min(5,vals.length):8;breaks=[];for(let i=1;i<k;i++)breaks.push(vals[Math.floor(i*vals.length/k)]);
  breaks=breaks.filter((b,i,a)=>a.indexOf(b)==i);
  both();ntaLayer.setStyle(ntaStyle);front();legend();drawPts();
  $('#wmnote').textContent=S.m=='none'?'':MEAS[S.m][2]+(SURVEY.has(S.m)?'. Survey estimates: tap an area for the margin of error.':'')}
function legend(){const el=$('#wlegend');const dark=S.dot=='dark'||(S.dot=='auto'&&S.m!='none');
  const keys='<div class="keys">'+(dark?'<span><i style="background:#17192a"></i>church shown</span>':Object.keys(DEN).map(k=>'<span><i style="background:'+DEN[k][1]+'"></i>'+DEN[k][0]+'</span>').join(''))+'<span><i class="sq" style="background:#d4d7de"></i>few or no residents</span>'+($('#xst').value!='none'?'<span><i style="background:#fff;border-color:#17192a"></i>station</span>':'')+($('#xnh').value?'<span><i style="background:#e8890c"></i>new station, works under way</span>':'')+($('#xsc').value?SCG.map((n,i)=>LY.sch.some(s=>s[3]==i&&scShown(s))?'<span><i class="sq" style="background:'+SCC[i]+(i==4?';transform:rotate(45deg)':'')+'"></i>'+(i==4?'seminary or Bible college':n+' school')+'</span>':'').join(''):'')+(S.m!='none'?'<span><i class="sq" style="background:#f4f2ec"></i>too uncertain to show</span>':'')+'</div>';
  if(S.m=='none'){el.innerHTML='<h3><span>Churches shown, by family</span><button data-go="w">Change</button></h3><div class="sub">No area colours</div>'+keys;return}
  const n=breaks.length+1,cl=cols();
  el.innerHTML='<h3><span>'+esc(MEAS[S.m][0])+'</span><span class="hb"><button data-go="w">Change</button><button type="button" class="wmoff" id="wmoff" title="Turn off area colours" aria-label="Turn off area colours">×</button></span></h3><div class="sub">Area colours</div>'+
   (S.m2&&S.m2!=S.m?'<div class="m2row"><span>Comparing with <b>'+esc(MEAS[S.m2][0])+'</b>'+(S.unit!='nta'?' (areas only)':'')+'</span><button type="button" id="wm2off" title="Remove second measure" aria-label="Remove second measure">×</button></div>':'')+
   '<div class="seg2"><button data-u="nta" aria-pressed="'+(S.unit=='nta')+'">'+NT.filter(n=>n.res).length.toLocaleString(LOC)+' areas</button><button data-u="bor" aria-pressed="'+(S.unit=='bor')+'">'+BORO.length+' groups</button></div>'+
   '<div style="margin-top:8px">Darker areas have a <b>higher</b> figure.</div><div class="ramp">'+cl.map((c,i)=>'<button style="background:'+c+'" class="'+(S.cls!=null&&S.cls!=i?'off':'')+'" data-c="'+i+'" aria-pressed="'+(S.cls===i)+'" aria-label="Highlight group '+(i+1)+' of '+n+'"></button>').join('')+'</div>'+
   '<div class="ends"><span><b>Lowest</b> · under '+fmt(S.m,breaks[0]??vals[0])+'</span><span>'+fmt(S.m,breaks[breaks.length-1]??vals[vals.length-1])+' or more · <b>Highest</b></span></div>'+
   (S.cls!=null?'<button type="button" class="xbtn" id="clsclr" style="margin-top:4px">✕ Show all areas</button>':'')+'<div class="hint">Click a colour to highlight areas; click again to clear. '+(S.unit=='nta'?'Eight equal groups of areas.':'Group figures are residents-weighted means of their areas.')+'</div>'+
   (Q2?'<div class="hint" style="color:var(--ink)"><b>Compared with:</b> '+esc(MEAS[S.m2][0])+'. Dark outline: the '+Q2.hi.size+' areas in the highest quarter on both. Across '+Q2.P.length.toLocaleString(LOC)+' areas the two '+(Math.abs(Q2.rs)<.2?'show little link':Q2.rs>0?'rise together':'move in opposite directions')+' (rank correlation '+(Q2.rs>0?'+':'−')+Math.abs(Q2.rs).toFixed(2)+').</div>'+scatter()+'<div class="hint">Left to right: the first measure. Bottom to top: the second. This compares areas, not people.</div>':'')+
   scopeNote()+(S.cc&&S.unit=='nta'?'<div class="hint" style="color:var(--ink)"><b>Dark outline:</b> areas in the top fifth of the Gap Index under at least 95% of 1,000 random weightings of its three parts. A place to look, not proof of a gap.</div>':'')+keys}

/* ---------- cards */
function near(c){if(c.la==null)return[];return D.cong.filter(o=>o!==c&&o.la!=null).map(o=>[Math.hypot((o.la-c.la)*110574,(o.lo-c.lo)*111300),o]).sort((a,b)=>a[0]-b[0]).slice(0,5)}
function ntaRows(n,ks){return (ks||['sa','pov','beyond','ppc']).map(k=>{const a=n.m[k];if(!a||a[0]==null)return'';return '<dt>'+esc(MEAS[k][0])+'</dt><dd>'+fmt(k,a[0])+(a[3]=='c'?' (group average: not published for this commune)':a[3]=='v'?' (City of Geneva figure: not published by sector)':'')+'</dd>'}).join('')}
function openCong(c,fly){S.sel=c.id;const n=NT.find(x=>x.id==c.ni);const nr=near(c);
  $('#card').innerHTML='<button class="x" aria-label="Close">×</button><div class="tag"><i style="background:'+DEN[c.g][1]+'"></i>'+esc(c.fm)+'</div><h2>'+esc(c.n)+(c.nl?'<br><span lang="zh-Hant" style="font-weight:600">'+esc(c.nl)+'</span>':'')+'</h2>'+
  '<div class="acts" data-track-links>'+(c.w?'<a class="p" href="'+esc(c.w)+'" target="_blank" rel="noopener">Website</a>':'')+(c.u?'<a href="'+esc(c.u)+'" target="_blank" rel="noopener">Directory page</a>':'')+(c.la!=null?'<a href="https://www.google.com/maps/dir/?api=1&destination='+c.la+','+c.lo+'" target="_blank" rel="noopener">Directions</a>':'')+'</div>'+
  '<dl><dt>Directory or register</dt><dd>'+esc(c.dn||'not found under this name in the church directories and registers read for this map')+'</dd><dt>Tradition</dt><dd>'+esc(c.t)+(c.tb=='directory'?'':' (from the '+(c.tb=='name'?'name only':esc(c.tb))+')')+'</dd><dt>Address</dt><dd>'+esc(c.a||(c.p=='area'?'not shown: no public meeting address, or the registered address is a home':'not given in the records'))+'</dd><dt>Area</dt><dd>'+(c.nt?esc(c.nt)+(c.nt!=c.cm?', '+esc(c.cm):'')+' ('+esc(c.b)+')':'not placed')+'</dd>'+(c.L.length?'<dt>Language or community</dt><dd>'+esc(c.L.join(', '))+'<br><small>'+esc(c.lb)+'. A name shows which community a church names itself for, not the language of every service.</small></dd>':'')+
  '<dt>Placed</dt><dd>'+(PLACED[c.p]||'')+(c.p=='none'&&c.off?' The registered address is a denominational office, not a place of worship.':'')+'</dd><dt>Evidence</dt><dd>'+(c.ti=='d'?'listed by '+esc(c.dn.split(' · ')[0])+', read in December 2026'+(c.p=='building'?', matched to the church building on OpenStreetMap':'')+'; not checked on the street':'not found under this name in the church directories and registers read for this map. Shown because OpenStreetMap maps it as a Christian place of worship.'+(c.g=='C'?' Catholic parishes in Vaud and France publish no open list that could be matched, so most of their churches are OpenStreetMap only.':' It may belong to a listed church under another name, or have moved or closed'))+'</dd></dl>'+
  '<div class="acts"><a href="https://docs.google.com/forms/d/e/1FAIpQLSdaLDKCJtkuvz92Xxd69RItHqAGXkJtExk556lm7zQhsX7q_A/viewform?usp=pp_url&entry.548406283='+encodeURIComponent('Grand Genève')+'&entry.1441570265='+encodeURIComponent(c.id)+'&entry.1167848096='+encodeURIComponent(c.n)+'" target="_blank" rel="noopener">Report a correction</a></div>'+
  (n&&n.res?'<h3>Its area: '+esc(n.n)+'</h3><dl>'+ntaRows(n)+'</dl>':'')+
  (nr.length?'<h3>Nearest churches shown</h3><ul>'+nr.map(([d,o])=>'<li><button data-c="'+o.id+'">'+esc(o.n)+' <small>'+esc(o.fm)+' · '+(d<1000?Math.round(d/10)*10+' m':(d/1000).toFixed(1)+' km')+'</small></button></li>').join('')+'</ul>':'')+
  '<div class="ednote">Attendance and finances are not shown. French religious associations do not publish them in an open register, and this map does not estimate them.</div>';
  $('#card').hidden=false;document.dispatchEvent(new CustomEvent('cm:church',{detail:{name:c.n}}));if(S.view!='map')setView('map');if(fly&&c.la!=null)map.flyTo([c.la,c.lo],Math.max(map.getZoom(),15),{duration:.6});if(c.la!=null)S.force=true;render();$('#card').focus({preventScroll:true})}
function refLine(n){if(S.m=='none'||!n.res)return '';const v=nv(n,S.m),md=medOf(S.m);return '<div class="refline"><b>'+esc(MEAS[S.m][0])+'</b>: '+(v==null?'too uncertain to show':fmt(S.m,v))+' here · '+(md==null?'':fmt(S.m,md)+' in the middle area')+'<small>Source: '+esc(MEAS[S.m][2])+'</small></div>'}
function openNta(n,l){S.sel=null;const here=D.cong.filter(c=>c.ni==n.id);
  const gr=n.gr,NG=D.gap.n;
  $('#card').innerHTML='<button class="x" aria-label="Close">×</button><div class="tag">'+(n.id.startsWith('GVA')?'City of Geneva sector':'Commune')+' · '+esc(n.b)+' · '+esc(n.r)+'</div><h2>'+esc(n.n)+'</h2>'+refLine(n)+
  (n.res?'<dl><dt>Residents, '+(n.cy=='CH'?'end of 2025':'2022 census')+'</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['chg','u15','o65','etr','sa','pov','med'])+'</dl>'+
   '<h3>Churches and access</h3><dl><dt>Churches on this map</dt><dd>'+here.length+' ('+fmt('ch',n.m.ch[0])+' per 10,000 residents)</dd><dt>Residents per church within a 15-minute walk</dt><dd>'+fmt('ppc',n.m.ppc[0])+'</dd><dt>No listed church within a 15-minute walk</dt><dd>'+fmt('beyond',n.m.beyond[0])+' of residents</dd></dl>'+
   (gr?'<h3>Church Presence Gap Index</h3><dl><dt>Score</dt><dd>'+N1.format(n.m.gap[0])+' of 100</dd><dt>Rank</dt><dd>'+gr[0].toLocaleString(LOC)+' of '+NG.toLocaleString(LOC)+' (1 = largest gap)</dd><dt>Rank range</dt><dd>'+gr[1].toLocaleString(LOC)+'–'+gr[2].toLocaleString(LOC)+' under 90% of 1,000 random weightings</dd><dt>Parts (0–100)</dt><dd>need '+gr[3][0]+' · residents per church '+gr[3][1]+' · growth '+gr[3][2]+'</dd>'+(n.cc=='l'?'<dt>Reading</dt><dd>In the top fifth under at least 95% of weightings</dd>':'')+'</dl>':'<p class="hint">Not ranked: fewer than 1,000 residents.</p>')+
   '<div class="acts"><button id="zoomnta">Zoom to this area</button></div>'+
   '<h3>On this map here: '+here.length+' ('+here.filter(o=>o.ti=='d').length+' in a directory or register, '+here.filter(o=>o.ti=='s').length+' OpenStreetMap only)</h3>'+(here.length?'<ul>'+here.map(o=>'<li><button data-c="'+o.id+'">'+esc(o.n)+' <small>'+esc(o.fm)+'</small></button></li>').join('')+'</ul>':'<p class="hint">Nothing collected here yet. That does not mean there is no church: many churches meet in rented halls, shops and offices.</p>')+
   '<div class="ednote">No official table gives religion by commune on either side of the border, so this map shows no share of Christians.</div>':'<p>Few or no residents (fewer than 100).</p>');
  $('#card').hidden=false;const z=$('#zoomnta');if(z)z.onclick=()=>map.fitBounds(l.getBounds(),{padding:[30,30]});render();$('#card').focus({preventScroll:true})}
$('#card').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.classList.contains('x')){$('#card').hidden=true;S.sel=null;render();const q=$('#q');if(q)q.focus({preventScroll:true});return}
  if(b.dataset.c){const c=D.cong.find(o=>o.id==b.dataset.c);if(c)openCong(c,true)}});

/* ---------- table */
let tsort=['n',1];
function drawTable(){const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Area group'],['nt','Commune or sector'],['a','Address'],['ti','Evidence'],['p','Placed']];
  const v=(c,k)=>k=='g'?c.fm:k=='ti'?(c.ti=='d'?'Directory or register':'OpenStreetMap only'):k=='p'?PLN[c.p]:c[k]||'';
  const rows=F.slice().sort((a,b)=>tsort[1]*String(v(a,tsort[0])).localeCompare(String(v(b,tsort[0]))));
  $('#tcount').textContent=rows.length.toLocaleString(LOC)+' churches';
  $('#tbl').innerHTML='<thead><tr>'+cols.map(c=>'<th data-k="'+c[0]+'">'+c[1]+(tsort[0]==c[0]?(tsort[1]>0?' ▲':' ▼'):'')+'</th>').join('')+'</tr></thead><tbody>'+rows.map(c=>'<tr data-c="'+c.id+'">'+cols.map(k=>'<td>'+esc(v(c,k[0]))+'</td>').join('')+'</tr>').join('')+'</tbody>'}
$('#tbl').addEventListener('click',e=>{const th=e.target.closest('th');if(th){tsort=[th.dataset.k,tsort[0]==th.dataset.k?-tsort[1]:1];drawTable();return}const tr=e.target.closest('tr[data-c]');if(tr)openCong(D.cong.find(o=>o.id==tr.dataset.c),true)});
function csv(){const h=['name','family','directory','tradition','address','postcode','area_group','commune_or_sector','unit_id','languages','placed','evidence','website','latitude','longitude'];const q=s=>'"'+String(s??'').replace(/"/g,'""')+'"';
  return [h.join(',')].concat(sorted().map(c=>[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.ni,c.L.join('; '),PLN[c.p],c.ti=='d'?'Directory or register':'OpenStreetMap only',c.w,c.la,c.lo].map(q).join(','))).join('\n')}
function dl(){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv()],{type:'text/csv'}));a.download='grand_geneve_churches.csv';a.click()}
$('#xcsv').onclick=dl;$('#tcsv').onclick=dl;
$('#xcopy').onclick=async()=>{const t=csv().split('\n').map(r=>r.replace(/","/g,'\t').replace(/^"|"$/g,'')).join('\n');try{await navigator.clipboard.writeText(t);$('#xcopy').textContent='Copied'}catch(e){$('#xcopy').textContent='Copy failed'}setTimeout(()=>$('#xcopy').textContent='Copy list',1500)};

/* ---------- findings + method */
function bars(rows,max){return '<div class="bars">'+rows.map(r=>'<span>'+esc(r[0])+'</span><span class="bar">'+r[1].map(([v,c])=>'<i style="width:'+(100*v/max)+'%;background:'+c+'"></i>').join('')+'</span><span class="v">'+esc(r[2])+'</span>').join('')+'</div>'}
/*FINDINGS_ABOUT*/

/* ---------- views, panels, controls */
function setView(v){S.view=v;$$('.views button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v==v));$('#app').hidden=v!='map';$('#view-find').hidden=v!='find';$('#view-table').hidden=v!='table';$('#view-about').hidden=v!='about';
  if(v=='map')setTimeout(()=>map.invalidateSize(),0);if(v=='table')drawTable();hash()}
function setPane(p){$$('.uxtab').forEach(b=>b.setAttribute('aria-pressed',b.dataset.p==p));['c','w','x'].forEach(k=>$('#pane-'+k).hidden=k!=p)}
$$('.views button').forEach(b=>b.onclick=()=>setView(b.dataset.v));$$('.uxtab').forEach(b=>b.onclick=()=>setPane(b.dataset.p));
document.addEventListener('click',e=>{const g=e.target.closest('[data-go]');if(!g)return;e.preventDefault();const k=g.dataset.go;if(k=='about')setView('about');else{$('#app').classList.remove('noside');setPane(k);map.invalidateSize()}});
$('#wlegend').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.id=='clsclr'){S.cls=null;ntaLayer.setStyle(ntaStyle);legend();return}if(b.id=='wmoff'){const s=$('#wm');s.value='none';s.dispatchEvent(new Event('change'));return}if(b.id=='wm2off'){const s=$('#wm2');s.value='';s.dispatchEvent(new Event('change'));return}if(b.dataset.u){S.unit=b.dataset.u;$('#wunit').value=S.unit;S.cls=null;recolour();hash()}else if(b.dataset.c!=null){const c=+b.dataset.c;S.cls=S.cls===c?null:c;ntaLayer.setStyle(ntaStyle);legend()}});
function dseg(){$('#fd').innerHTML='<option value="">All families</option>'+Object.keys(DEN).map(k=>'<option value="'+k+'">'+esc(DEN[k][0])+' ('+D.cong.filter(c=>c.g==k).length+')</option>').join('');$('#fd').value=S.den;$('#ft').value=S.tier}
$('#fb').innerHTML='<option value="">Any</option>'+BORO.map(b=>'<option>'+b+'</option>').join('');
const allL={};D.cong.forEach(c=>c.L.forEach(l=>allL[l]=(allL[l]||0)+1));$('#fl').innerHTML='<option value="">Any</option>'+Object.entries(allL).sort((a,b)=>b[1]-a[1]).map(([l,n])=>'<option value="'+esc(l)+'">'+esc(l)+' ('+n+')</option>').join('');
const GRP=[...new Set(Object.values(MEAS).map(m=>m[3]).filter(Boolean))],opts=GRP.map(g=>'<optgroup label="'+esc(g)+'">'+Object.keys(MEAS).filter(k=>MEAS[k][3]==g).map(k=>'<option value="'+k+'">'+esc(MEAS[k][0])+'</option>').join('')+'</optgroup>').join('');
$('#wm').innerHTML='<option value="none">'+esc(MEAS.none[0])+'</option>'+opts;$('#wm2').innerHTML='<option value="">None</option>'+opts;
const bind=(id,key,fn)=>$(id).addEventListener(id=='#q'?'input':'change',e=>{S[key]=e.target.value;S.limit=60;fn()});
bind('#fd','den',render);bind('#ft','tier',render);bind('#fb','bor',render);bind('#fl','lang',render);bind('#fp','prec',render);bind('#q','q',render);bind('#sort','sort',render);
bind('#wm','m',()=>{S.cls=null;if(S.m=='none'){S.m2='';$('#wm2').value=''}recolour();hash()});bind('#wm2','m2',()=>{recolour();hash()});bind('#wsch','sch',recolour);bind('#wunit','unit',()=>{S.cls=null;recolour()});bind('#wpts','pts',drawPts);bind('#wdot','dot',()=>{drawPts();legend()});
$('#xbase').onchange=()=>{if($('#xbase').value=='sat')sat.addTo(map);else map.removeLayer(sat);ntaLayer.setStyle(ntaStyle)};
$('#xbor').onchange=e=>e.target.checked?borLayer.addTo(map):map.removeLayer(borLayer);$('#xlab').onchange=e=>{if(e.target.checked)labZ();else map.removeLayer(labLayer)};$('#xnp').onchange=()=>ntaLayer.setStyle(ntaStyle);
$('#xsub').onchange=e=>{e.target.checked?subLayer.addTo(map):map.removeLayer(subLayer);hash()};$('#xst').onchange=()=>{drawSt();legend();hash()};
$('#xst').options[1].textContent='All '+LY.st.length+' stations';$('#xst').options[2].textContent='Train stations only ('+LY.st.filter(s=>s[4]).length+')';
$('#bexp').onclick=exportPng;$('#xnh').onchange=()=>{drawNh();legend();hash()};
$('#xnh').options[1].textContent='New stations, works under way ('+LY.hs.length+')';$('#xsc').onchange=()=>{drawSc();legend();hash()};
{const o=$('#xsc').options,c=i=>LY.sch.filter(s=>s[3]==i).length;o[1].textContent='All '+LY.sch.length+' schools and colleges';o[2].textContent='Catholic schools ('+c(0)+')';o[3].textContent='Methodist schools ('+c(1)+')';o[4].textContent='Anglican schools ('+c(2)+')';o[5].textContent='Presbyterian schools ('+c(3)+')';o[6].textContent='Seminaries and Bible colleges ('+c(4)+')'}$('#ncc').textContent=NT.filter(n=>n.cc=='l').length;
$('#wcc').onchange=e=>{S.cc=e.target.checked;ntaLayer.setStyle(ntaStyle);front();legend();hash()};
$('#shownow').onclick=()=>{S.force=true;drawPts()};
$('#bpts').onclick=()=>{S.pts=S.pts=='none'?'all':'none';$('#wpts').value=S.pts;drawPts()};
$('#blegend').onclick=()=>{const h=!$('#wlegend').hidden;$('#wlegend').hidden=h;$('#blegend').textContent=h?'Show legend ▴':'Hide legend ▾'};
$('#sidetog').onclick=()=>{const h=$('#app').classList.toggle('noside');$('#sidetog').textContent=h?'▶ Show panel':'◀ Hide panel';$('#sidetog').setAttribute('aria-expanded',!h);map.invalidateSize()};
map.on('zoomend',()=>{drawPts();labZ();if($('#xst').value!='none')drawSt();if($('#xnh').value)drawNh()});
$('#uxcopy').onclick=async()=>{try{await navigator.clipboard.writeText(location.href);$('#uxcopy').textContent='Link copied'}catch(e){$('#uxcopy').textContent='Copy failed'}setTimeout(()=>$('#uxcopy').textContent='Copy link',1500)};
function hash(){const p=new URLSearchParams();if(S.view!='map')p.set('v',S.view);if(S.m!='gap')p.set('m',S.m);if(S.unit!='nta')p.set('u',S.unit);if(S.m2)p.set('m2',S.m2);if(S.cc)p.set('cc','1');{const ly=($('#xsub').checked?'s':'')+({all:'t',ada:'a'}[$('#xst').value]||'')+$('#xsc').value+$('#xnh').value;if(ly)p.set('ly',ly)}if(S.den)p.set('d',S.den);if(S.tier)p.set('t',S.tier);if(S.bor)p.set('b',S.bor);if(S.lang)p.set('l',S.lang);if(S.q)p.set('q',S.q);if(S.sel)p.set('c',S.sel);
  const h=p.toString();history.replaceState(null,'',h?'#'+h:location.pathname+location.search)}
(function init(){if(SMALL){$('#wlegend').hidden=true;$('#blegend').textContent='Show legend ▴'}const p=new URLSearchParams(location.hash.slice(1));if(MEAS[p.get('m')])S.m=p.get('m');if(p.get('u')=='bor')S.unit='bor';if(MEAS[p.get('m2')]&&p.get('m2')!='none')S.m2=p.get('m2');S.cc=p.get('cc')=='1';$('#wm2').value=S.m2;$('#wcc').checked=S.cc;
  {const ly=p.get('ly')||'';if(ly.includes('s')){$('#xsub').checked=true;subLayer.addTo(map)}if(ly.includes('b')){$('#xnh').value='b';drawNh()}{const k=['c','k','m','e','p','y'].find(x=>ly.includes(x));if(k){$('#xsc').value=k;drawSc()}}if(ly.includes('t')||ly.includes('a')){$('#xst').value=ly.includes('a')?'ada':'all';drawSt()}}if(DEN[p.get('d')])S.den=p.get('d');if(['d','s'].includes(p.get('t')))S.tier=p.get('t');if(BORO.includes(p.get('b')))S.bor=p.get('b');S.lang=p.get('l')||'';S.q=p.get('q')||'';
  $('#wm').value=S.m;$('#wunit').value=S.unit;$('#fb').value=S.bor;$('#fl').value=S.lang;$('#q').value=S.q;
  $('#abouthead').textContent='About this list: '+D.cong.length.toLocaleString(LOC)+' churches with a source';dseg();findings();about();recolour();render();
  const c=p.get('c')&&D.cong.find(o=>o.id==p.get('c'));if(c)openCong(c,true);if(['find','table','about'].includes(p.get('v')))setView(p.get('v'))})();

