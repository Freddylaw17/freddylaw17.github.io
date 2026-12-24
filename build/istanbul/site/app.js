const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const LANG='⟦en‖tr⟧',LOC='⟦en-GB‖tr-TR⟧';
const N=x=>Number(x).toLocaleString(LOC);
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const FAMN={O:'⟦Eastern Orthodox‖Doğu Ortodoks⟧',A:'⟦Oriental Orthodox‖Doğu Hristiyan (Ermeni, Süryani, Kıpti)⟧',C:'⟦Catholic‖Katolik⟧',P:'⟦Protestant and Anglican‖Protestan ve Anglikan⟧'};
const TRN={GO:'⟦Greek Orthodox (Ecumenical Patriarchate)‖Rum Ortodoks (Ekümenik Patrikhane)⟧',JO:'⟦Greek Orthodox (Patriarchate of Jerusalem)‖Rum Ortodoks (Kudüs Patrikhanesi)⟧',RO:'⟦Russian Orthodox‖Rus Ortodoks⟧',BO:'⟦Bulgarian Orthodox‖Bulgar Ortodoks⟧',RMO:'⟦Romanian Orthodox‖Romen Ortodoks⟧',
 AA:'⟦Armenian Apostolic (Armenian Patriarchate)‖Ermeni Apostolik (Ermeni Patrikhanesi)⟧',SO:'⟦Syriac Orthodox‖Süryani Ortodoks⟧',CO:'⟦Coptic Orthodox‖Kıpti Ortodoks⟧',LC:'⟦Latin Catholic (Apostolic Vicariate of Istanbul)‖Latin Katolik (İstanbul Apostolik Vikaryası)⟧',AC:'⟦Armenian Catholic‖Ermeni Katolik⟧',GC:'⟦Georgian Catholic‖Gürcü Katolik⟧',
 AN:'⟦Anglican‖Anglikan⟧',HP:'⟦Historic Protestant (Lutheran, Reformed)‖Tarihî Protestan (Lüteryen, Reformcu)⟧',AE:'⟦Armenian Evangelical‖Ermeni Protestan⟧',PR:'⟦Turkish Protestant (Protestant Churches Association member)‖Türk Protestan (Protestan Kiliseler Derneği üyesi)⟧'};
const DNTR={'Presbyterian':'Presbiteryen','Pentecostal':'Pentikostal','Evangelical, Kurtuluş churches network':'Evanjelik, Kurtuluş Kiliseleri ağı','Evangelical, Istanbul Protestant Church Foundation':'Evanjelik, İstanbul Protestan Kilisesi Vakfı','Evangelical, Anatolian Protestant churches':'Evanjelik, Anadolu Protestan kiliseleri','Evangelical, independent congregation':'Evanjelik, bağımsız cemaat'};
const DEN=Object.fromEntries(D.fam.map(f=>[f[0],[FAMN[f[0]],f[2]]]));
D.cong.forEach(c=>{c.fm=FAMN[c.g];c.t=TRN[c.tr];if(c.tr=='PR')c.dn=LANG=='tr'?(DNTR[c.dn]||c.dn):c.dn;else c.dn=c.t;c.ti=(c.tr=='PR'||c.tr=='CO')?'s':'d';if(LANG=='tr'&&c.tn)c.n2=c.n,c.n=c.tn;else if(c.tn&&c.tn!=c.n)c.n2=c.tn;c.L=[]});
const BORO=[...new Set(D.nta.features.filter(f=>f.properties.res).map(f=>f.properties.b))].sort((a,b)=>a.localeCompare(b,'tr'));
const RAMPS={cb:['#ffffcc','#ffeda0','#fed976','#feb24c','#fd8d3c','#fc4e2a','#bd0026','#800026'],mono:['#f2f0f7','#dadaeb','#bcbddc','#9e9ac8','#807dba','#6a51a3','#54278f','#3f007d']};
const GA='⟦Churches and access‖Kiliseler ve erişim⟧',GP='⟦People‖Nüfus⟧',GG='⟦Growth‖Büyüme⟧';
const MEAS={none:['⟦No colour (plain map)‖Renk yok (sade harita)⟧'],
 line:['⟦Distance to the nearest church, km‖En yakın kiliseye uzaklık, km⟧','km','⟦Straight line from a point inside the neighbourhood to the nearest church on this map, of any tradition‖Mahalle içindeki bir noktadan bu haritadaki herhangi bir geleneğe ait en yakın kiliseye kuş uçuşu uzaklık⟧',GA],
 walk:['⟦Walking distance to the nearest church, km‖En yakın kiliseye yürüme mesafesi, km⟧','km','⟦Along streets and footpaths on OpenStreetMap, on the same shore. Blank where the nearest church is across the Bosphorus or the sea, or more than 60 km away‖OpenStreetMap sokak ve yaya yolları üzerinden, aynı yakada. En yakın kilise Boğaz’ın ya da denizin karşısındaysa veya 60 km’den uzaksa boş⟧',GA],
 gap:['⟦Distance gap (0–100): many residents far from a church‖Uzaklık açığı (0–100): kiliseden uzakta yaşayan çok sayıda kişi⟧','','⟦Two parts, each ranked 0–100 across the neighbourhoods with 1,000 or more residents, then averaged: residents, and distance to the nearest church. Tap a neighbourhood for its rank range‖İki bileşen, 1.000 ve üzeri nüfuslu mahalleler arasında 0–100 sıralanıp ortalaması alınır: nüfus ve en yakın kiliseye uzaklık. Sıralama aralığı için mahalleye dokunun⟧',GA],
 lineO:['⟦Distance to the nearest Eastern Orthodox church, km‖En yakın Ortodoks kiliseye uzaklık, km⟧','km','⟦Straight line, Greek, Russian, Bulgarian or Romanian Orthodox‖Kuş uçuşu; Rum, Rus, Bulgar veya Romen Ortodoks⟧',GA],
 lineA:['⟦Distance to the nearest Armenian, Syriac or Coptic church, km‖En yakın Ermeni, Süryani veya Kıpti kiliseye uzaklık, km⟧','km','⟦Straight line, Oriental Orthodox churches‖Kuş uçuşu; Doğu Hristiyan (Oriental Ortodoks) kiliseler⟧',GA],
 lineC:['⟦Distance to the nearest Catholic church, km‖En yakın Katolik kiliseye uzaklık, km⟧','km','⟦Straight line, Latin, Armenian or Georgian Catholic‖Kuş uçuşu; Latin, Ermeni veya Gürcü Katolik⟧',GA],
 lineP:['⟦Distance to the nearest Protestant or Anglican church, km‖En yakın Protestan veya Anglikan kiliseye uzaklık, km⟧','km','⟦Straight line, including the Protestant Churches Association members with a published address‖Kuş uçuşu; adresini yayımlayan Protestan Kiliseler Derneği üyeleri dahil⟧',GA],
 pop:['⟦Residents (end of 2022)‖Nüfus (2022 sonu)⟧','','⟦TÜİK address-based population register, end of 2022, by neighbourhood (republished by citypopulation.de)‖TÜİK Adrese Dayalı Nüfus Kayıt Sistemi, 2022 sonu, mahalle bazında (citypopulation.de üzerinden)⟧',GP],
 dens:['⟦Residents per km²‖Km² başına nüfus⟧','','⟦Residents at the end of 2022 divided by the land area of the neighbourhood, including forest and farmland‖2022 sonu nüfusunun, orman ve tarım alanı dahil mahalle alanına bölümü⟧',GP],
 chg13:['⟦Residents, change 2013–2022‖Nüfus değişimi 2013–2022⟧','%','⟦TÜİK register, 2013 and 2022. Blank where fewer than 1,000 lived there in 2013‖TÜİK kayıtları, 2013 ve 2022. 2013’te nüfusu 1.000’in altındaysa boş⟧',GG],
 chg17:['⟦Residents, change 2017–2022‖Nüfus değişimi 2017–2022⟧','%','⟦TÜİK register, 2017 and 2022. Blank where fewer than 1,000 lived there in 2017‖TÜİK kayıtları, 2017 ve 2022. 2017’de nüfusu 1.000’in altındaysa boş⟧',GG]};
