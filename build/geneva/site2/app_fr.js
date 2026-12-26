const N2=new Intl.NumberFormat('fr-FR',{minimumFractionDigits:2,maximumFractionDigits:2});
const TRFR={'Catholic':'Catholique','Protestant and other':'Protestante et autre','Orthodox and Eastern':'Orthodoxe et orientale'};
const LGFR={'Arabic':'arabe','English':'anglais','Chinese':'chinois','Armenian':'arménien','Russian':'russe','Malagasy':'malgache','Korean':'coréen','Portuguese':'portugais','Romanian':'roumain','Cameroonian':'camerounais','Greek':'grec','Ethiopian / Eritrean':'éthiopien / érythréen','Ukrainian':'ukrainien','Tamil':'tamoul','Swedish / Nordic':'suédois / nordique','Serbian':'serbe','Congolese':'congolais','Ivorian':'ivoirien','Iranian':'iranien','Spanish':'espagnol','German':'allemand','Polish':'polonais','Hungarian':'hongrois','Japanese':'japonais','Tagalog':'tagalog','Vietnamese':'vietnamien','Haitian':'haïtien','Italian':'italien','Dutch':'néerlandais','Brazilian':'brésilien','Indian':'indien','Filipino':'philippin','Coptic':'copte','Assyrian / Chaldean':'assyrien / chaldéen','Lebanese':'libanais'};
const SENSFR={'Walk limit 10 minutes (800 m)':'Limite de marche 10 minutes (800 m)','Walk limit 20 minutes (1,600 m)':'Limite de marche 20 minutes (1 600 m)','Need = social housing (HLM) share':'Besoin = part de logement social (HLM)','Need = both measures':'Besoin = les deux mesures','Without need':'Sans le besoin','Without residents per church':'Sans les habitants par église','Without growth':'Sans la croissance'};
;
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const LOC='fr-FR',LANG='fr';D.cong.forEach(c=>{c.fm=c.ff;c.t=TRFR[c.t]||c.t;c.lt=(c.lt||[]).map(l=>LGFR[l]||l)});const DEN=Object.fromEntries(D.famfr.map(f=>[f[0],[f[1],f[2]]]));
const BORO=[...new Set(D.nta.features.filter(f=>f.properties.res).map(f=>f.properties.b))].sort();
const RAMPS={cb:['#ffffcc','#ffeda0','#fed976','#feb24c','#fd8d3c','#fc4e2a','#bd0026','#800026'],mono:['#f2f0f7','#dadaeb','#bcbddc','#9e9ac8','#807dba','#6a51a3','#54278f','#3f007d']};
const MEAS={none:['Pas de couleur (carte simple)'],
 gap:['Indice d’écart de présence d’églises (0–100)','','Trois composantes, chacune classée de 0 à 100 parmi les '+D.gap.n.toLocaleString(LOC)+' zones de 1 000 habitants ou plus, puis moyennées : besoin (taux d’aide sociale en Suisse, taux de pauvreté en France, chacun classé dans son pays), habitants par église à 15 minutes à pied, et croissance de la population. Plus haut = écart plus grand. Aucun des deux pays ne publie la religion par commune : il n’y a donc pas de composante « non chrétiens ». Touchez une zone pour sa fourchette de rang','Indice d’écart de présence d’églises'],
 ppc:['Habitants par église à 15 minutes à pied','','Méthode des aires flottantes en deux étapes sur le réseau de chemins d’OpenStreetMap : 1 200 m à pied des logements aux églises de cette carte. Vide quand aucun habitant n’atteint d’église en 15 minutes','Églises et accès'],
 beyond:['Habitants sans église de cette carte à 15 minutes à pied, %','%','1 200 m à pied par les rues et chemins d’OpenStreetMap, depuis les habitants placés sur leurs bâtiments d’habitation, vers les églises de cette carte','Églises et accès'],
 ch:['Églises de cette carte pour 10 000 habitants','','Églises placées dans la zone, derniers chiffres d’habitants. La liste est incomplète : à lire avec les mesures d’accès à pied','Églises et accès'],
 pop:['Habitants (Suisse 2025, France 2022)','','Office fédéral de la statistique STATPOP et OCSTAT Genève (fin 2025) ; INSEE, recensement 2022','Population'],
 u15:['Moins de 15 ans','%','STATPOP / OCSTAT 2025 ; INSEE, recensement 2022','Population'],o65:['65 ans ou plus','%','STATPOP / OCSTAT 2025 ; INSEE, recensement 2022','Population'],
 etr:['Étrangers (côté suisse seulement)','%','STATPOP / OCSTAT 2025. Non affiché pour les communes françaises. Affiché pour aider les églises à accueillir les nouveaux arrivants ; ce n’est une mesure ni de religion ni de besoin','Population'],
 sa:['Taux d’aide sociale (côté suisse)','%','Office fédéral de la statistique, portraits régionaux (taux 2019). La Ville de Genève ne publie pas ce taux par secteur : tous les secteurs portent le chiffre de la ville ; les petites communes sans chiffre portent la moyenne de leur district ou canton (signalé)','Besoin'],
 pov:['Taux de pauvreté (côté français, seuil à 60 % du revenu médian)','%','INSEE Filosofi 2021. Quand l’INSEE ne diffuse pas le chiffre d’une petite commune, la moyenne de son intercommunalité est utilisée et signalée','Besoin'],
 med:['Revenu disponible médian par unité de consommation, par an (côté français)','€','INSEE Filosofi 2021','Besoin'],
 chg:['Habitants, évolution moyenne par an','%','Suisse 2015–2025 (STATPOP, OCSTAT) ; France 2011–2022 (recensements INSEE). Évolution annuelle moyenne','Croissance']};
