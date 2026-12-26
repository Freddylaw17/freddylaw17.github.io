/* sg9: type-ahead suggestions for map search boxes (churches + places), shared by the London Data and Hong Kong maps. 5 Dec 2026. */
(function(){
if(window.SG9)return;
const S2T="并並亚亞布佈占佔来來仓倉个個们們伦倫伟偉侧側杰傑备備传傳侨僑仆僕仪儀偿償优優储儲俪儷儿兒内內两兩册冊凯凱别別则則创創划劃刘劉剑劍动動务務胜勝劳勞励勵汇匯区區协協却卻参參吴吳吕呂员員问問启啓哑啞单單啬嗇喷噴严嚴国國围圍园園圆圓图圖团團执執坚堅尧堯报報场場垦墾坛壇垒壘垄壟坝壩寿壽梦夢伙夥夹夾奥奧娱娛妇婦妈媽娴嫻婴嬰学學宫宮实實宁寧写寫宝寶将將专專寻尋对對导導届屆层層属屬冈岡岛島峡峽昆崑岗崗仑崙岚嵐岭嶺屿嶼岩巖师師带帶帮幫干幹几幾库庫厕廁厦廈庙廟厂廠广廣庐廬厅廳张張强強弥彌彦彥后後径徑从從复復征徵恒恆悦悅恶惡爱愛悫愨态態庆慶宪憲忆憶应應懔懍怀懷战戰戏戲户戶舍捨扫掃采採扬揚拨撥击擊担擔据據扩擴摄攝数數断斷于於升昇时時晋晉昼晝晖暉历曆晓曉书書会會东東条條栋棟桠椏杨楊枫楓业業极極荣榮构構乐樂梁樑楼樓标標朴樸树樹桦樺桥橋机機横橫柜櫃榉櫸樱櫻榄欖钦欽欧歐欢歡归歸残殘壳殼气氣决決况況凉涼净淨渊淵浅淺准準温溫涤滌满滿渔漁汉漢渐漸洁潔润潤泽澤湿濕济濟涛濤滨濱浏瀏沥瀝滩灘灏灝湾灣灾災为為乌烏无無烟煙焕煥热熱营營爷爺尔爾牵牽犹猶狮獅独獨获獲献獻现現瑶瑤玛瑪环環琼瓊苏甦毕畢画畫异異当當疯瘋疗療发發盗盜尽盡监監盘盤卢盧众眾硖硤硕碩码碼砖磚础礎禄祿祸禍禅禪礼禮祷禱种種称稱稣穌积積颖穎稳穩窝窩穷窮窦竇节節范範筑築笃篤简簡筹籌篱籬粤粵粮糧纠糾纪紀约約红紅纳納纽紐纯純级級纷紛纺紡细細绍紹终終组組结結络絡给給统統绣綉经經综綜绿綠线綫维維纲綱网網紧緊绪緒缘緣练練致緻总總织織系繫继繼续續累纍罢罷罗羅群羣义義习習圣聖联聯声聲职職听聽聋聾肾腎脑腦腊臘胪臚临臨台臺与與兴興举舉旧舊艰艱荆荊庄莊华華莱萊万萬叶葉盖蓋莲蓮荫蔭芜蕪萧蕭荟薈蓝藍艺藝蕴蘊兰蘭萝蘿处處号號蚬蜆萤螢蚝蠔术術卫衛里裏补補装裝见見规規觅覓亲親觉覺览覽观觀计計讯訊训訓托託记記访訪设設许許注註证証评評咏詠诗詩话話详詳志誌认認诞誕语語诚誠诫誡说說课課谊誼调調谈談诿諉请請论論诸諸诺諾谋謀谓謂谦謙讲講谢謝谟謨识識谭譚谱譜译譯议議护護誉譽读讀变變让讓赞讚丰豐贝貝贞貞负負财財贡貢贫貧货貨责責贵貴买買费費贴貼贸貿贺賀赁賃资資贾賈宾賓赐賜赏賞贤賢质質赖賴购購赛賽赠贈赎贖赵趙迹跡践踐跃躍车車轨軌军軍轩軒载載辅輔轻輕辉輝辈輩轮輪辑輯输輸辖轄转轉办辦农農这這连連周週进進游遊运運过過达達逊遜递遞远遠适適迁遷选選迈邁边邊邮郵乡鄉邓鄧郑鄭邻鄰医醫巨鉅银銀铜銅铭銘衔銜锐銳销銷铺鋪钢鋼录錄钱錢锦錦锡錫钖鍚键鍵钟鍾镇鎮镒鎰镠鏐镜鏡铁鐵铎鐸锣鑼钻鑽銮鑾长長门門闭閉开開闲閒间間阁閣闽閩阆閬阅閱阙闕关關辟闢阵陣陈陳陆陸阳陽队隊阶階际際随隨险險隐隱陇隴隶隸隽雋虽雖双雙离離难難云雲电電霭靄灵靈靓靚静靜韦韋韩韓韵韻页頁顶頂项項顺順须須颂頌预預顿頓领領颐頤头頭颈頸频頻题題愿願类類顾顧显顯风風飞飛饭飯养養余餘馆館马馬冯馮驰馳驻駐骆駱骏駿腾騰体體松鬆闹鬧鱼魚鲍鮑鲜鮮鲤鯉鲗鰂凤鳳鸣鳴鸭鴨鸿鴻鹅鵝鹏鵬莺鶯鹤鶴鸥鷗鹰鷹鹭鷺咸鹹盐鹽丽麗麦麥么麼黄黃点點斋齋龄齡龙龍庞龐";const s2t={};for(let i=0;i<S2T.length;i+=2)s2t[S2T[i]]=S2T[i+1];
const CJK=/[㐀-鿿豈-﫿]/;
function norm(s){s=String(s==null?'':s);let o='';for(const ch of s)o+=s2t[ch]||ch;
  return o.normalize('NFKD').replace(/[̀-ͯ]/g,'').toLowerCase().replace(/[’'`´]/g,'').replace(/&/g,' and ').replace(/\bsaint\b/g,'st').replace(/\bsts\b/g,'st').replace(/[^a-z0-9㐀-鿿豈-﫿]+/g,' ').replace(/([㐀-鿿])\s+(?=[㐀-鿿])/g,'$1').trim()}
function toks(s){return norm(s).split(' ').filter(Boolean)}
function dl(a,b){const m=a.length,n=b.length;if(Math.abs(m-n)>2)return 9;let p2=null,p=Array.from({length:n+1},(_,j)=>j);
  for(let i=1;i<=m;i++){const c=[i];let best=i;for(let j=1;j<=n;j++){let v=Math.min(p[j]+1,c[j-1]+1,p[j-1]+(a[i-1]===b[j-1]?0:1));if(p2&&i>1&&j>1&&a[i-1]===b[j-2]&&a[i-2]===b[j-1])v=Math.min(v,p2[j-2]+1);c[j]=v;if(v<best)best=v}if(best>2)return 9;p2=p;p=c}return p[n]}
function tokScore(tk,it){
  if(CJK.test(tk)){const i=it._c.indexOf(tk);if(i<0)return 0;return i===0?4:3}
  let best=0;
  for(const w of it._w){
    if(w===tk)return 4;
    if(w.startsWith(tk)){best=Math.max(best,tk.length>=2?3.5:2.5);continue}
    if(tk.length>=3&&w.includes(tk)){best=Math.max(best,2);continue}
    if(tk.length>=4&&best<1.6){const lim=tk.length>=8?2:1;
      const d1=dl(tk,w),d2=w.length>tk.length+1?dl(tk,w.slice(0,tk.length)):9;
      if(d1<=lim)best=Math.max(best,1.6-0.3*d1);else if(d2<=lim)best=Math.max(best,1.1-0.3*d2)}
  }
  if(!best&&tk.length>=4&&it._c.replace(/ /g,'').includes(tk))best=2;
  return best}
function score(q,qt,qc,it){
  if(!it._w){let t=(it.t||[it.l]).filter(Boolean).map(norm);if(it.p)t=t.concat(t.filter(x=>/^[a-z ]+$/.test(x)&&x.includes(' ')).map(x=>x.replace(/ /g,'')));it._w=[...new Set(t.join(' ').split(' ').filter(Boolean))];it._c=t.join(' | ');it._cs=t.map(x=>x.replace(/ /g,''));it._l=norm(it.l)}
  let sum=0,miss=0;
  for(const tk of qt){const s=tokScore(tk,it);if(!s){miss++;if(miss>0)break}sum+=s}
  let sc=0;
  if(!miss)sc=sum/qt.length;
  else if(qc.length>=4&&it._cs.some(x=>x.includes(qc)))sc=2.6;
  if(!sc)return 0;
  const lc=it._l.replace(/ /g,'');
  const lw=it._l.split(' ');if(!miss&&qt.every(tk=>CJK.test(tk)?it._l.includes(tk):lw.some(w=>w.startsWith(tk))))sc+=0.8;
  if(lc===qc)sc+=3;else if(lc.startsWith(qc))sc+=1.2;else if(it.p&&it._cs.some(x=>x===qc))sc+=2;
  return sc+(it.w||0)}
const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function hl(label,qt){let h=esc(label);const ws=qt.filter(t=>t.length>1||CJK.test(t)).map(t=>t.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'));if(!ws.length)return h;
  try{return h.replace(new RegExp('('+ws.join('|')+')','ig'),'<mark>$1</mark>')}catch(e){return h}}
const css=`#sg9{position:fixed;z-index:4000;background:var(--panel,#fff);color:var(--ink,#111);border:1px solid var(--line,#c9c4e0);border-radius:12px;box-shadow:0 10px 30px rgba(20,20,50,.22);overflow:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch;font-size:15px;line-height:1.3;padding:4px 0}
#sg9[hidden]{display:none}
#sg9 .sg9o{display:flex;gap:10px;align-items:center;width:100%;text-align:left;border:0;background:none;color:inherit;font:inherit;padding:9px 12px;min-height:46px;cursor:pointer}
#sg9 .sg9o[aria-selected=true],#sg9 .sg9o:hover{background:#efedf9}
#sg9 .sg9k{flex:none;font-size:11px;font-weight:700;letter-spacing:.02em;text-transform:uppercase;border-radius:6px;padding:3px 6px;min-width:58px;text-align:center;background:#ecebf3;color:#3b3570}
#sg9 .sg9k.pl{background:#e3f0ea;color:#1f5b3f}
#sg9 .sg9t{min-width:0;flex:1}#sg9 .sg9l{font-weight:600;overflow:hidden;text-overflow:ellipsis}#sg9 .sg9s{font-size:13px;color:#5b5f6b;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#sg9 mark{background:#ffe9a8;color:inherit;padding:0}
#sg9 .sg9h{font-size:12px;color:#5b5f6b;padding:6px 12px 2px;font-weight:600}
#sg9 .sg9all{color:#2d2777;font-weight:600;border-top:1px solid #eee}
#sg9 .sg9none{padding:10px 12px;color:#444;font-size:14px}
.sg9pill{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:6px 0 0;font-size:13px}
.sg9pill button{border:1px solid #c9c4e0;background:#f4f2fb;color:#2d2777;border-radius:999px;padding:5px 10px;font:inherit;font-weight:600;cursor:pointer;min-height:32px}
.sg9toast{position:fixed;left:50%;transform:translateX(-50%);bottom:max(18px,12vh);z-index:4001;background:#222;color:#fff;border-radius:10px;padding:10px 14px;font-size:14px;max-width:92vw;box-shadow:0 6px 20px rgba(0,0,0,.3)}
.sg9toast button{margin-left:10px;background:#fff;color:#222;border:0;border-radius:8px;padding:6px 10px;font-weight:700;font:inherit;cursor:pointer}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) #sg9 .sg9o[aria-selected=true],:root:not([data-theme="light"]) #sg9 .sg9o:hover{background:#2c2f45}:root:not([data-theme="light"]) #sg9 .sg9k{background:#34365a;color:#dcd8ff}:root:not([data-theme="light"]) #sg9 .sg9k.pl{background:#1f3d30;color:#bfe8d2}:root:not([data-theme="light"]) #sg9 .sg9s,:root:not([data-theme="light"]) #sg9 .sg9h{color:#b3b8cc}:root:not([data-theme="light"]) #sg9 mark{background:#6b5200;color:#fff}:root:not([data-theme="light"]) #sg9 .sg9all{color:#cfc6ff;border-top-color:#3a3d52}:root:not([data-theme="light"]) #sg9 .sg9none{color:#d5d8e6}:root:not([data-theme="light"]) .sg9pill button{background:#2c2650;color:#e2dcff;border-color:#4a4580}}
[data-theme="dark"] #sg9 .sg9o[aria-selected=true],[data-theme="dark"] #sg9 .sg9o:hover{background:#2c2f45}[data-theme="dark"] #sg9 .sg9k{background:#34365a;color:#dcd8ff}[data-theme="dark"] #sg9 .sg9k.pl{background:#1f3d30;color:#bfe8d2}[data-theme="dark"] #sg9 .sg9s,[data-theme="dark"] #sg9 .sg9h{color:#b3b8cc}[data-theme="dark"] #sg9 mark{background:#6b5200;color:#fff}[data-theme="dark"] #sg9 .sg9all{color:#cfc6ff;border-top-color:#3a3d52}[data-theme="dark"] #sg9 .sg9none{color:#d5d8e6}[data-theme="dark"] .sg9pill button{background:#2c2650;color:#e2dcff;border-color:#4a4580}`;
function toast(html,ms){document.querySelectorAll('.sg9toast').forEach(e=>e.remove());const t=document.createElement('div');t.className='sg9toast';t.setAttribute('role','status');t.innerHTML=html;document.body.appendChild(t);setTimeout(()=>t.remove(),ms||6000);return t}
function attach(o){
  const inp=o.input;if(!inp||inp._sg9)return;inp._sg9=1;
  if(!document.getElementById('sg9css')){const st=document.createElement('style');st.id='sg9css';st.textContent=css;document.head.appendChild(st)}
  const box=document.createElement('div');box.id='sg9';box.setAttribute('role','listbox');box.hidden=true;box.setAttribute('aria-label',o.label||'Suggestions');document.body.appendChild(box);
  inp.setAttribute('role','combobox');inp.setAttribute('aria-autocomplete','list');inp.setAttribute('aria-controls','sg9');inp.setAttribute('aria-expanded','false');
  const touch=matchMedia('(pointer:coarse)').matches||'ontouchstart' in window;
  let items=null,res=[],act=-1,t=0,lastQ='';
  const getItems=()=>items||(items=o.items());
  function place(){if(box.hidden)return;const r=inp.getBoundingClientRect();const vv=window.visualViewport;
    let bottom=vv?vv.offsetTop+vv.height:innerHeight;
    if(touch&&(!vv||vv.height>innerHeight*0.85))bottom=Math.min(bottom,innerHeight*0.56);// keyboard not reported (e.g. inside an app frame): assume it covers the lower ~44%
    const top=vv?Math.max(r.top,vv.offsetTop):r.top;
    const below=bottom-r.bottom-8,above=r.top-(vv?vv.offsetTop:0)-8;
    box.style.left=Math.max(4,r.left)+'px';box.style.width=Math.min(Math.max(r.width,300),innerWidth-8-Math.max(4,r.left))+'px';
    if(below<150&&above>below){box.style.top='';box.style.bottom=(innerHeight-r.top+4)+'px';box.style.maxHeight=Math.max(120,above)+'px'}
    else{box.style.bottom='';box.style.top=(r.bottom+4)+'px';box.style.maxHeight=Math.max(120,below)+'px'}}
  function close(){box.hidden=true;inp.setAttribute('aria-expanded','false');inp.removeAttribute('aria-activedescendant');act=-1}
  function setAct(i){act=i;box.querySelectorAll('.sg9o').forEach((b,j)=>{b.setAttribute('aria-selected',j===i?'true':'false');if(j===i){inp.setAttribute('aria-activedescendant',b.id);b.scrollIntoView({block:'nearest'})}})}
  function run(){const q=inp.value.trim();lastQ=q;const qn=norm(q);
    if(qn.replace(/ /g,'').length<(CJK.test(qn)?1:2)){close();return}
    const qt=qn.split(' ').filter(Boolean),qc=qn.replace(/ /g,'');
    const sc=[];for(const it of getItems()){const s=score(qn,qt,qc,it);if(s>0)sc.push([s,it])}
    sc.sort((a,b)=>b[0]-a[0]);
    const pl=sc.filter(x=>x[1].p),ch=sc.filter(x=>!x[1].p);
    const maxP=o.maxPlaces||5,maxC=o.maxChurches||6;
    let pick=pl.slice(0,maxP),pc=ch.slice(0,maxC);
    // keep only strong places when churches are much stronger, and vice versa
    const top=sc.length?sc[0][0]:0;pick=pick.filter(x=>x[0]>=top-2.5);pc=pc.filter(x=>x[0]>=top-2.5);
    const placesFirst=pick.length&&(!pc.length||pick[0][0]>=pc[0][0]-1);
    const groups=placesFirst?[[o.placeHead||'Places',pick],[o.churchHead||'Churches',pc]]:[[o.churchHead||'Churches',pc],[o.placeHead||'Places',pick]];
    res=[];let h='';let k=0;
    for(const [head,arr] of groups){if(!arr.length)continue;h+=`<div class="sg9h" aria-hidden="true">${esc(head)}</div>`;
      for(const [s,it] of arr){res.push(it);h+=`<button type="button" class="sg9o" role="option" id="sg9o${k}" data-i="${k}" aria-selected="false" tabindex="-1"><span class="sg9k${it.p?' pl':''}">${esc(it.k)}</span><span class="sg9t"><div class="sg9l">${hl(it.l,qt)}</div>${it.s?`<div class="sg9s">${esc(it.s)}</div>`:''}</span></button>`;k++}}
    const n=o.count?o.count(q):null;
    if(!res.length)h+=`<div class="sg9none" role="status">${o.noneText?o.noneText(q):'No church or place matches “'+esc(q)+'”.'}</div>`;
    if(n){h+=`<button type="button" class="sg9o sg9all" role="option" id="sg9o${k}" data-i="all" aria-selected="false" tabindex="-1"><span class="sg9t">${o.allText?o.allText(n,q):'Show all '+n+' matching churches in the list'}</span></button>`}
    box.innerHTML=h;box.hidden=false;inp.setAttribute('aria-expanded','true');act=-1;place();box.scrollTop=0}
  function choose(i){const q=inp.value.trim();if(i==='all'){close();if(touch)inp.blur();o.showAll&&o.showAll(q);return}
    const it=res[+i];if(!it)return;close();if(touch)inp.blur();try{it.go()}catch(e){console.warn('sg9',e)}}
  inp.addEventListener('input',()=>{clearTimeout(t);t=setTimeout(run,o.delay||70)});
  inp.addEventListener('focus',()=>{if(touch){setTimeout(()=>{const r=inp.getBoundingClientRect();if(r.top>innerHeight*0.3)inp.scrollIntoView({block:'start',behavior:'smooth'});setTimeout(()=>{if(inp.value.trim())run();else place()},350)},250)}else if(inp.value.trim())run()});
  inp.addEventListener('keydown',e=>{if(box.hidden){if(e.key==='ArrowDown'&&inp.value.trim()){run();e.preventDefault()}return}
    const opts=box.querySelectorAll('.sg9o');
    if(e.key==='ArrowDown'){e.preventDefault();setAct(Math.min(opts.length-1,act+1))}
    else if(e.key==='ArrowUp'){e.preventDefault();setAct(Math.max(-1,act-1))}
    else if(e.key==='Enter'){e.preventDefault();e.stopImmediatePropagation();const b=opts[act>=0?act:0];if(b)choose(b.dataset.i)}
    else if(e.key==='Escape'){close();e.stopImmediatePropagation()}},true);
  box.addEventListener('mousedown',e=>e.preventDefault());
  box.addEventListener('click',e=>{const b=e.target.closest('.sg9o');if(b)choose(b.dataset.i)});
  inp.addEventListener('blur',()=>setTimeout(()=>{if(document.activeElement!==inp&&!box.contains(document.activeElement))close()},180));
  document.addEventListener('pointerdown',e=>{if(!box.hidden&&e.target!==inp&&!box.contains(e.target))close()},true);
  const rp=()=>place();window.addEventListener('resize',rp);window.addEventListener('scroll',rp,true);if(window.visualViewport){visualViewport.addEventListener('resize',rp);visualViewport.addEventListener('scroll',rp)}
  return {run,close,box,refresh:()=>{items=null}}}
window.SG9={attach,norm,toast,esc,score,toks};
})();

/* London Data adapter for sg9 suggestions. Needs page globals: DATA, WD, S, map, bLayer, wLayer, select, update, match, borFilter, wardFilter. */
(function(){
function ready(){return window.SG9&&typeof DATA!=='undefined'&&typeof WD!=='undefined'&&typeof bLayer!=='undefined'&&bLayer.getLayers().length&&document.getElementById('q')}
function init(){
const $=s=>document.querySelector(s),esc=SG9.esc,inp=$('#q');
const fmt=n=>Number(n).toLocaleString('en-GB');
// ---- area groups (official definitions; every borough list checked against the 33 boroughs) ----
const A={
 'NHS South West London':['Croydon','Kingston upon Thames','Merton','Richmond upon Thames','Sutton','Wandsworth'],
 'NHS South East London':['Bexley','Bromley','Greenwich','Lambeth','Lewisham','Southwark'],
 'NHS North West London':['Brent','Ealing','Hammersmith and Fulham','Harrow','Hillingdon','Hounslow','Kensington and Chelsea','Westminster'],
 'NHS North Central London':['Barnet','Camden','Enfield','Haringey','Islington'],
 'NHS North East London':['Barking and Dagenham','City of London','Hackney','Havering','Newham','Redbridge','Tower Hamlets','Waltham Forest'],
 'London Plan Central':['Camden','City of London','Islington','Kensington and Chelsea','Lambeth','Southwark','Westminster'],
 'London Plan North':['Barnet','Enfield','Haringey'],
 'London Plan East':['Barking and Dagenham','Bexley','Greenwich','Hackney','Havering','Lewisham','Newham','Redbridge','Tower Hamlets','Waltham Forest'],
 'London Plan South':['Bromley','Croydon','Kingston upon Thames','Merton','Richmond upon Thames','Sutton','Wandsworth'],
 'London Plan West':['Brent','Ealing','Hammersmith and Fulham','Harrow','Hillingdon','Hounslow'],
 'Inner London':['Camden','City of London','Greenwich','Hackney','Hammersmith and Fulham','Islington','Kensington and Chelsea','Lambeth','Lewisham','Southwark','Tower Hamlets','Wandsworth','Westminster']};
const BN=bLayer.getLayers().map(l=>l.feature.properties.name);
A['Outer London']=BN.filter(b=>!A['Inner London'].includes(b));
const AREAS=[
 ['South West London','NHS South West London','NHS area (South West London ICB)',['south west london','sw london','southwest london']],
 ['South East London','NHS South East London','NHS area (South East London ICB)',['south east london','se london','southeast london']],
 ['North West London','NHS North West London','NHS area (North West London ICB)',['north west london','nw london','northwest london']],
 ['North Central London','NHS North Central London','NHS area (North Central London ICB)',['north central london','north london']],
 ['North East London','NHS North East London','NHS area (North East London ICB)',['north east london','ne london','northeast london']],
 ['Central London','London Plan Central','London Plan sub-region',['central london']],
 ['North London','London Plan North','London Plan sub-region',['north london']],
 ['East London','London Plan East','London Plan sub-region',['east london']],
 ['South London','London Plan South','London Plan sub-region',['south london']],
 ['West London','London Plan West','London Plan sub-region',['west london']],
 ['Inner London','Inner London','Inner London boroughs (ONS)',['inner london']],
 ['Outer London','Outer London','Outer London boroughs (ONS)',['outer london']]];
const PCA={SW:'South West London',SE:'South East London',N:'North London',NW:'North West London',E:'East London',EC:'East Central London',WC:'West Central London',W:'West London',BR:'Bromley',CR:'Croydon',DA:'Dartford',EN:'Enfield',HA:'Harrow',IG:'Ilford',KT:'Kingston',RM:'Romford',SM:'Sutton',TW:'Twickenham',UB:'Southall',WD:'Watford'};
const oc=d=>String(d.postcode||'').toUpperCase().trim().split(/\s+/)[0]||'';
const byB={};DATA.forEach(d=>{(byB[d.borough]=byB[d.borough]||[]).push(d)});
const byOC={};DATA.forEach(d=>{const o=oc(d);if(/^[A-Z]{1,2}\d/.test(o))(byOC[o]=byOC[o]||[]).push(d)});
const byPA={};Object.keys(byOC).forEach(o=>{const a=o.match(/^[A-Z]+/)[0];(byPA[a]=byPA[a]||[]).push(...byOC[o])});
const wN={};WD.forEach(w=>wN[w.c]=0);DATA.forEach(d=>{if(d.wc in wN)wN[d.wc]++});
// ---- place filter (area / postcode) shown as a pill under the search box ----
S.sg9=null;
{const _m=match;match=function(d,s){if(S.sg9&&!S.sg9.ids.has(d.n))return false;return _m(d,s)}}
const pill=document.createElement('div');pill.className='sg9pill';pill.hidden=true;
const sw=$('.searchwrap');sw&&sw.parentNode.insertBefore(pill,sw.nextSibling);
function drawPill(){if(!S.sg9){pill.hidden=true;pill.innerHTML='';return}pill.hidden=false;
  pill.innerHTML=`<span>Showing <b>${esc(S.sg9.label)}</b> (${fmt(S.sg9.ids.size)})</span><button type="button" data-sg9x aria-label="Show all London">✕ All London</button>`}
pill.addEventListener('click',e=>{if(e.target.closest('[data-sg9x]')){S.sg9=null;drawPill();update();map.fitBounds(bLayer.getBounds(),{padding:[10,10]})}});
inp.addEventListener('input',()=>{if(S.sg9&&inp.value.trim()){S.sg9=null;drawPill();update()}});
['#reset','#qclear'].forEach(s=>{const b=$(s);b&&b.addEventListener('click',()=>{if(S.sg9){S.sg9=null;drawPill();setTimeout(update,0)}})});
let hl=null;
function outline(bs){if(hl){map.removeLayer(hl);hl=null}const ls=bLayer.getLayers().filter(l=>bs.includes(l.feature.properties.name));if(!ls.length)return null;
  hl=L.featureGroup(ls.map(l=>L.geoJSON(l.feature,{style:{color:'#2d2777',weight:3,fill:false,dashArray:'6 4'},interactive:false}))).addTo(map);setTimeout(()=>{if(hl){map.removeLayer(hl);hl=null}},15000);return hl.getBounds()}
const phone=()=>innerWidth<=820;
function setQ(v){inp.value=v;inp.dispatchEvent(new Event('input',{bubbles:true}))}
function closeCard(){const c=document.querySelector('#card');if(c&&phone())c.hidden=true}
function clearOther(){S.ward='';if(S.near)S.near=null;if(S.f)S.f.bor=''}
function showList(){const l=$('#list');if(l&&phone())setTimeout(()=>{(document.querySelector('.listwrap')||l).scrollIntoView({behavior:'smooth',block:'start'})},150)}
function done(msg){if(phone())SG9.toast(msg+' <button type="button" data-sg9list>List</button>',7000)}
document.addEventListener('click',e=>{if(e.target.closest('[data-sg9list]')){document.querySelectorAll('.sg9toast').forEach(t=>t.remove());showList()}});
function goSet(label,arr,bounds){clearOther();closeCard();S.sg9={label,ids:new Set(arr.map(d=>d.n))};setQ('');drawPill();update();
  const b=bounds||L.latLngBounds(arr.filter(d=>d.lat).map(d=>[d.lat,d.lon]));if(b&&b.isValid())setTimeout(()=>{map.invalidateSize();map.fitBounds(b,{padding:[20,20],maxZoom:15})},80);
  done(`${esc(label)}: ${fmt(arr.length)} churches.`)}
function items(){const out=[];
  AREAS.forEach(([lab,key,src,al])=>{const bs=A[key];const arr=bs.flatMap(b=>byB[b]||[]);
    out.push({p:1,k:'Area',l:lab,s:`${src}: ${bs.length} boroughs, ${fmt(arr.length)} churches`,t:[lab,...al],w:0.9,go:()=>{const bb=outline(bs);goSet(lab,arr,bb)}})});
  BN.forEach(b=>{const n=(byB[b]||[]).length;out.push({p:1,k:'Borough',l:b,s:`London borough, ${fmt(n)} churches`,t:[b,b.replace(/ upon Thames| and /g,' ')],w:1,go:()=>{S.sg9=null;drawPill();setQ('');S.near=null;borFilter(b);done(`${esc(b)}: ${fmt(n)} churches.`)}})});
  WD.forEach(w=>out.push({p:1,k:'Ward',l:w.n,s:`Ward in ${w.b}, ${fmt(wN[w.c]||0)} churches`,t:[w.n],w:0.5,go:()=>{S.sg9=null;drawPill();setQ('');S.near=null;if(S.f)S.f.bor='';wardFilter(w.c);done(`${esc(w.n)} ward: ${fmt(wN[w.c]||0)} churches.`)}}));
  Object.keys(byPA).forEach(a=>{const arr=byPA[a];out.push({p:1,k:'Postcode',l:a+' postcode area',s:`${PCA[a]||''}${PCA[a]?', ':''}${fmt(arr.length)} churches`,t:[a,a+' postcode'],w:0.6,go:()=>goSet(a+' postcode area',arr)})});
  Object.keys(byOC).forEach(o=>{const arr=byOC[o];const bs=[...new Set(arr.map(d=>d.borough))];out.push({p:1,k:'Postcode',l:o,s:`Postcode district in ${bs.slice(0,2).join(', ')}${bs.length>2?'…':''}, ${fmt(arr.length)} churches`,t:[o],w:0.8,go:()=>goSet('Postcode '+o,arr)})});
  DATA.forEach(d=>{const sub=[d.borough,d.postcode,d.dg||d.denom_group].filter(Boolean).join(' · ');
    out.push({k:'Church',l:d.name,s:sub,t:[d.name,d.legal_name,d.postcode,d.address,d.pastor,d.denomination,d.wn],w:d.spend?Math.min(0.8,Math.log10(d.spend+1)/7):0,go:()=>{S.sg9=null;drawPill();clearOther();setQ(d.name);select(d.n)}})});
  return out}
SG9.attach({input:inp,items,label:'Church and place suggestions',placeHead:'Places',churchHead:'Churches',
  count:q=>{const t=($('#count')||{}).textContent||'';const m=t.match(/^([\d,]+) of/);return m?+m[1].replace(/,/g,''):(/^All/.test(t)?null:null)},
  allText:(n,q)=>`Show all ${fmt(n)} churches matching “${esc(q)}” in the list`,
  noneText:q=>`No church or place matches “${esc(q)}”. Try part of a church name, a borough, ward or postcode (e.g. SW18).`,
  showAll:q=>{showList()}});
window.SG9LD={A,AREAS,items};
}
let tries=0;(function w(){if(ready())init();else if(tries++<200)setTimeout(w,100)})();
})();