const PCT=new Set(['chg13','chg17']),KM=new Set(['line','walk','lineO','lineA','lineC','lineP']),SURVEY=new Set();
const S={view:'map',tier:'',den:'',bor:'',lang:'',prec:'',q:'',sort:'n',m:'line',m2:'',cc:false,sch:'cb',unit:'nta',pts:'auto',dot:'auto',force:false,cls:null,sel:null,limit:60};
const fmt=(k,v)=>v==null?'⟦no figure‖veri yok⟧':(k=='pop'||k=='dens')?N(Math.round(v)):KM.has(k)?(v<10?v.toLocaleString(LOC,{minimumFractionDigits:1,maximumFractionDigits:1}):N(Math.round(v)))+' km':k=='gap'?v.toLocaleString(LOC,{minimumFractionDigits:1,maximumFractionDigits:1}):PCT.has(k)?(v>0?'+':'')+v.toLocaleString(LOC,{minimumFractionDigits:1,maximumFractionDigits:1})+'%':v.toFixed(1);
const NT=D.nta.features.map(f=>f.properties);const ntaKey=Object.fromEntries(NT.map(n=>[n.b+'|'+n.n,n]));
const byId=Object.fromEntries(D.cong.map(c=>[c.id,c]));
const NPL=D.cong.filter(c=>c.la!=null).length;
$('#ntot').textContent=N(D.cong.length);$('#nd').textContent=N(D.boro.filter(b=>b.properties.nc==0).length);

/* ---------- district figures (residents-weighted mean of neighbourhood values) */
const BV={};BORO.forEach(b=>{BV[b]={};Object.keys(MEAS).forEach(k=>{if(k=='none')return;let s=0,w=0;NT.forEach(n=>{if(n.b!=b||!n.res)return;const a=n.m[k],p=n.m.pop[0];if(a&&a[0]!=null&&a[2]&&p){if(k=='pop'){s+=a[0];w=1}else{s+=a[0]*p;w+=p}}});BV[b][k]=w?s/w:null})});

/* ---------- map */
const SGB=[[40.86,28.55],[41.22,29.38]];
const map=L.map('map',{zoomControl:false,minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[40.4,27.4],[41.9,30.4]]});
L.control.zoom({position:'bottomright'}).addTo(map);map.attributionControl.setPrefix('');
map.attributionControl.addAttribution('⟦Data‖Veri⟧: TÜİK (⟦via‖kaynak⟧ citypopulation.de), ⟦church lists‖kilise listeleri⟧, © OpenStreetMap ⟦contributors‖katkıcıları⟧ (ODbL)');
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
  return '<svg viewBox="0 0 '+W+' '+H+'" width="100%" role="img" aria-label="⟦Each dot is a neighbourhood: first measure left to right, second measure bottom to top‖Her nokta bir mahalle: birinci ölçü soldan sağa, ikinci ölçü aşağıdan yukarı⟧" style="background:#f6f7fa;border:1px solid var(--line);border-radius:4px;margin-top:6px">'+
   '<line x1="'+X(Q2.qa)+'" y1="0" x2="'+X(Q2.qa)+'" y2="'+H+'" stroke="#c3c7d3" stroke-dasharray="3 3"/><line x1="0" y1="'+Y(Q2.qb)+'" x2="'+W+'" y2="'+Y(Q2.qb)+'" stroke="#c3c7d3" stroke-dasharray="3 3"/>'+
   Q2.P.map(x=>'<circle cx="'+X(x[0]).toFixed(1)+'" cy="'+Y(x[1]).toFixed(1)+'" r="2" fill="'+(Q2.hi.has(x[2].id)?'#17192a':'#8a8fa3')+'"/>').join('')+'</svg>'}
function ntaStyle(f){const n=f.properties,satOn=$('#xbase').value=='sat';let fill='#f4f2ec',op=satOn?.45:1;
  if(!n.res){fill='#d4d7de';if($('#xnp').checked)op=.35}
  else if(S.m!='none'){const v=valOf(n);if(v==null)fill='#f4f2ec';else{const c=classOf(v);fill=cols()[c];if(S.cls!=null&&S.cls!=c)op=.15}}
  const o=outlined(n);return {pane:'pnta',fillColor:fill,fillOpacity:op,color:o?'#17192a':'#fff',weight:o?2.6:.5,opacity:o?1:.9}}
const ntaLayer=L.geoJSON(D.nta,{style:ntaStyle,onEachFeature:(f,l)=>{l.bindTooltip(()=>{const n=f.properties,v=valOf(n);return '<b>'+esc(n.n)+'</b> · '+esc(n.b)+(S.m!='none'&&n.res?'<br>'+esc(MEAS[S.m][0])+': '+fmt(S.m,v):'')},{sticky:true,direction:'top',opacity:.95});
  l.on('click',()=>openNta(f.properties,l));l.on('mouseover',()=>l.setStyle({color:'#17192a',weight:2}));l.on('mouseout',()=>{ntaLayer.resetStyle(l);front()});f.properties._l=l}}).addTo(map);
const borLayer=L.geoJSON({type:'FeatureCollection',features:D.boro},{pane:'pbor',style:{fill:false,color:'#17192a',weight:1.4,opacity:.8},interactive:false}).addTo(map);
const labLayer=L.layerGroup();
borLayer.eachLayer(l=>{const n=l.feature.properties.n,c=l.feature.properties.c;
  L.marker(c,{pane:'pbor',interactive:false,icon:L.divIcon({className:'blabel',html:esc(n),iconSize:[0,0]})}).addTo(labLayer)});