const PCT=new Set(['beyond','u15','o65','etr','sa','pov','chg']),SURVEY=new Set();const N1=new Intl.NumberFormat(LOC,{minimumFractionDigits:1,maximumFractionDigits:1}),N0=new Intl.NumberFormat(LOC,{maximumFractionDigits:0});
const S={view:'map',tier:'',den:'',bor:'',lang:'',prec:'',q:'',sort:'n',m:'gap',m2:'',cc:false,sch:'cb',unit:'nta',pts:'auto',dot:'auto',force:false,cls:null,sel:null,limit:60};
const fmt=(k,v)=>v==null?(k=='ppc'?'aucune église à 15 minutes à pied':'pas de chiffre'):k=='med'?N0.format(Math.round(v/10)*10)+'\u00a0€':k=='pop'?N0.format(Math.round(v)):k=='ppc'?(v>=50000?'50\u202f000 ou plus':N0.format(Math.round(v))):k=='chg'?(v>0?'+':'')+N1.format(v)+'\u00a0%':PCT.has(k)?N1.format(v)+'\u00a0%':N1.format(v);
const NT=D.nta.features.map(f=>f.properties);const ntaByName=Object.fromEntries(NT.map(n=>[n.n,n]));

D.cong.forEach(c=>{c.L=c.lt||[];c.fm=c.ff;c.dn=c.dnf||c.dn});
$('#ntot').textContent=D.cong.length.toLocaleString(LOC);$('#nd').textContent=D.cong.filter(c=>c.ti=='d').length.toLocaleString(LOC);$('#ns').textContent=D.cong.filter(c=>c.ti=='s').length.toLocaleString(LOC);

/* ---------- planning-area figures (residents-weighted mean of subzone values) */
const BV={};BORO.forEach(b=>{BV[b]={};Object.keys(MEAS).forEach(k=>{if(k=='none')return;let s=0,w=0;NT.forEach(n=>{if(n.b!=b||!n.res)return;const a=n.m[k],p=n.m.pop[0];if(a&&a[0]!=null&&a[2]&&p){if(k=='pop'){s+=a[0];w=1}else{s+=a[0]*p;w+=p}}});BV[b][k]=w?s/w:null})});

/* ---------- map */
const SGB=[[45.97,5.80],[46.50,6.55]];
const map=L.map('map',{zoomControl:false,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[45.70,5.30],[46.80,7.05]],minZoom:9});
L.control.zoom({position:'bottomright'}).addTo(map);map.attributionControl.setPrefix('');
map.attributionControl.addAttribution('Données : Office fédéral de la statistique, OCSTAT Genève, swisstopo, INSEE (recensement 2022, Filosofi 2021, Sirene), IGN, © contributeurs OpenStreetMap (ODbL)');
['psat','pnta','pbor','ppts'].forEach((p,i)=>{map.createPane(p).style.zIndex=300+i*20});map.createPane('plyr').style.zIndex=350;map.getPane('pbor').style.pointerEvents='none';
const sat=L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',{pane:'psat',maxZoom:19,attribution:'Images © Esri, Maxar, Earthstar Geographics'});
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
  return '<svg viewBox="0 0 '+W+' '+H+'" width="100%" role="img" aria-label="Chaque point est une zone : première mesure de gauche à droite, seconde de bas en haut" style="background:#f6f7fa;border:1px solid var(--line);border-radius:4px;margin-top:6px">'+
   '<line x1="'+X(Q2.qa)+'" y1="0" x2="'+X(Q2.qa)+'" y2="'+H+'" stroke="#c3c7d3" stroke-dasharray="3 3"/><line x1="0" y1="'+Y(Q2.qb)+'" x2="'+W+'" y2="'+Y(Q2.qb)+'" stroke="#c3c7d3" stroke-dasharray="3 3"/>'+
   Q2.P.map(x=>'<circle cx="'+X(x[0]).toFixed(1)+'" cy="'+Y(x[1]).toFixed(1)+'" r="2.4" fill="'+(Q2.hi.has(x[2].id)?'#17192a':'#8a8fa3')+'"/>').join('')+'</svg>'}
function ntaStyle(f){const n=f.properties,satOn=$('#xbase').value=='sat';let fill='#f4f2ec',op=satOn?.45:1;
  if(!n.res){fill='#d4d7de';if($('#xnp').checked)op=.35}
  else if(S.m!='none'){const v=valOf(n);if(v==null)fill='#f4f2ec';else{const c=classOf(v);fill=cols()[c];if(S.cls!=null&&S.cls!=c)op=.15}}
  const o=outlined(n);return {pane:'pnta',fillColor:fill,fillOpacity:op,color:o?'#17192a':'#fff',weight:o?2.6:.7,opacity:o?1:.9}}
const ntaLayer=L.geoJSON(D.nta,{style:ntaStyle,onEachFeature:(f,l)=>{l.bindTooltip(()=>{const n=f.properties,v=valOf(n);return '<b>'+esc(n.n)+'</b>'+(S.m!='none'&&n.res?'<br>'+esc(MEAS[S.m][0])+': '+(v==null?'trop incertain pour être affiché':fmt(S.m,v)):'')},{sticky:true,direction:'top',opacity:.95});
  l.on('click',()=>openNta(f.properties,l));l.on('mouseover',()=>l.setStyle({color:'#17192a',weight:2}));l.on('mouseout',()=>{ntaLayer.resetStyle(l);front()});f.properties._l=l}}).addTo(map);
const borLayer=L.geoJSON({type:'FeatureCollection',features:D.boro},{pane:'pbor',style:{fill:false,color:'#17192a',weight:1.6,opacity:.85},interactive:false}).addTo(map);
const labLayer=L.layerGroup();
borLayer.eachLayer(l=>{const n=l.feature.properties.n,c=l.feature.properties.c||l.getBounds().getCenter();
  L.marker(c,{pane:'pbor',interactive:false,icon:L.divIcon({className:'blabel',html:esc(n),iconSize:[0,0]})}).addTo(labLayer)});