function labZ(){if(!$('#xlab').checked)return;const z=map.getZoom()>=11;if(z&&!map.hasLayer(labLayer))labLayer.addTo(map);if(!z&&map.hasLayer(labLayer))map.removeLayer(labLayer)}labZ();
const PLACED={osm:'⟦at the church building, as mapped on OpenStreetMap.‖OpenStreetMap’te işaretlendiği şekliyle kilise binasında.⟧',listed:'⟦at the map point given by the Protestant Churches Association’s directory.‖Protestan Kiliseler Derneği rehberindeki harita noktasında.⟧',approx:'⟦approximate: in the middle of the neighbourhood named in the source, because no open map shows the building.‖yaklaşık: bina açık haritalarda bulunmadığı için kaynakta adı geçen mahallenin ortasında.⟧',none:'⟦not placed: the source gives no address.‖yerleştirilmedi: kaynakta adres yok.⟧'};
const ptLayer=L.layerGroup();
D.cong.forEach(c=>{if(c.la==null)return;c.mk=L.circleMarker([c.la,c.lo],{pane:'ppts'});c.mk.bindTooltip(esc(c.n),{direction:'top',offset:[0,-4]});c.mk.on('click',e=>{L.DomEvent.stopPropagation(e);openCong(c)})});
const LY=D.lay;
const subLayer=L.layerGroup(LY.lines.map(x=>L.polyline(x.g.map(q=>q.map(p=>[p[1],p[0]])),{pane:'plyr',color:x.c,weight:2.4,opacity:.9,interactive:false})));
const stLayer=L.layerGroup();
const KIND={'Metro':'⟦Metro‖Metro⟧','Tram':'⟦Tram‖Tramvay⟧','Light rail':'⟦Light rail‖Hafif raylı⟧','Funicular':'⟦Funicular‖Füniküler⟧','Rail':'⟦Rail‖Banliyö / Marmaray⟧','Ferry pier':'⟦Ferry pier‖Vapur iskelesi⟧'};
function drawSt(){stLayer.clearLayers();const v=$('#xst').value;if(v=='none'){map.removeLayer(stLayer);return}const z=map.getZoom();
  LY.st.forEach(s=>{if(v=='ada'&&!s[4])return;if(v=='fer'&&s[4])return;L.circleMarker([s[0],s[1]],{pane:'plyr',radius:z>=13?4.5:z>=11.5?3:2,color:s[4]?'#17192a':'#0a6aa1',weight:1,fillColor:s[4]?'#fff':'#bfe3f7',fillOpacity:1}).bindTooltip('<b>'+esc(s[2])+'</b><br>'+esc(KIND[s[3]]||s[3]),{direction:'top'}).addTo(stLayer)});stLayer.addTo(map)}
const DATA_DATE=(document.querySelector('script[type="application/ld+json"]')?.textContent.match(/"dateModified": "([0-9-]+)"/)||[])[1]||'';
function fdesc(){const a=[['#fd','⟦Family‖Aile⟧'],['#ft','⟦Kind‖Tür⟧'],['#fb','⟦District‖İlçe⟧'],['#fl','⟦Tradition‖Gelenek⟧'],['#fp','⟦Placed‖Konum⟧']].filter(([i])=>$(i)&&$(i).value).map(([i,l])=>l+': '+$(i).selectedOptions[0].textContent);if(S.q)a.push('⟦Search‖Arama⟧: "'+S.q+'"');return a.length?N(F.length)+' ⟦churches shown‖kilise gösteriliyor⟧ · '+a.join(' · '):''}
function exportPng(){const sz=map.getSize(),sc=2,cv=document.createElement('canvas');cv.width=sz.x*sc;cv.height=sz.y*sc;const g=cv.getContext('2d');g.scale(sc,sc);g.fillStyle='#c9d6e6';g.fillRect(0,0,sz.x,sz.y);g.lineJoin='round';
  const P=c=>{const p=map.latLngToContainerPoint([c[1],c[0]]);return [p.x,p.y]};
  const poly=gm=>{g.beginPath();(gm.type=='Polygon'?[gm.coordinates]:gm.coordinates).forEach(pg=>pg.forEach(r=>{r.forEach((c,i)=>{const p=P(c);i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1])});g.closePath()}))};
  const late=[];D.nta.features.forEach(f=>{const s=ntaStyle(f);poly(f.geometry);g.globalAlpha=1;g.fillStyle='#fff';g.fill('evenodd');g.globalAlpha=$('#xbase').value=='sat'?1:s.fillOpacity;g.fillStyle=s.fillColor;g.fill('evenodd');g.globalAlpha=1;if(s.weight>1)late.push(f);else{g.strokeStyle=s.color;g.lineWidth=s.weight;g.stroke()}});
  if($('#xbor').checked){g.strokeStyle='#17192a';g.lineWidth=1.4;D.boro.forEach(f=>{poly(f.geometry);g.stroke()})}
  late.forEach(f=>{poly(f.geometry);g.strokeStyle='#17192a';g.lineWidth=2.6;g.stroke()});
  if($('#xsub').checked)LY.lines.forEach(x=>{g.strokeStyle=x.c;g.lineWidth=2.4;x.g.forEach(q=>{g.beginPath();q.forEach((c,i)=>{const p=P(c);i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1])});g.stroke()})});
  if($('#xst').value!='none')LY.st.forEach(s=>{const v=$('#xst').value;if(v=='ada'&&!s[4])return;if(v=='fer'&&s[4])return;const p=P([s[1],s[0]]),z=map.getZoom();g.beginPath();g.arc(p[0],p[1],z>=13?4.5:z>=11.5?3:2,0,7);g.fillStyle=s[4]?'#fff':'#bfe3f7';g.fill();g.strokeStyle=s[4]?'#17192a':'#0a6aa1';g.lineWidth=1;g.stroke()});
  if(ptsVisible()){const dark=S.dot=='dark'||(S.dot=='auto'&&S.m!='none'),z=map.getZoom(),r=dark?(z>=13?4.5:3):(z>=13?6:4.5);F.forEach(c=>{if(c.la==null)return;const p=P([c.lo,c.la]);g.beginPath();g.arc(p[0],p[1],r,0,7);g.fillStyle=dark?'#17192a':DEN[c.g][1];g.fill();g.strokeStyle='#fff';g.lineWidth=1;g.stroke()})}
  if($('#xlab').checked&&map.getZoom()>=11){g.font='700 13px "Public Sans",system-ui,sans-serif';g.textAlign='center';g.lineWidth=4;g.strokeStyle='#fff';g.fillStyle='#17192a';D.boro.forEach(f=>{const n=f.properties.n,c=[f.properties.c[1],f.properties.c[0]],p=P(c);g.strokeText(n,p[0],p[1]);g.fillText(n,p[0],p[1])})}
  const any=anyFilter(),cl=S.m=='none'?[]:cols(),ml=S.m=='none'?'':(S.unit=='bor'?'⟦Districts‖İlçeler⟧: ':'⟦Neighbourhoods‖Mahalleler⟧: ')+MEAS[S.m][0];g.font='12px "Public Sans",system-ui,sans-serif';const bw=Math.min(sz.x-24,Math.max(330,g.measureText(ml).width+24)),bh=(S.m=='none'?62:120)+(fdesc()?16:0),x0=12,y0=sz.y-bh-12;g.textAlign='left';
  g.fillStyle='rgba(255,255,255,.95)';g.fillRect(x0,y0,bw,bh);g.strokeStyle='#d9dce6';g.lineWidth=1;g.strokeRect(x0,y0,bw,bh);g.fillStyle='#17192a';g.font='700 14px "Public Sans",system-ui,sans-serif';
  g.fillText('⟦Istanbul Churches and Istanbul Data‖İstanbul Kiliseleri ve İstanbul Verileri⟧',x0+10,y0+20);g.font='12px "Public Sans",system-ui,sans-serif';let y=y0+38;if(fdesc()){g.fillText(fdesc(),x0+10,y,bw-20);y+=16}
  if(S.m!='none'){g.fillText(ml,x0+10,y,bw-20);y+=8;const w=(bw-20)/cl.length;cl.forEach((c,i)=>{g.fillStyle=c;g.fillRect(x0+10+i*w,y,w,12)});g.strokeStyle='#d9dce6';g.strokeRect(x0+10,y,bw-20,12);y+=26;g.fillStyle='#5d6278';g.fillText('⟦Lowest: under‖En düşük: ⟧ '+fmt(S.m,breaks[0]??vals[0])+'⟦‖ altı⟧',x0+10,y);g.textAlign='right';g.fillText(fmt(S.m,breaks[breaks.length-1]??vals[vals.length-1])+' ⟦or more‖ve üzeri⟧',x0+bw-10,y);g.textAlign='left';y+=16;g.fillText('⟦Darker = higher. Colours are not affected by filters.‖Koyu = yüksek. Renkler filtrelerden etkilenmez.⟧',x0+10,y,bw-20);y+=16}
  g.fillStyle='#5d6278';g.fillText((ptsVisible()?(any?N(F.length)+' / ':'')+N(D.cong.length)+' ⟦churches with a source‖kaynaklı kilise⟧ · ':'')+'churchmaps.org/istanbul · ⟦data‖veri⟧ '+DATA_DATE+' · ODbL · '+new Date().toISOString().slice(0,10),x0+10,y,bw-20);
  cv.toBlob(b=>{const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='istanbul_church_map.png';a.click()},'image/png')}