function labZ(){if(!$('#xlab').checked)return;const z=map.getZoom()>=12;if(z&&!map.hasLayer(labLayer))labLayer.addTo(map);if(!z&&map.hasLayer(labLayer))map.removeLayer(labLayer)}labZ();
const PLACED={building:'au bâtiment de l’église, tel que cartographié sur OpenStreetMap.',address:'à l’adresse donnée par son annuaire, son registre ou son site, géocodée avec le service d’adresses suisse (swisstopo) ou français (Base Adresse Nationale). Il peut s’agir d’un bureau plutôt que de la salle où l’église se réunit.',area:'au centre de sa commune, faute d’adresse publique de culte ou parce que l’adresse enregistrée est un domicile privé, qui n’est pas affiché.',none:'non placée sur la carte.'};
const PLN={building:'bâtiment de l’église',address:'adresse de l’annuaire ou du registre',area:'centre de la commune (pas d’adresse publique)',none:'non placée'},TITLE='Églises et données du Grand Genève';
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
    .bindTooltip('<b>'+esc(s[2])+'</b><br>'+esc(s[3])+' · nouvelle gare, travaux en cours<br>'+(s[7]?s[7]+' église'+(s[7]>1?'s':'')+' de cette carte à moins de 500 m':'Aucune église de cette carte à moins de 500 m (la liste est incomplète)'),{direction:'top'}).addTo(nhLayer)});nhLayer.addTo(map)}
const DATA_DATE=(document.querySelector('script[type="application/ld+json"]')?.textContent.match(/"dateModified": "([0-9-]+)"/)||[])[1]||'';
function fdesc(){const a=[['#fd','Famille'],['#ft','Source'],['#fb','Commune'],['#fl','Langue'],['#fp','Position']].filter(([i])=>$(i)&&$(i).value).map(([i,l])=>l+': '+$(i).selectedOptions[0].textContent);if(S.q)a.push('Recherche : « '+S.q+' »');return a.length?F.length.toLocaleString(LOC)+' églises affichées · '+a.join(' · '):''}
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
  const any=S.den||S.tier||S.bor||S.lang||S.prec||S.q,cl=S.m=='none'?[]:cols(),ml=S.m=='none'?'':(S.unit=='bor'?'Regroupements : ':'Zones : ')+MEAS[S.m][0];g.font='12px "Public Sans",system-ui,sans-serif';const bw=Math.min(sz.x-24,Math.max(330,g.measureText(ml).width+24)),bh=(S.m=='none'?62:120)+(fdesc()?16:0),x0=12,y0=sz.y-bh-12;g.textAlign='left';
  g.fillStyle='rgba(255,255,255,.95)';g.fillRect(x0,y0,bw,bh);g.strokeStyle='#d9dce6';g.lineWidth=1;g.strokeRect(x0,y0,bw,bh);g.fillStyle='#17192a';g.font='700 14px "Public Sans",system-ui,sans-serif';
  g.fillText(TITLE,x0+10,y0+20);g.font='12px "Public Sans",system-ui,sans-serif';let y=y0+38;if(fdesc()){g.fillText(fdesc(),x0+10,y,bw-20);y+=16}
  if(S.m!='none'){g.fillText(ml,x0+10,y,bw-20);y+=8;const w=(bw-20)/cl.length;cl.forEach((c,i)=>{g.fillStyle=c;g.fillRect(x0+10+i*w,y,w,12)});g.strokeStyle='#d9dce6';g.strokeRect(x0+10,y,bw-20,12);y+=26;g.fillStyle='#5d6278';g.fillText('Plus bas : moins de '+fmt(S.m,breaks[0]??vals[0]),x0+10,y);g.textAlign='right';g.fillText(fmt(S.m,breaks[breaks.length-1]??vals[vals.length-1])+' ou plus',x0+bw-10,y);g.textAlign='left';y+=16;g.fillText('Plus foncé = plus élevé. '+(CHM.has(S.m)?'Les couleurs comptent les '+D.cong.length.toLocaleString(LOC)+' églises, pas seulement celles affichées.':'Les couleurs ne dépendent pas des filtres.'),x0+10,y,bw-20);y+=16}
  g.fillStyle='#5d6278';g.fillText((ptsVisible()?(any?F.length.toLocaleString(LOC)+' sur ':'')+D.cong.length.toLocaleString(LOC)+' églises sourcées · ':'')+'churchmaps.org/geneva/fr · données '+DATA_DATE+' · ODbL · exporté le '+new Date().toISOString().slice(0,10),x0+10,y,bw-20);
  cv.toBlob(b=>{const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='carte_eglises_grand_geneve.png';a.click()},'image/png')}
const SMALL=matchMedia('(max-width:860px)').matches;
function fit(){map.fitBounds(SGB,{paddingTopLeft:[SMALL?8:230,8],paddingBottomRight:[8,SMALL?40:8]})}fit();

/* ---------- filters */
function pass(c){if(S.den&&c.g!=S.den)return false;if(S.tier&&c.ti!=S.tier)return false;if(S.bor&&c.b!=S.bor)return false;if(S.prec&&c.p!=S.prec)return false;if(S.lang&&!c.L.includes(S.lang))return false;
  if(S.q){const q=S.q.toLowerCase();if(!(c.n+' '+(c.nl||'')+' '+c.a+' '+c.nt+' '+c.b+' '+c.z+' '+c.dn+' '+c.fm+' '+c.L.join(' ')).toLowerCase().includes(q))return false}return true}