const SMALL=matchMedia('(max-width:860px)').matches;
function fit(){map.fitBounds(SGB,{paddingTopLeft:[SMALL?8:230,8],paddingBottomRight:[8,SMALL?40:8]})}fit();

/* ---------- filters */
function pass(c){if(S.den&&c.g!=S.den)return false;if(S.tier&&c.ti!=S.tier)return false;if(S.bor&&c.b!=S.bor)return false;if(S.prec&&c.p!=S.prec)return false;if(S.lang&&c.tr!=S.lang)return false;
  if(S.q){const q=S.q.toLocaleLowerCase(LOC);if(!(c.n+' '+(c.n2||'')+' '+c.nt+' '+c.b+' '+c.t+' '+c.dn+' '+c.fm).toLocaleLowerCase(LOC).includes(q))return false}return true}
let F=[];
const anyFilter=()=>!!(S.den||S.tier||S.bor||S.lang||S.prec||S.q);
function scopeNote(){if(S.m=='none'||!anyFilter())return '';return '<div class="scope" role="note">'+'⟦Area colours come from public data and all churches on the map, and are not affected by your filters. Filters change the list and the dots only.‖Alan renkleri kamu verilerinden ve haritadaki tüm kiliselerden hesaplanır; filtrelerinizden etkilenmez. Filtreler yalnızca listeyi ve noktaları değiştirir.⟧'+'</div>'}
const MED={};function medOf(k){if(k in MED)return MED[k];const v=NT.map(n=>nv(n,k)).filter(x=>x!=null).sort((a,b)=>a-b);return MED[k]=v.length?(v.length%2?v[(v.length-1)/2]:(v[v.length/2-1]+v[v.length/2])/2):null}
function sorted(){const k=S.sort;return F.slice().sort((a,b)=>(k=='g'?a.fm.localeCompare(b.fm,LOC):String(a[k]||'~').localeCompare(String(b[k]||'~'),LOC))||a.n.localeCompare(b.n,LOC))}
function ptsVisible(){return S.pts=='none'?false:S.pts=='all'||S.force||S.m=='none'||map.getZoom()>=11}
function drawPts(){ptLayer.clearLayers();const vis=ptsVisible();const dark=S.dot=='dark'||(S.dot=='auto'&&S.m!='none');const z=map.getZoom();
  if(vis){F.forEach(c=>{if(!c.mk)return;const sel=S.sel==c.id;c.mk.setStyle({radius:sel?8:dark?(z>=13?4.5:3):(z>=13?6:4.5),fillColor:dark?'#17192a':DEN[c.g][1],fillOpacity:1,color:sel?'#17192a':'#fff',weight:sel?3:1});ptLayer.addLayer(c.mk)});if(!map.hasLayer(ptLayer))map.addLayer(ptLayer)}
  else if(map.hasLayer(ptLayer))map.removeLayer(ptLayer);
  $('#zoomhint').hidden=vis||S.pts=='none';$('#bpts').textContent=S.pts=='none'?'⟦Show churches‖Kiliseleri göster⟧':'⟦Hide churches‖Kiliseleri gizle⟧'}
const KINDC={d:'⟦building‖bina⟧',s:'⟦congregation‖cemaat⟧'};
function render(){F=D.cong.filter(pass);const any=anyFilter();
  $('#count').textContent=(any?N(F.length)+' / '+N(D.cong.length):'⟦All‖Tüm⟧ '+N(D.cong.length))+' ⟦churches shown‖kilise gösteriliyor⟧';
  const L2=$('#list');L2.innerHTML='';const rows=sorted();
  rows.slice(0,S.limit).forEach(c=>{const b=document.createElement('button');b.className='rowb'+(S.sel==c.id?' sel':'');b.setAttribute('role','listitem');
    b.innerHTML='<i class="dt" style="background:'+DEN[c.g][1]+'"></i><span><b>'+esc(c.n)+'</b><span>'+esc(c.dn)+' · '+esc(c.nt?c.nt+', '+c.b:(c.b||'⟦not placed‖yerleştirilmedi⟧'))+'</span></span><span class="r">'+KINDC[c.ti]+'</span>';
    b.onclick=()=>openCong(c,true);L2.appendChild(b)});
  if(rows.length>S.limit){const m=document.createElement('button');m.className='xbtn more';m.textContent='⟦Show more‖Daha fazla göster⟧ ('+Math.min(60,rows.length-S.limit)+')';m.onclick=()=>{S.limit+=60;render()};L2.appendChild(m)}
  if(!rows.length)L2.innerHTML='<p class="pad hint">⟦No church on this map matches. It may simply not be collected yet.‖Bu haritada eşleşen kilise yok. Henüz toplanmamış olabilir.⟧</p>';
  drawPts();legend();if(S.view=='table')drawTable();hash()}

/* ---------- area colours + legend */
function recolour(){vals=[];if(S.m!='none'){if(S.unit=='bor')vals=BORO.map(b=>BV[b][S.m]).filter(v=>v!=null);else NT.forEach(n=>{if(n.res){const v=valOf(n);if(v!=null)vals.push(v)}});vals.sort((a,b)=>a-b)}
  const k=S.unit=='bor'?Math.min(5,vals.length):8;breaks=[];for(let i=1;i<k;i++)breaks.push(vals[Math.floor(i*vals.length/k)]);
  breaks=breaks.filter((b,i,a)=>a.indexOf(b)==i);
  both();ntaLayer.setStyle(ntaStyle);front();legend();drawPts();
  $('#wmnote').textContent=S.m=='none'?'':MEAS[S.m][2]}