let F=[];
const anyFilter=()=>!!(S.den||S.tier||S.bor||S.lang||S.prec||S.q);
const CHM=new Set(['ch','chu']);
function scopeNote(){if(S.m=='none'||!anyFilter())return '';return '<div class="scope" role="note">'+(CHM.has(S.m)?'Les couleurs des zones comptent toujours les '+D.cong.length.toLocaleString(LOC)+' églises, pas seulement les '+F.length.toLocaleString(LOC)+' de votre liste.':'Les couleurs des zones viennent de données publiques et ne dépendent pas de vos filtres.')+' Les filtres ne changent que la liste et les points.</div>'}
const MED={};function medOf(k){if(k in MED)return MED[k];const v=NT.map(n=>nv(n,k)).filter(x=>x!=null).sort((a,b)=>a-b);return MED[k]=v.length?(v.length%2?v[(v.length-1)/2]:(v[v.length/2-1]+v[v.length/2])/2):null}
function sorted(){const k=S.sort;return F.slice().sort((a,b)=>(k=='g'?a.fm.localeCompare(b.fm):String(a[k]).localeCompare(String(b[k])))||a.n.localeCompare(b.n))}
function ptsVisible(){return S.pts=='none'?false:S.pts=='all'||S.force||S.m=='none'||map.getZoom()>=12}
function drawPts(){ptLayer.clearLayers();const vis=ptsVisible();const dark=S.dot=='dark'||(S.dot=='auto'&&S.m!='none');const z=map.getZoom();
  if(vis){F.forEach(c=>{if(!c.mk)return;const sel=S.sel==c.id;c.mk.setStyle({radius:sel?8:dark?(z>=13?4.5:3):(z>=13?6:4.5),fillColor:dark?'#17192a':DEN[c.g][1],fillOpacity:1,color:sel?'#17192a':'#fff',weight:sel?3:1});ptLayer.addLayer(c.mk)});if(!map.hasLayer(ptLayer))map.addLayer(ptLayer)}
  else if(map.hasLayer(ptLayer))map.removeLayer(ptLayer);
  $('#zoomhint').hidden=vis||S.pts=='none';$('#bpts').textContent=S.pts=='none'?'Afficher les églises':'Masquer les églises'}
function render(){F=D.cong.filter(pass);const any=S.den||S.tier||S.bor||S.lang||S.prec||S.q;
  $('#count').textContent=(any?F.length.toLocaleString(LOC)+' sur '+D.cong.length.toLocaleString(LOC)+' églises affichées':'Les '+D.cong.length.toLocaleString(LOC)+' églises sont affichées');
  const L2=$('#list');L2.innerHTML='';const rows=sorted();
  rows.slice(0,S.limit).forEach(c=>{const b=document.createElement('button');b.className='rowb'+(S.sel==c.id?' sel':'');b.setAttribute('role','listitem');
    b.innerHTML='<i class="dt" style="background:'+DEN[c.g][1]+'"></i><span><b>'+esc(c.n)+'</b><span>'+esc(c.fm)+' · '+esc(c.nt||'non placée')+(c.b?', '+esc(c.b):'')+'</span></span><span class="r">'+(c.ti=='d'?'Annuaire':'OpenStreetMap')+'</span>';
    b.onclick=()=>openCong(c,true);L2.appendChild(b)});
  if(rows.length>S.limit){const m=document.createElement('button');m.className='xbtn more';m.textContent='Afficher '+Math.min(60,rows.length-S.limit)+' de plus';m.onclick=()=>{S.limit+=60;render()};L2.appendChild(m)}
  if(!rows.length)L2.innerHTML='<p class="pad hint">Aucune église affichée ne correspond. Elle n’a peut-être simplement pas encore été recensée.</p>';
  drawPts();legend();if(S.view=='table')drawTable();hash()}

/* ---------- area colours + legend */
function recolour(){vals=[];if(S.m!='none'){if(S.unit=='bor')vals=BORO.map(b=>BV[b][S.m]).filter(v=>v!=null);else NT.forEach(n=>{if(n.res){const v=valOf(n);if(v!=null)vals.push(v)}});vals.sort((a,b)=>a-b)}
  const k=S.unit=='bor'?Math.min(5,vals.length):8;breaks=[];for(let i=1;i<k;i++)breaks.push(vals[Math.floor(i*vals.length/k)]);
  breaks=breaks.filter((b,i,a)=>a.indexOf(b)==i);
  both();ntaLayer.setStyle(ntaStyle);front();legend();drawPts();
  $('#wmnote').textContent=S.m=='none'?'':MEAS[S.m][2]+(SURVEY.has(S.m)?'. Estimations d’enquête : touchez une zone pour la marge d’erreur.':'')}
function legend(){const el=$('#wlegend');const dark=S.dot=='dark'||(S.dot=='auto'&&S.m!='none');
  const keys='<div class="keys">'+(dark?'<span><i style="background:#17192a"></i>église affichée</span>':Object.keys(DEN).map(k=>'<span><i style="background:'+DEN[k][1]+'"></i>'+DEN[k][0]+'</span>').join(''))+'<span><i class="sq" style="background:#d4d7de"></i>peu ou pas d’habitants</span>'+($('#xst').value!='none'?'<span><i style="background:#fff;border-color:#17192a"></i>gare ou station</span>':'')+($('#xnh').value?'<span><i style="background:#e8890c"></i>nouvelle gare, travaux en cours</span>':'')+($('#xsc').value?SCG.map((n,i)=>LY.sch.some(s=>s[3]==i&&scShown(s))?'<span><i class="sq" style="background:'+SCC[i]+(i==4?';transform:rotate(45deg)':'')+'"></i>'+(i==4?'séminaire ou institut biblique':'école '+n)+'</span>':'').join(''):'')+(S.m!='none'?'<span><i class="sq" style="background:#f4f2ec"></i>trop incertain pour être affiché</span>':'')+'</div>';
  if(S.m=='none'){el.innerHTML='<h3><span>Églises affichées, par famille</span><button data-go="w">Changer</button></h3><div class="sub">Pas de couleur de zone</div>'+keys;return}
  const n=breaks.length+1,cl=cols();
  el.innerHTML='<h3><span>'+esc(MEAS[S.m][0])+'</span><span class="hb"><button data-go="w">Changer</button><button type="button" class="wmoff" id="wmoff" title="Retirer les couleurs des zones" aria-label="Retirer les couleurs des zones">×</button></span></h3><div class="sub">Couleurs des zones</div>'+
   (S.m2&&S.m2!=S.m?'<div class="m2row"><span>Comparé avec <b>'+esc(MEAS[S.m2][0])+'</b>'+(S.unit!='nta'?' (zones seulement)':'')+'</span><button type="button" id="wm2off" title="Retirer la seconde mesure" aria-label="Retirer la seconde mesure">×</button></div>':'')+
   '<div class="seg2"><button data-u="nta" aria-pressed="'+(S.unit=='nta')+'">'+NT.filter(n=>n.res).length.toLocaleString(LOC)+' zones</button><button data-u="bor" aria-pressed="'+(S.unit=='bor')+'">'+BORO.length+' regroupements</button></div>'+
   '<div style="margin-top:8px">Les zones plus foncées ont un chiffre <b>plus élevé</b>.</div><div class="ramp">'+cl.map((c,i)=>'<button style="background:'+c+'" class="'+(S.cls!=null&&S.cls!=i?'off':'')+'" data-c="'+i+'" aria-pressed="'+(S.cls===i)+'" aria-label="Mettre en évidence le groupe '+(i+1)+' sur '+n+'"></button>').join('')+'</div>'+
   '<div class="ends"><span><b>Plus bas</b> · moins de '+fmt(S.m,breaks[0]??vals[0])+'</span><span>'+fmt(S.m,breaks[breaks.length-1]??vals[vals.length-1])+' ou plus · <b>Plus haut</b></span></div>'+
   (S.cls!=null?'<button type="button" class="xbtn" id="clsclr" style="margin-top:4px">✕ Afficher toutes les zones</button>':'')+'<div class="hint">Cliquez sur une couleur pour mettre des zones en évidence ; cliquez à nouveau pour annuler. '+(S.unit=='nta'?'Huit groupes égaux de zones.':'Les chiffres des regroupements sont des moyennes de leurs zones pondérées par les habitants.')+'</div>'+
   (Q2?'<div class="hint" style="color:var(--ink)"><b>Comparé avec :</b> '+esc(MEAS[S.m2][0])+'. Contour foncé : les '+Q2.hi.size+' zones dans le quart le plus élevé pour les deux. Sur '+Q2.P.length.toLocaleString(LOC)+' zones, les deux '+(Math.abs(Q2.rs)<.2?'sont peu liées':Q2.rs>0?'augmentent ensemble':'vont en sens contraire')+' (corrélation de rang '+(Q2.rs>0?'+':'−')+N2.format(Math.abs(Q2.rs))+').</div>'+scatter()+'<div class="hint">De gauche à droite : la première mesure. De bas en haut : la seconde. On compare des zones, pas des personnes.</div>':'')+
   scopeNote()+(S.cc&&S.unit=='nta'?'<div class="hint" style="color:var(--ink)"><b>Contour foncé :</b> zones dans le premier cinquième de l’indice d’écart sous au moins 95 % de 1 000 pondérations aléatoires de ses trois composantes. Un endroit où regarder, pas la preuve d’un écart.</div>':'')+keys}