function legend(){const el=$('#wlegend');const dark=S.dot=='dark'||(S.dot=='auto'&&S.m!='none');
  const keys='<div class="keys">'+(dark?'<span><i style="background:#17192a"></i>⟦church shown‖kilise⟧</span>':Object.keys(DEN).map(k=>'<span><i style="background:'+DEN[k][1]+'"></i>'+DEN[k][0]+'</span>').join(''))+'<span><i class="sq" style="background:#d4d7de"></i>⟦few or no residents‖nüfus yok ya da çok az⟧</span>'+($('#xst').value!='none'?'<span><i style="background:#fff;border-color:#17192a"></i>⟦rail station‖raylı sistem istasyonu⟧</span><span><i style="background:#bfe3f7;border-color:#0a6aa1"></i>⟦ferry pier‖vapur iskelesi⟧</span>':'')+(S.m!='none'?'<span><i class="sq" style="background:#f4f2ec"></i>⟦no figure‖veri yok⟧</span>':'')+'</div>';
  if(S.m=='none'){el.innerHTML='<h3><span>⟦Churches shown, by family‖Kiliseler, ailesine göre⟧</span><button data-go="w">⟦Change‖Değiştir⟧</button></h3><div class="sub">⟦No area colours‖Alan rengi yok⟧</div>'+keys;return}
  const n=breaks.length+1,cl=cols();
  el.innerHTML='<h3><span>'+esc(MEAS[S.m][0])+'</span><span class="hb"><button data-go="w">⟦Change‖Değiştir⟧</button><button type="button" class="wmoff" id="wmoff" title="⟦Turn off area colours‖Alan renklerini kapat⟧" aria-label="⟦Turn off area colours‖Alan renklerini kapat⟧">×</button></span></h3><div class="sub">⟦Area colours‖Alan renkleri⟧</div>'+
   (S.m2&&S.m2!=S.m?'<div class="m2row"><span>⟦Comparing with‖Karşılaştırılan⟧ <b>'+esc(MEAS[S.m2][0])+'</b>'+(S.unit!='nta'?' ⟦(neighbourhoods only)‖(yalnızca mahalleler)⟧':'')+'</span><button type="button" id="wm2off" title="⟦Remove second measure‖İkinci ölçüyü kaldır⟧" aria-label="⟦Remove second measure‖İkinci ölçüyü kaldır⟧">×</button></div>':'')+
   '<div class="seg2"><button data-u="nta" aria-pressed="'+(S.unit=='nta')+'">'+N(NT.filter(n=>n.res).length)+' ⟦neighbourhoods‖mahalle⟧</button><button data-u="bor" aria-pressed="'+(S.unit=='bor')+'">'+BORO.length+' ⟦districts‖ilçe⟧</button></div>'+
   '<div style="margin-top:8px">⟦Darker areas have a <b>higher</b> figure.‖Koyu alanlarda değer <b>daha yüksektir</b>.⟧</div><div class="ramp">'+cl.map((c,i)=>'<button style="background:'+c+'" class="'+(S.cls!=null&&S.cls!=i?'off':'')+'" data-c="'+i+'" aria-pressed="'+(S.cls===i)+'" aria-label="⟦Highlight group‖Grubu vurgula⟧ '+(i+1)+' / '+n+'"></button>').join('')+'</div>'+
   '<div class="ends"><span><b>⟦Lowest‖En düşük⟧</b> · ⟦under‖<⟧ '+fmt(S.m,breaks[0]??vals[0])+'</span><span>'+fmt(S.m,breaks[breaks.length-1]??vals[vals.length-1])+' ⟦or more‖ve üzeri⟧ · <b>⟦Highest‖En yüksek⟧</b></span></div>'+
   (S.cls!=null?'<button type="button" class="xbtn" id="clsclr" style="margin-top:4px">✕ ⟦Show all areas‖Tüm alanları göster⟧</button>':'')+'<div class="hint">⟦Click a colour to highlight areas; click again to clear.‖Alanları vurgulamak için bir renge tıklayın; temizlemek için yeniden tıklayın.⟧ '+(S.unit=='nta'?'⟦Eight equal groups of neighbourhoods.‖Mahalleler sekiz eşit gruba ayrılır.⟧':'⟦District figures are residents-weighted means of their neighbourhoods.‖İlçe değerleri, mahallelerinin nüfusa göre ağırlıklı ortalamasıdır.⟧')+'</div>'+
   (Q2?'<div class="hint" style="color:var(--ink)"><b>⟦Compared with‖Karşılaştırılan⟧:</b> '+esc(MEAS[S.m2][0])+'. ⟦Dark outline: the‖Koyu çerçeve: ikisinde de en yüksek çeyrekteki⟧ '+Q2.hi.size+' ⟦neighbourhoods in the highest quarter on both.‖mahalle.⟧ '+(Math.abs(Q2.rs)<.2?'⟦The two show little link‖İkisi arasında zayıf ilişki var⟧':Q2.rs>0?'⟦The two rise together‖İkisi birlikte artıyor⟧':'⟦The two move in opposite directions‖İkisi ters yönde hareket ediyor⟧')+' (⟦rank correlation‖sıra korelasyonu⟧ '+(Q2.rs>0?'+':'−')+Math.abs(Q2.rs).toFixed(2)+').</div>'+scatter()+'<div class="hint">⟦Left to right: the first measure. Bottom to top: the second. This compares areas, not people.‖Soldan sağa: birinci ölçü. Aşağıdan yukarı: ikinci ölçü. Bu, kişileri değil alanları karşılaştırır.⟧</div>':'')+
   scopeNote()+(S.cc&&S.unit=='nta'?'<div class="hint" style="color:var(--ink)"><b>⟦Dark outline:‖Koyu çerçeve:⟧</b> ⟦neighbourhoods in the top fifth of the distance gap under the main method and all four variants (Findings). A place to look, not proof that no one there is served.‖ana yöntemde ve dört varyantın hepsinde uzaklık açığının en üst beşte birindeki mahalleler (Bulgular). Bakılacak bir yer; oradaki kimseye hizmet edilmediğinin kanıtı değil.⟧</div>':'')+keys}

/* ---------- cards */
const km=d=>d<1000?N(Math.round(d/10)*10)+' m':(d/1000).toLocaleString(LOC,{maximumFractionDigits:1})+' km';
function near(c){if(c.la==null)return[];return D.cong.filter(o=>o!==c&&o.la!=null).map(o=>[Math.hypot((o.la-c.la)*111132,(o.lo-c.lo)*84000),o]).sort((a,b)=>a[0]-b[0]).slice(0,5)}
function ntaRows(n,ks){return ks.map(k=>{const a=n.m[k];if(!a||a[0]==null)return'';return '<dt>'+esc(MEAS[k][0])+'</dt><dd>'+fmt(k,a[0])+'</dd>'}).join('')}
const FORM='https://docs.google.com/forms/d/e/1FAIpQLSdaLDKCJtkuvz92Xxd69RItHqAGXkJtExk556lm7zQhsX7q_A/viewform?usp=pp_url&entry.548406283=';
function openCong(c,fly){S.sel=c.id;const n=ntaKey[c.b+'|'+c.nt];const nr=near(c);
  $('#card').innerHTML='<button class="x" aria-label="⟦Close‖Kapat⟧">×</button><div class="tag"><i style="background:'+DEN[c.g][1]+'"></i>'+esc(c.fm)+'</div><h2>'+esc(c.n)+'</h2>'+(c.n2?'<div class="hint" style="margin:-4px 0 6px">'+esc(c.n2)+'</div>':'')+
  '<div class="acts" data-track-links>'+(c.w?'<a class="p" href="'+esc(c.w)+'" target="_blank" rel="noopener">⟦Website‖Web sitesi⟧</a>':'')+(c.la!=null&&c.p!='approx'?'<a href="https://www.google.com/maps/dir/?api=1&destination='+c.la+','+c.lo+'" target="_blank" rel="noopener">⟦Directions‖Yol tarifi⟧</a>':'')+'</div>'+
  '<dl><dt>⟦Tradition‖Gelenek⟧</dt><dd>'+esc(c.dn)+'</dd><dt>⟦Kind‖Tür⟧</dt><dd>'+(c.ti=='d'?'⟦a church building of a historic community‖tarihî bir cemaatin kilise binası⟧':'⟦a congregation meeting in rented or shared premises‖kiralık ya da paylaşılan bir mekânda toplanan cemaat⟧')+'</dd><dt>⟦Where‖Nerede⟧</dt><dd>'+(c.nt?esc(c.nt)+' ⟦neighbourhood‖Mahallesi⟧, '+esc(c.b):(c.b?esc(c.b):'⟦not placed‖yerleştirilmedi⟧'))+'</dd>'+
  '<dt>⟦Placed‖Konum⟧</dt><dd>'+(PLACED[c.p]||'')+'</dd>'+(c.note&&LANG=='en'?'<dt>Notes</dt><dd>'+esc(c.note)+'</dd>':'')+
  '<dt>⟦Sources‖Kaynaklar⟧</dt><dd>'+c.src.map(u=>'<a href="'+esc(u)+'" target="_blank" rel="noopener">'+esc(u.replace(/^https?:\/\/(www\.)?/,'').replace(/\/.*$/,''))+'</a>').join(' · ')+'</dd></dl>'+
  '<div class="acts"><a href="'+FORM+encodeURIComponent('Istanbul')+'&entry.1441570265='+encodeURIComponent(c.id)+'&entry.1167848096='+encodeURIComponent(c.n)+'" target="_blank" rel="noopener">⟦Report a correction‖Düzeltme bildir⟧</a></div>'+
  (n&&n.res?'<h3>⟦Its neighbourhood‖Mahallesi⟧: '+esc(n.n)+'</h3><dl>'+ntaRows(n,['pop','chg13','dens'])+'</dl>':'')+
  (nr.length?'<h3>⟦Nearest churches on this map‖Bu haritadaki en yakın kiliseler⟧</h3><ul>'+nr.map(([d,o])=>'<li><button data-c="'+o.id+'">'+esc(o.n)+' <small>'+esc(o.fm)+' · '+km(d)+'</small></button></li>').join('')+'</ul>':'')+
  '<div class="ednote">⟦Attendance, membership and finances are not shown: they are not published, and this map does not estimate them. Many historic churches hold services only on some Sundays or feast days; check with the church or its patriarchate before visiting.‖Katılım, üye sayısı ve mali bilgiler gösterilmez: yayımlanmazlar ve bu harita bunları tahmin etmez. Birçok tarihî kilisede ayin yalnızca bazı pazar günleri ya da bayramlarda yapılır; ziyaretten önce kiliseye ya da bağlı olduğu patrikhaneye danışın.⟧</div>';
  $('#card').hidden=false;document.dispatchEvent(new CustomEvent('cm:church',{detail:{name:c.n}}));if(S.view!='map')setView('map');if(fly&&c.la!=null)map.flyTo([c.la,c.lo],Math.max(map.getZoom(),16),{duration:.6});if(c.la!=null)S.force=true;render();$('#card').focus({preventScroll:true})}
function refLine(n){if(S.m=='none'||!n.res)return '';const v=nv(n,S.m),md=medOf(S.m);return '<div class="refline"><b>'+esc(MEAS[S.m][0])+'</b>: '+fmt(S.m,v)+' ⟦here‖burada⟧ · '+(md==null?'':fmt(S.m,md)+' ⟦in the middle Istanbul neighbourhood‖ortanca İstanbul mahallesinde⟧')+'<small>⟦Source‖Kaynak⟧: '+esc(MEAS[S.m][2])+'</small></div>'}
function openNta(n,l){S.sel=null;const here=D.cong.filter(c=>c.nt==n.n&&c.b==n.b);
  const gr=n.gr,NG=D.gap.n,nc=byId[n.nc];
  const fam=['O','A','C','P'].map(f=>{const c=byId[n.nf[f]],a=n.m['line'+f];return '<dt>'+esc(FAMN[f])+'</dt><dd>'+esc(c.n)+(c.nt?' ('+esc(c.nt)+', '+esc(c.b)+')':'')+' · '+fmt('line',a[0])+'</dd>'}).join('');
  $('#card').innerHTML='<button class="x" aria-label="⟦Close‖Kapat⟧">×</button><div class="tag">⟦Neighbourhood‖Mahalle⟧ · '+esc(n.b)+'</div><h2>'+esc(n.n)+'</h2>'+refLine(n)+
  (n.res?'<dl><dt>⟦Residents, end of 2022‖Nüfus, 2022 sonu⟧</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd><dt>⟦Earlier years‖Önceki yıllar⟧</dt><dd>'+[['2013',n.p13],['2017',n.p17]].map(([y,v])=>y+': '+(v==null?'–':N(v))).join(' · ')+'</dd>'+ntaRows(n,['chg13','chg17','dens'])+'</dl>'+
   '<h3>⟦Getting to church‖Kiliseye ulaşım⟧</h3><dl><dt>⟦Nearest church on this map‖Bu haritadaki en yakın kilise⟧</dt><dd>'+(nc?'<button class="lnk" data-c="'+nc.id+'">'+esc(nc.n)+'</button>':'–')+'</dd>'+ntaRows(n,['line','walk'])+'</dl>'+
   '<h3>⟦Nearest church of each family‖Her aileden en yakın kilise⟧</h3><dl>'+fam+'</dl>'+
   (gr?'<h3>⟦Distance gap‖Uzaklık açığı⟧</h3><dl><dt>⟦Score‖Puan⟧</dt><dd>'+fmt('gap',n.m.gap[0])+' / 100</dd><dt>⟦Rank‖Sıra⟧</dt><dd>'+gr[0]+' / '+NG+' ⟦(1 = most residents furthest away)‖(1 = en kalabalık ve en uzak)⟧</dd><dt>⟦Rank range‖Sıra aralığı⟧</dt><dd>'+gr[1]+'–'+gr[2]+' ⟦across the main method and four variants‖ana yöntem ve dört varyantta⟧</dd><dt>⟦Parts (0–100)‖Bileşenler (0–100)⟧</dt><dd>⟦distance‖uzaklık⟧ '+gr[3][0]+' · ⟦residents‖nüfus⟧ '+gr[3][1]+'</dd>'+(n.cc=='l'?'<dt>⟦Robust‖Sağlam⟧</dt><dd>⟦in the top fifth under every variant‖her varyantta en üst beşte birde⟧</dd>':'')+'</dl>':'')+
   '<div class="acts"><button id="zoomnta">⟦Zoom to this neighbourhood‖Bu mahalleye yakınlaş⟧</button></div>'+
   '<h3>⟦Churches here‖Buradaki kiliseler⟧: '+here.length+'</h3>'+(here.length?'<ul>'+here.map(o=>'<li><button data-c="'+o.id+'">'+esc(o.n)+' <small>'+esc(o.fm)+'</small></button></li>').join('')+'</ul>':'<p class="hint">⟦No church on this map is in this neighbourhood. The list is a sourced directory: small congregations without a published address are not shown.‖Bu haritada bu mahallede kilise yok. Liste kaynaklı bir rehberdir: adresini yayımlamayan küçük cemaatler gösterilmez.⟧</p>')+
   '<div class="ednote">⟦Turkey’s population register does not record religion, so no figures on Christians or any other faith are shown or estimated for neighbourhoods.‖Türkiye’nin nüfus kayıtları dini kaydetmez; bu nedenle mahalleler için Hristiyanlar ya da başka bir inanç hakkında veri gösterilmez veya tahmin edilmez.⟧</div>':'<p>⟦Few or no residents (fewer than 100 at the end of 2022): forest, industrial, airport or military land.‖Nüfus yok ya da çok az (2022 sonunda 100’ün altında): orman, sanayi, havalimanı veya askerî alan.⟧</p>');
  $('#card').hidden=false;const z=$('#zoomnta');if(z)z.onclick=()=>map.fitBounds(l.getBounds(),{padding:[30,30]});render();$('#card').focus({preventScroll:true})}