/* ---------- cards */
function near(c){if(c.la==null)return[];return D.cong.filter(o=>o!==c&&o.la!=null).map(o=>[Math.hypot((o.la-c.la)*110574,(o.lo-c.lo)*111300),o]).sort((a,b)=>a[0]-b[0]).slice(0,5)}
function ntaRows(n,ks){return (ks||['sa','pov','beyond','ppc']).map(k=>{const a=n.m[k];if(!a||a[0]==null)return'';return '<dt>'+esc(MEAS[k][0])+'</dt><dd>'+fmt(k,a[0])+(a[3]=='c'?' (moyenne du regroupement : non diffusé pour cette commune)':a[3]=='v'?' (chiffre de la Ville de Genève : non publié par secteur)':'')+'</dd>'}).join('')}
function openCong(c,fly){S.sel=c.id;const n=NT.find(x=>x.id==c.ni);const nr=near(c);
  $('#card').innerHTML='<button class="x" aria-label="Close">×</button><div class="tag"><i style="background:'+DEN[c.g][1]+'"></i>'+esc(c.fm)+'</div><h2>'+esc(c.n)+(c.nl?'<br><span lang="zh-Hant" style="font-weight:600">'+esc(c.nl)+'</span>':'')+'</h2>'+
  '<div class="acts" data-track-links>'+(c.w?'<a class="p" href="'+esc(c.w)+'" target="_blank" rel="noopener">Site web</a>':'')+(c.u?'<a href="'+esc(c.u)+'" target="_blank" rel="noopener">Page de l’annuaire</a>':'')+(c.la!=null?'<a href="https://www.google.com/maps/dir/?api=1&destination='+c.la+','+c.lo+'" target="_blank" rel="noopener">Itinéraire</a>':'')+'</div>'+
  '<dl><dt>Annuaire ou registre</dt><dd>'+esc(c.dn||'introuvable sous ce nom dans les annuaires et registres d’églises lus pour cette carte')+'</dd><dt>Tradition</dt><dd>'+esc(c.t)+(c.tb=='directory'?'':' (d’après le '+(c.tb=='name'?'nom seulement':esc(c.tb))+')')+'</dd><dt>Adresse</dt><dd>'+esc(c.a||(c.p=='area'?'non affichée : pas d’adresse publique de culte, ou l’adresse enregistrée est un domicile':'non indiquée dans les sources'))+'</dd><dt>Zone</dt><dd>'+(c.nt?esc(c.nt)+(c.nt!=c.cm?', '+esc(c.cm):'')+' ('+esc(c.b)+')':'non placée')+'</dd>'+(c.L.length?'<dt>Langue ou communauté</dt><dd>'+esc(c.L.join(', '))+'<br><small>D’après l’église, son annuaire ou son site. Un nom indique la communauté à laquelle l’église se rattache, pas la langue de chaque culte.</small></dd>':'')+
  '<dt>Position</dt><dd>'+(PLACED[c.p]||'')+(c.p=='none'&&c.off?' L’adresse enregistrée est un bureau d’union d’églises, pas un lieu de culte.':'')+'</dd><dt>Source</dt><dd>'+(c.ti=='d'?'listée par : '+esc(c.dn.split(' · ')[0])+', lu en décembre 2026'+(c.p=='building'?', rapprochée du bâtiment de l’église sur OpenStreetMap':'')+' ; non vérifiée sur place':'introuvable sous ce nom dans les annuaires et registres lus pour cette carte. Affichée parce qu’OpenStreetMap la cartographie comme lieu de culte chrétien.'+(c.g=='C'?' Les paroisses catholiques de Vaud et de France ne publient pas de liste ouverte qui puisse être rapprochée : la plupart de leurs églises sont donc « OpenStreetMap seulement ».':' Elle peut relever d’une église listée sous un autre nom, ou avoir déménagé ou fermé.'))+'</dd></dl>'+
  '<div class="acts"><a href="https://docs.google.com/forms/d/e/1FAIpQLSdaLDKCJtkuvz92Xxd69RItHqAGXkJtExk556lm7zQhsX7q_A/viewform?usp=pp_url&entry.548406283='+encodeURIComponent('Grand Genève')+'&entry.1441570265='+encodeURIComponent(c.id)+'&entry.1167848096='+encodeURIComponent(c.n)+'" target="_blank" rel="noopener">Signaler une correction</a></div>'+
  (n&&n.res?'<h3>Sa zone : '+esc(n.n)+'</h3><dl>'+ntaRows(n)+'</dl>':'')+
  (nr.length?'<h3>Églises affichées les plus proches</h3><ul>'+nr.map(([d,o])=>'<li><button data-c="'+o.id+'">'+esc(o.n)+' <small>'+esc(o.fm)+' · '+(d<1000?Math.round(d/10)*10+'\u00a0m':N1.format(d/1000)+'\u00a0km')+'</small></button></li>').join('')+'</ul>':'')+
  '<div class="ednote">La fréquentation et les finances ne sont pas affichées. Les associations cultuelles françaises ne les publient pas dans un registre ouvert, et cette carte ne les estime pas.</div>';
  $('#card').hidden=false;document.dispatchEvent(new CustomEvent('cm:church',{detail:{name:c.n}}));if(S.view!='map')setView('map');if(fly&&c.la!=null)map.flyTo([c.la,c.lo],Math.max(map.getZoom(),15),{duration:.6});if(c.la!=null)S.force=true;render();$('#card').focus({preventScroll:true})}
function refLine(n){if(S.m=='none'||!n.res)return '';const v=nv(n,S.m),md=medOf(S.m);return '<div class="refline"><b>'+esc(MEAS[S.m][0])+'</b> : '+(v==null?'trop incertain pour être affiché':fmt(S.m,v))+' ici · '+(md==null?'':fmt(S.m,md)+' dans la zone médiane')+'<small>Source : '+esc(MEAS[S.m][2])+'</small></div>'}
function openNta(n,l){S.sel=null;const here=D.cong.filter(c=>c.ni==n.id);
  const gr=n.gr,NG=D.gap.n;
  $('#card').innerHTML='<button class="x" aria-label="Close">×</button><div class="tag">'+(n.id.startsWith('GVA')?'Secteur de la Ville de Genève':'Commune')+' · '+esc(n.b)+' · '+esc(n.r)+'</div><h2>'+esc(n.n)+'</h2>'+refLine(n)+
  (n.res?'<dl><dt>Habitants, '+(n.cy=='CH'?'fin 2025':'recensement 2022')+'</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['chg','u15','o65','etr','sa','pov','med'])+'</dl>'+
   '<h3>Églises et accès</h3><dl><dt>Églises de cette carte</dt><dd>'+here.length+' ('+fmt('ch',n.m.ch[0])+' pour 10 000 habitants)</dd><dt>Habitants par église à 15 minutes à pied</dt><dd>'+fmt('ppc',n.m.ppc[0])+'</dd><dt>Sans église de cette carte à 15 minutes à pied</dt><dd>'+fmt('beyond',n.m.beyond[0])+' des habitants</dd></dl>'+
   (gr?'<h3>Indice d’écart de présence d’églises</h3><dl><dt>Score</dt><dd>'+N1.format(n.m.gap[0])+' sur 100</dd><dt>Rang</dt><dd>'+gr[0].toLocaleString(LOC)+' sur '+NG.toLocaleString(LOC)+' (1 = écart le plus grand)</dd><dt>Fourchette de rang</dt><dd>'+gr[1].toLocaleString(LOC)+'–'+gr[2].toLocaleString(LOC)+' pour 90 % de 1 000 pondérations aléatoires</dd><dt>Composantes (0–100)</dt><dd>besoin '+gr[3][0]+' · habitants par église '+gr[3][1]+' · croissance '+gr[3][2]+'</dd>'+(n.cc=='l'?'<dt>Lecture</dt><dd>Dans le premier cinquième pour au moins 95 % des pondérations</dd>':'')+'</dl>':'<p class="hint">Non classé : moins de 1 000 habitants.</p>')+
   '<div class="acts"><button id="zoomnta">Zoomer sur cette zone</button></div>'+
   '<h3>Sur cette carte ici : '+here.length+' ('+here.filter(o=>o.ti=='d').length+' dans un annuaire ou registre, '+here.filter(o=>o.ti=='s').length+' OpenStreetMap seulement)</h3>'+(here.length?'<ul>'+here.map(o=>'<li><button data-c="'+o.id+'">'+esc(o.n)+' <small>'+esc(o.fm)+'</small></button></li>').join('')+'</ul>':'<p class="hint">Rien n’est encore recensé ici. Cela ne veut pas dire qu’il n’y a pas d’église : beaucoup se réunissent dans des salles louées, des boutiques ou des bureaux.</p>')+
   '<div class="ednote">Aucune statistique officielle ne donne la religion par commune, d’un côté comme de l’autre de la frontière : cette carte n’affiche donc aucune part de chrétiens.</div>':'<p>Peu ou pas d’habitants (moins de 100).</p>');
  $('#card').hidden=false;const z=$('#zoomnta');if(z)z.onclick=()=>map.fitBounds(l.getBounds(),{padding:[30,30]});render();$('#card').focus({preventScroll:true})}
$('#card').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.classList.contains('x')){$('#card').hidden=true;S.sel=null;render();const q=$('#q');if(q)q.focus({preventScroll:true});return}
  if(b.dataset.c){const c=D.cong.find(o=>o.id==b.dataset.c);if(c)openCong(c,true)}});

/* ---------- table */
let tsort=['n',1];
function drawTable(){const cols=[['n','Église'],['g','Famille'],['t','Tradition'],['b','Regroupement'],['nt','Commune ou secteur'],['a','Adresse'],['ti','Source'],['p','Position']];
  const v=(c,k)=>k=='g'?c.fm:k=='ti'?(c.ti=='d'?'Annuaire ou registre':'OpenStreetMap seulement'):k=='p'?PLN[c.p]:c[k]||'';
  const rows=F.slice().sort((a,b)=>tsort[1]*String(v(a,tsort[0])).localeCompare(String(v(b,tsort[0]))));
  $('#tcount').textContent=rows.length.toLocaleString(LOC)+' églises';
  $('#tbl').innerHTML='<thead><tr>'+cols.map(c=>'<th data-k="'+c[0]+'">'+c[1]+(tsort[0]==c[0]?(tsort[1]>0?' ▲':' ▼'):'')+'</th>').join('')+'</tr></thead><tbody>'+rows.map(c=>'<tr data-c="'+c.id+'">'+cols.map(k=>'<td>'+esc(v(c,k[0]))+'</td>').join('')+'</tr>').join('')+'</tbody>'}