$('#card').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.classList.contains('x')){$('#card').hidden=true;S.sel=null;render();const q=$('#q');if(q)q.focus({preventScroll:true});return}
  if(b.dataset.c){const c=byId[b.dataset.c];if(c)openCong(c,true)}});

/* ---------- table */
let tsort=['n',1];
const PLN={osm:'⟦building‖bina⟧',listed:'⟦directory point‖rehber noktası⟧',approx:'⟦approximate‖yaklaşık⟧',none:'⟦not placed‖yok⟧'};
function drawTable(){const cols=[['n','⟦Church‖Kilise⟧'],['g','⟦Family‖Aile⟧'],['dn','⟦Tradition‖Gelenek⟧'],['ti','⟦Kind‖Tür⟧'],['b','⟦District‖İlçe⟧'],['nt','⟦Neighbourhood‖Mahalle⟧'],['p','⟦Placed‖Konum⟧']];
  const v=(c,k)=>k=='g'?c.fm:k=='ti'?KINDC[c.ti]:k=='p'?PLN[c.p]:c[k]||'';
  const rows=F.slice().sort((a,b)=>tsort[1]*String(v(a,tsort[0])).localeCompare(String(v(b,tsort[0])),LOC));
  $('#tcount').textContent=N(rows.length)+' ⟦churches‖kilise⟧';
  $('#tbl').innerHTML='<thead><tr>'+cols.map(c=>'<th data-k="'+c[0]+'">'+c[1]+(tsort[0]==c[0]?(tsort[1]>0?' ▲':' ▼'):'')+'</th>').join('')+'</tr></thead><tbody>'+rows.map(c=>'<tr data-c="'+c.id+'">'+cols.map(k=>'<td>'+esc(v(c,k[0]))+'</td>').join('')+'</tr>').join('')+'</tbody>'}
$('#tbl').addEventListener('click',e=>{const th=e.target.closest('th');if(th){tsort=[th.dataset.k,tsort[0]==th.dataset.k?-tsort[1]:1];drawTable();return}const tr=e.target.closest('tr[data-c]');if(tr)openCong(byId[tr.dataset.c],true)});
function csv(){const h=['id','name','other_name','family','tradition','kind','district','neighbourhood','placed','website','sources','latitude','longitude'];const q=s=>'"'+String(s??'').replace(/"/g,'""')+'"';
  return [h.join(',')].concat(sorted().map(c=>[c.id,c.n,c.n2,c.fm,c.dn,KINDC[c.ti],c.b,c.nt,PLN[c.p],c.w,c.src.join(' '),c.p=='approx'?'':c.la,c.p=='approx'?'':c.lo].map(q).join(','))).join('\n')}
function dl(){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+csv()],{type:'text/csv'}));a.download='istanbul_churches.csv';a.click()}
$('#xcsv').onclick=dl;$('#tcsv').onclick=dl;
$('#xcopy').onclick=async()=>{const t=csv().split('\n').map(r=>r.replace(/","/g,'\t').replace(/^"|"$/g,'')).join('\n');try{await navigator.clipboard.writeText(t);$('#xcopy').textContent='⟦Copied‖Kopyalandı⟧'}catch(e){$('#xcopy').textContent='⟦Copy failed‖Kopyalanamadı⟧'}setTimeout(()=>$('#xcopy').textContent='⟦Copy list‖Listeyi kopyala⟧',1500)};

/* ---------- findings + method */
function bars(rows,max){return '<div class="bars">'+rows.map(r=>'<span>'+esc(r[0])+'</span><span class="bar">'+r[1].map(([v,c])=>'<i style="width:'+(100*v/max)+'%;background:'+c+'"></i>').join('')+'</span><span class="v">'+esc(r[2])+'</span>').join('')+'</div>'}
FINDINGS_ABOUT