$('#tbl').addEventListener('click',e=>{const th=e.target.closest('th');if(th){tsort=[th.dataset.k,tsort[0]==th.dataset.k?-tsort[1]:1];drawTable();return}const tr=e.target.closest('tr[data-c]');if(tr)openCong(D.cong.find(o=>o.id==tr.dataset.c),true)});
function csv(){const h=['nom','famille','annuaire','tradition','adresse','code_postal','regroupement','commune_ou_secteur','id_zone','langues','position','source','site_web','latitude','longitude'];const q=s=>'"'+String(s??'').replace(/"/g,'""')+'"';
  return [h.join(',')].concat(sorted().map(c=>[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.ni,c.L.join('; '),PLN[c.p],c.ti=='d'?'Annuaire ou registre':'OpenStreetMap seulement',c.w,c.la,c.lo].map(q).join(','))).join('\n')}
function dl(){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv()],{type:'text/csv'}));a.download='eglises_grand_geneve.csv';a.click()}
$('#xcsv').onclick=dl;$('#tcsv').onclick=dl;
$('#xcopy').onclick=async()=>{const t=csv().split('\n').map(r=>r.replace(/","/g,'\t').replace(/^"|"$/g,'')).join('\n');try{await navigator.clipboard.writeText(t);$('#xcopy').textContent='Copié'}catch(e){$('#xcopy').textContent='Échec de la copie'}setTimeout(()=>$('#xcopy').textContent='Copier la liste',1500)};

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
function dseg(){$('#fd').innerHTML='<option value="">Toutes les familles</option>'+Object.keys(DEN).map(k=>'<option value="'+k+'">'+esc(DEN[k][0])+' ('+D.cong.filter(c=>c.g==k).length+')</option>').join('');$('#fd').value=S.den;$('#ft').value=S.tier}
$('#fb').innerHTML='<option value="">Toutes</option>'+BORO.map(b=>'<option>'+b+'</option>').join('');
const allL={};D.cong.forEach(c=>c.L.forEach(l=>allL[l]=(allL[l]||0)+1));$('#fl').innerHTML='<option value="">Toutes</option>'+Object.entries(allL).sort((a,b)=>b[1]-a[1]).map(([l,n])=>'<option value="'+esc(l)+'">'+esc(l)+' ('+n+')</option>').join('');
const GRP=[...new Set(Object.values(MEAS).map(m=>m[3]).filter(Boolean))],opts=GRP.map(g=>'<optgroup label="'+esc(g)+'">'+Object.keys(MEAS).filter(k=>MEAS[k][3]==g).map(k=>'<option value="'+k+'">'+esc(MEAS[k][0])+'</option>').join('')+'</optgroup>').join('');
$('#wm').innerHTML='<option value="none">'+esc(MEAS.none[0])+'</option>'+opts;$('#wm2').innerHTML='<option value="">Aucune</option>'+opts;
const bind=(id,key,fn)=>$(id).addEventListener(id=='#q'?'input':'change',e=>{S[key]=e.target.value;S.limit=60;fn()});
bind('#fd','den',render);bind('#ft','tier',render);bind('#fb','bor',render);bind('#fl','lang',render);bind('#fp','prec',render);bind('#q','q',render);bind('#sort','sort',render);
bind('#wm','m',()=>{S.cls=null;if(S.m=='none'){S.m2='';$('#wm2').value=''}recolour();hash()});bind('#wm2','m2',()=>{recolour();hash()});bind('#wsch','sch',recolour);bind('#wunit','unit',()=>{S.cls=null;recolour()});bind('#wpts','pts',drawPts);bind('#wdot','dot',()=>{drawPts();legend()});
$('#xbase').onchange=()=>{if($('#xbase').value=='sat')sat.addTo(map);else map.removeLayer(sat);ntaLayer.setStyle(ntaStyle)};
$('#xbor').onchange=e=>e.target.checked?borLayer.addTo(map):map.removeLayer(borLayer);$('#xlab').onchange=e=>{if(e.target.checked)labZ();else map.removeLayer(labLayer)};$('#xnp').onchange=()=>ntaLayer.setStyle(ntaStyle);
$('#xsub').onchange=e=>{e.target.checked?subLayer.addTo(map):map.removeLayer(subLayer);hash()};$('#xst').onchange=()=>{drawSt();legend();hash()};
$('#xst').options[1].textContent='Les '+LY.st.length+' gares et arrêts de tram';$('#xst').options[2].textContent='Gares de train seulement ('+LY.st.filter(s=>s[4]).length+')';
$('#bexp').onclick=exportPng;$('#xnh').onchange=()=>{drawNh();legend();hash()};
$('#xnh').options[1].textContent='Nouvelles gares, travaux en cours ('+LY.hs.length+')';$('#xsc').onchange=()=>{drawSc();legend();hash()};
{const o=$('#xsc').options,c=i=>LY.sch.filter(s=>s[3]==i).length;o[1].textContent='All '+LY.sch.length+' schools and colleges';o[2].textContent='Catholic schools ('+c(0)+')';o[3].textContent='Methodist schools ('+c(1)+')';o[4].textContent='Anglican schools ('+c(2)+')';o[5].textContent='Presbyterian schools ('+c(3)+')';o[6].textContent='Seminaries and Bible colleges ('+c(4)+')'}$('#ncc').textContent=NT.filter(n=>n.cc=='l').length;
$('#wcc').onchange=e=>{S.cc=e.target.checked;ntaLayer.setStyle(ntaStyle);front();legend();hash()};
$('#shownow').onclick=()=>{S.force=true;drawPts()};
$('#bpts').onclick=()=>{S.pts=S.pts=='none'?'all':'none';$('#wpts').value=S.pts;drawPts()};
$('#blegend').onclick=()=>{const h=!$('#wlegend').hidden;$('#wlegend').hidden=h;$('#blegend').textContent=h?'Afficher la légende ▴':'Masquer la légende ▾'};
$('#sidetog').onclick=()=>{const h=$('#app').classList.toggle('noside');$('#sidetog').textContent=h?'▶ Afficher le panneau':'◀ Masquer le panneau';$('#sidetog').setAttribute('aria-expanded',!h);map.invalidateSize()};
map.on('zoomend',()=>{drawPts();labZ();if($('#xst').value!='none')drawSt();if($('#xnh').value)drawNh()});
$('#uxcopy').onclick=async()=>{try{await navigator.clipboard.writeText(location.href);$('#uxcopy').textContent='Lien copié'}catch(e){$('#uxcopy').textContent='Échec de la copie'}setTimeout(()=>$('#uxcopy').textContent='Copier le lien',1500)};
function hash(){const p=new URLSearchParams();if(S.view!='map')p.set('v',S.view);if(S.m!='gap')p.set('m',S.m);if(S.unit!='nta')p.set('u',S.unit);if(S.m2)p.set('m2',S.m2);if(S.cc)p.set('cc','1');{const ly=($('#xsub').checked?'s':'')+({all:'t',ada:'a'}[$('#xst').value]||'')+$('#xsc').value+$('#xnh').value;if(ly)p.set('ly',ly)}if(S.den)p.set('d',S.den);if(S.tier)p.set('t',S.tier);if(S.bor)p.set('b',S.bor);if(S.lang)p.set('l',S.lang);if(S.q)p.set('q',S.q);if(S.sel)p.set('c',S.sel);
  const h=p.toString();history.replaceState(null,'',h?'#'+h:location.pathname+location.search)}
(function init(){if(SMALL){$('#wlegend').hidden=true;$('#blegend').textContent='Afficher la légende ▴'}const p=new URLSearchParams(location.hash.slice(1));if(MEAS[p.get('m')])S.m=p.get('m');if(p.get('u')=='bor')S.unit='bor';if(MEAS[p.get('m2')]&&p.get('m2')!='none')S.m2=p.get('m2');S.cc=p.get('cc')=='1';$('#wm2').value=S.m2;$('#wcc').checked=S.cc;
  {const ly=p.get('ly')||'';if(ly.includes('s')){$('#xsub').checked=true;subLayer.addTo(map)}if(ly.includes('b')){$('#xnh').value='b';drawNh()}{const k=['c','k','m','e','p','y'].find(x=>ly.includes(x));if(k){$('#xsc').value=k;drawSc()}}if(ly.includes('t')||ly.includes('a')){$('#xst').value=ly.includes('a')?'ada':'all';drawSt()}}if(DEN[p.get('d')])S.den=p.get('d');if(['d','s'].includes(p.get('t')))S.tier=p.get('t');if(BORO.includes(p.get('b')))S.bor=p.get('b');S.lang=p.get('l')||'';S.q=p.get('q')||'';
  $('#wm').value=S.m;$('#wunit').value=S.unit;$('#fb').value=S.bor;$('#fl').value=S.lang;$('#q').value=S.q;
  $('#abouthead').textContent='À propos de cette liste : '+D.cong.length.toLocaleString(LOC)+' églises sourcées';dseg();findings();about();recolour();render();
  const c=p.get('c')&&D.cong.find(o=>o.id==p.get('c'));if(c)openCong(c,true);if(['find','table','about'].includes(p.get('v')))setView(p.get('v'))})();