/* ---------- views, panels, controls */
function setView(v){S.view=v;$$('.views button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v==v));$('#app').hidden=v!='map';$('#view-find').hidden=v!='find';$('#view-table').hidden=v!='table';$('#view-about').hidden=v!='about';
  if(v=='map')setTimeout(()=>map.invalidateSize(),0);if(v=='table')drawTable();hash()}
function setPane(p){$$('.uxtab').forEach(b=>b.setAttribute('aria-pressed',b.dataset.p==p));['c','w','x'].forEach(k=>$('#pane-'+k).hidden=k!=p)}
$$('.views button').forEach(b=>b.onclick=()=>setView(b.dataset.v));$$('.uxtab').forEach(b=>b.onclick=()=>setPane(b.dataset.p));
document.addEventListener('click',e=>{const g=e.target.closest('[data-go]');if(!g)return;e.preventDefault();const k=g.dataset.go;if(k=='about')setView('about');else{$('#app').classList.remove('noside');setPane(k);map.invalidateSize()}});
$('#wlegend').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.id=='clsclr'){S.cls=null;ntaLayer.setStyle(ntaStyle);legend();return}if(b.id=='wmoff'){const s=$('#wm');s.value='none';s.dispatchEvent(new Event('change'));return}if(b.id=='wm2off'){const s=$('#wm2');s.value='';s.dispatchEvent(new Event('change'));return}if(b.dataset.u){S.unit=b.dataset.u;$('#wunit').value=S.unit;S.cls=null;recolour();hash()}else if(b.dataset.c!=null){const c=+b.dataset.c;S.cls=S.cls===c?null:c;ntaLayer.setStyle(ntaStyle);legend()}});
function dseg(){$('#fd').innerHTML='<option value="">⟦All families‖Tüm aileler⟧</option>'+Object.keys(DEN).map(k=>'<option value="'+k+'">'+esc(DEN[k][0])+' ('+D.cong.filter(c=>c.g==k).length+')</option>').join('');$('#fd').value=S.den;$('#ft').value=S.tier}
$('#fb').innerHTML='<option value="">⟦Any‖Tümü⟧</option>'+BORO.filter(b=>D.cong.some(c=>c.b==b)).map(b=>'<option>'+b+'</option>').join('');
{const cnt={};D.cong.forEach(c=>cnt[c.tr]=(cnt[c.tr]||0)+1);$('#fl').innerHTML='<option value="">⟦Any‖Tümü⟧</option>'+Object.keys(TRN).filter(k=>cnt[k]).map(k=>'<option value="'+k+'">'+esc(TRN[k])+' ('+cnt[k]+')</option>').join('')}
const GRP=[...new Set(Object.values(MEAS).map(m=>m[3]).filter(Boolean))],opts=GRP.map(g=>'<optgroup label="'+esc(g)+'">'+Object.keys(MEAS).filter(k=>MEAS[k][3]==g).map(k=>'<option value="'+k+'">'+esc(MEAS[k][0])+'</option>').join('')+'</optgroup>').join('');
$('#wm').innerHTML='<option value="none">'+esc(MEAS.none[0])+'</option>'+opts;$('#wm2').innerHTML='<option value="">⟦None‖Yok⟧</option>'+opts;
const bind=(id,key,fn)=>$(id).addEventListener(id=='#q'?'input':'change',e=>{S[key]=e.target.value;S.limit=60;fn()});
bind('#fd','den',render);bind('#ft','tier',render);bind('#fb','bor',render);bind('#fl','lang',render);bind('#fp','prec',render);bind('#q','q',render);bind('#sort','sort',render);
bind('#wm','m',()=>{S.cls=null;if(S.m=='none'){S.m2='';$('#wm2').value=''}recolour();hash()});bind('#wm2','m2',()=>{recolour();hash()});bind('#wsch','sch',recolour);bind('#wunit','unit',()=>{S.cls=null;recolour()});bind('#wpts','pts',drawPts);bind('#wdot','dot',()=>{drawPts();legend()});
$('#wcc').onchange=e=>{S.cc=e.target.checked;ntaLayer.setStyle(ntaStyle);front();legend();hash()};$('#ncc').textContent=NT.filter(n=>n.cc=='l').length;
$('#xbase').onchange=()=>{if($('#xbase').value=='sat')sat.addTo(map);else map.removeLayer(sat);ntaLayer.setStyle(ntaStyle)};
$('#xbor').onchange=e=>e.target.checked?borLayer.addTo(map):map.removeLayer(borLayer);$('#xlab').onchange=e=>{if(e.target.checked)labZ();else map.removeLayer(labLayer)};$('#xnp').onchange=()=>ntaLayer.setStyle(ntaStyle);
$('#xsub').onchange=e=>{e.target.checked?subLayer.addTo(map):map.removeLayer(subLayer);hash()};$('#xst').onchange=()=>{drawSt();legend();hash()};
$('#xst').options[1].textContent='⟦All rail stations and ferry piers‖Tüm istasyonlar ve iskeleler⟧ ('+LY.st.length+')';$('#xst').options[2].textContent='⟦Rail stations only‖Yalnızca raylı sistem istasyonları⟧ ('+LY.st.filter(s=>s[4]).length+')';$('#xst').options[3].textContent='⟦Ferry piers only‖Yalnızca vapur iskeleleri⟧ ('+LY.st.filter(s=>!s[4]).length+')';
$('#bexp').onclick=exportPng;
$('#shownow').onclick=()=>{S.force=true;drawPts()};
$('#bpts').onclick=()=>{S.pts=S.pts=='none'?'all':'none';$('#wpts').value=S.pts;drawPts()};
$('#blegend').onclick=()=>{const h=!$('#wlegend').hidden;$('#wlegend').hidden=h;$('#blegend').textContent=h?'⟦Show legend ▴‖Lejantı göster ▴⟧':'⟦Hide legend ▾‖Lejantı gizle ▾⟧'};
$('#sidetog').onclick=()=>{const h=$('#app').classList.toggle('noside');$('#sidetog').textContent=h?'⟦▶ Show panel‖▶ Paneli göster⟧':'⟦◀ Hide panel‖◀ Paneli gizle⟧';$('#sidetog').setAttribute('aria-expanded',!h);map.invalidateSize()};
map.on('zoomend',()=>{drawPts();labZ();if($('#xst').value!='none')drawSt();hash()});map.on('moveend',()=>hash());
$('#uxcopy').onclick=async()=>{try{await navigator.clipboard.writeText(location.href);$('#uxcopy').textContent='⟦Link copied‖Bağlantı kopyalandı⟧'}catch(e){$('#uxcopy').textContent='⟦Copy failed‖Kopyalanamadı⟧'}setTimeout(()=>$('#uxcopy').textContent='⟦Copy link‖Bağlantıyı kopyala⟧',1500)};
let ready=false;
function hash(){if(!ready)return;const p=new URLSearchParams();if(S.view!='map')p.set('v',S.view);if(S.m!='line')p.set('m',S.m);if(S.unit!='nta')p.set('u',S.unit);if(S.m2)p.set('m2',S.m2);if(S.cc)p.set('cc','1');{const ly=($('#xsub').checked?'s':'')+({all:'t',ada:'a',fer:'f'}[$('#xst').value]||'');if(ly)p.set('ly',ly)}if(S.den)p.set('d',S.den);if(S.tier)p.set('t',S.tier);if(S.bor)p.set('b',S.bor);if(S.lang)p.set('l',S.lang);if(S.q)p.set('q',S.q);if(S.sel)p.set('c',S.sel);
  const c=map.getCenter();p.set('at',c.lat.toFixed(4)+','+c.lng.toFixed(4)+','+map.getZoom());
  const h=p.toString();history.replaceState(null,'',h?'#'+h:location.pathname+location.search)}
(function init(){if(SMALL){$('#wlegend').hidden=true;$('#blegend').textContent='⟦Show legend ▴‖Lejantı göster ▴⟧'}const p=new URLSearchParams(location.hash.slice(1));if(MEAS[p.get('m')])S.m=p.get('m');if(p.get('u')=='bor')S.unit='bor';if(MEAS[p.get('m2')]&&p.get('m2')!='none')S.m2=p.get('m2');S.cc=p.get('cc')=='1';$('#wm2').value=S.m2;$('#wcc').checked=S.cc;
  {const ly=p.get('ly')||'';if(ly.includes('s')){$('#xsub').checked=true;subLayer.addTo(map)}if(ly.includes('t')||ly.includes('a')||ly.includes('f')){$('#xst').value=ly.includes('a')?'ada':ly.includes('f')?'fer':'all';drawSt()}}if(DEN[p.get('d')])S.den=p.get('d');if(['d','s'].includes(p.get('t')))S.tier=p.get('t');if(BORO.includes(p.get('b')))S.bor=p.get('b');if(TRN[p.get('l')])S.lang=p.get('l');S.q=p.get('q')||'';
  $('#wm').value=S.m;$('#wunit').value=S.unit;$('#fb').value=S.bor;$('#fl').value=S.lang;$('#q').value=S.q;
  {const at=(p.get('at')||'').split(',').map(Number);if(at.length==3&&at.every(isFinite))map.setView([at[0],at[1]],at[2])}
  $('#abouthead').textContent='⟦About this list:‖Bu liste hakkında:⟧ '+N(D.cong.length)+' ⟦Istanbul churches with a source‖kaynaklı İstanbul kilisesi⟧';dseg();findings();about();recolour();ready=true;render();
  const c=p.get('c')&&byId[p.get('c')];if(c)openCong(c,!p.get('at'));if(['find','table','about'].includes(p.get('v')))setView(p.get('v'))})();
