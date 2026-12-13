'use strict';
const $=id=>document.getElementById(id), mobile=()=>matchMedia('(max-width:740px)').matches;
const shapes={
map:'M3 5l6-2 6 2 6-2v16l-6 2-6-2-6 2z M9 3v16 M15 5v16',
chart:'M3 20h18 M5 16v-5h3v5z M11 16V4h3v12z M17 16V8h3v8z',
info:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M12 11v6M12 7h.01',
globe:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M2 12h20 M12 2c6 5 6 15 0 20-6-5-6-15 0-20',
search:'M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 1 1 15 0M16 16l5 5',
pin:'M19 10c0 5-7 12-7 12S5 15 5 10a7 7 0 0 1 14 0 M14.5 10a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0',
close:'M6 6l12 12M6 18L18 6',down:'M6 9l6 6 6-6',up:'M6 15l6-6 6 6',right:'M9 6l6 6-6 6',back:'M15 6l-6 6 6 6',
download:'M12 3v12M7 10l5 5 5-5M4 15v5h16v-5',filters:'M3 7h3m4 0h11M3 17h11m4 0h3M10 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M18 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0',
church:'M12 2v5M10 4h4M7 21V10l5-3 5 3v11M7 12l-5 3v6h20v-6l-5-3M10 21v-4a2 2 0 0 1 4 0v4M12 11v1',
layers:'M2 7l10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',plus:'M5 12h14M12 5v14', minus:'M5 12h14', fit:'M3 9V4h5M16 4h5v5M21 15v5h-5M8 20H3v-5 M14 12a2 2 0 1 1-4 0 2 2 0 1 1 4 0',
link:'M14 4h6v6M20 4l-9 9 M10 5H4v15h15v-6',check:'M4 12l5 5L20 6',
people:'M15 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0M3 20c0-8 16-8 16 0M18 4q6 3 0 7M19 14q3 1 3 5',
sun:'M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5L19 19M5 19l1.5-1.5M17.5 6.5L19 5',
sort:'M8 20V4L4 8M16 4v16l4-4',list:'M9 6h12M9 12h12M9 18h12M3 6h1M3 12h1M3 18h1'
};
const ic=(k,cl='')=>'<svg viewBox="0 0 24 24" aria-hidden="true" class="'+cl+'"><path d="'+shapes[k]+'"/></svg>';
const esc=v=>String(v??'').replaceAll('&','&amp;').replaceAll('"','&quot;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const n=x=>x.toLocaleString('en-US'),pct=x=>(x*100).toFixed(1)+'%',sign=x=>(x>0?'+':'')+pct(x),fmt=x=>x.toFixed(2)+'×';
let offsetY=0;
let ja=new URLSearchParams(location.search).get('lang')==='ja',compare=false,layer='church',query='',ward='',aff='',lang='',inperson=false,active='',group=[],sorting=[1,-1],country='all',D,W,C,S,paths={},ext=[],ctx,os={},cw=0,ch=0,base=1,z=1,cx=-875,cy=-600,hover='',anim=0,smallMap=false;
const t=(a,b)=>ja?b:a, title=c=>ja?c.name_ja:c.name_en,other=c=>ja?c.name_en:c.name_ja,wt=w=>ja?w.ward_ja:w.ward_en,wby=k=>W.find(w=>w.code===k),cby=id=>C.find(c=>c.id===id),serv=c=>S.filter(s=>s.church_id===c.id);
const xpix=a=>(a-139.75)*90000,ypix=a=>(35.68-a)*110900;
const coords=[[139.754,35.687],[139.781,35.664],[139.733,35.650],[139.709,35.698],[139.746,35.719],[139.790,35.712],[139.822,35.703],[139.814,35.657],[139.726,35.616],[139.686,35.634],[139.727,35.571],[139.629,35.638],[139.691,35.667],[139.664,35.715],[139.619,35.695],[139.712,35.734],[139.739,35.765],[139.782,35.741],[139.683,35.766],[139.611,35.747],[139.799,35.778],[139.861,35.751],[139.874,35.686]];
const groups={
 'Japan Evangelical Lutheran Church':['Lutheran · JELC','日本福音ルーテル教会','#375690','#e7edf9'],
 'Interdenominational':['Interdenominational','超教派','#34605a','#def0eb'],
 'Tokyo Baptist Church':['Tokyo Baptist Church','東京バプテスト教会','#295e9d','#e8f0fc'],
 'UCCJ':['UCCJ','日本基督教団','#1c776e','#e4f3ee'],
 'Japan Baptist Convention':['Baptist','日本バプテスト連盟','#295e9d','#e8f0fc'],
 'Anglican (NSKK)':['Anglican','日本聖公会','#7755a3','#f1ebfa'],
 Catholic:['Catholic','カトリック','#b63d2a','#fce9e4'],
 Orthodox:['Orthodox','正教会','#99601a','#fff0d7'],
 'Wesleyan Holiness':['Wesleyan Holiness','ウェスレアン・ホーリネス教団','#1c776e','#e4f3ee'],
 'Korean Christian Church in Japan':['Korean Christian','在日大韓基督教会','#1c776e','#e4f3ee'],
 'Unconfirmed':['Protestant','プロテスタント','#1c776e','#e4f3ee']};
const abbr=c=>groups[c.affiliation][ja?1:0],trad=k=>ja?({Protestant:'プロテスタント',Catholic:'カトリック',Orthodox:'正教会'})[k]:k;
const countries={all:['All nationalities','外国人総数'],CN:['China','中国'],KR:['South Korea','韓国'],NP:['Nepal','ネパール'],VN:['Vietnam','ベトナム'],MM:['Myanmar','ミャンマー'],PH:['Philippines','フィリピン'],TW:['Taiwan','台湾'],US:['United States','米国'],IN:['India','インド'],ID:['Indonesia','インドネシア'],other:['Other','その他']};
const languages={Japanese:'日本語',English:'英語',Chinese:'中国語',Korean:'韓国語',Taiwanese:'台湾語',Indonesian:'インドネシア語',Portuguese:'ポルトガル語',Spanish:'スペイン語',Vietnamese:'ベトナム語',Polish:'ポーランド語',Tagalog:'タガログ語'};
const recurr={'3rd Sunday':'第3日曜','4th Sunday':'第4日曜','Every Saturday':'毎週土曜','Every Sunday':'毎週日曜','2nd, 3rd, 4th Sundays':'第2・3・4日曜','2nd Sunday':'第2日曜',Sunday:'日曜','2nd Saturday':'第2土曜','1st Sunday':'第1日曜','2nd, 4th Sundays':'第2・4日曜','Most Sundays':'通常の日曜','Excludes 3rd Sunday':'第3日曜を除く'};
const serviceNotes={'U128':['台湾語の表記は教区資料によります。','中国語の種類は未確認です。','台湾語礼拝との重複を要確認。'],'P001':['日本語ページは13:30、英語ページは14:30と記載。','中国語の種類は未確認です。'],'P002':['通訳なし。','日本語の同時通訳あり。','暫定休止中。'],'P003':['オンラインのみ。','大久保会堂。他の土曜は場所が変わる場合があります。'],'C001':['手話あり。','','','マリア聖堂。','','マリア聖堂。','マリア聖堂。'],'C004':['イエズス会中国センター。復活祭・聖霊降臨祭は正午から。'],'O001':['聖体礼儀。使用言語は未確認です。'],'O002':['第2日曜は代式祈祷。教会にご確認ください。']};
const opt=(v,k,label)=>'<option value="'+esc(k)+'" '+(k===v?'selected':'')+'>'+esc(label)+'</option>';
const button=(doit,icon,label,cls='ico')=>'<button class="'+cls+'" data-do="'+doit+'" title="'+esc(label)+'" aria-label="'+esc(label)+'">'+ic(icon)+'</button>';
const link=(url,label)=>'<a class="ext" href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">'+esc(label)+ic('link')+'</a>',src=(k,label=k)=>link(D.sources[k],label);
const nameLang=k=>k?k.split(' / ').map(l=>ja?languages[l]:l).join(' / '):t('Language unconfirmed','言語未確認');
const metric=()=>({church:[t('Churches','教会'),'church',null,null],res:[t('Residents','人口'),'people',w=>w.register_20260101.all,n,t('Registered residents · Jan 2026','住民基本台帳人口・2026年1月')],foreign:[t('Foreign resident share','外国人比率'),'globe',w=>w.register_20260101.foreign/w.register_20260101.all,pct,t('Share of residents · Jan 2026','外国人住民の割合・2026年1月')],day:[t('Daytime population ratio','昼夜間人口比率'),'sun',w=>w.census_2020.daytime/w.census_2020.resident,fmt,t('Daytime / resident population · 2020','昼間人口 ÷ 常住人口・2020年')],future:[t('Projected growth','人口増減予測'),'chart',w=>w.projections_202503[4].resident/w.census_2020.resident-1,sign,t('Projected resident change · 2020–45','常住人口の増減予測・2020～45年')],nation:[t('Nationality or region','国籍・地域'),'people',w=>w.foreign_20261001[country],n,t('Registered residents · Oct 2026','外国人住民・2026年10月')]}),stat=(w,key)=>{let m=metric()[key];return m[3](m[2](w))};
function setHeader(){
 document.documentElement.lang=ja?'ja':'en';
 $('header').innerHTML='<button class="brand" data-do="home" aria-label="ChurchMaps Tokyo"><img src="mark.svg" alt="">ChurchMaps<span class="city">'+t('Tokyo<i>東京</i>','東京<i>Tokyo</i>')+'</span></button><nav>'+[['map','map',t('Map','地図')],['compare','chart',t('Compare wards','区別比較')]].map(([a,i,s],j)=>'<button class="'+(compare===!!j?'on':'')+'" data-do="'+a+'" aria-label="'+s+'" aria-pressed="'+(compare===!!j)+'">'+ic(i)+'<span class="navtext">'+s+'</span></button>').join('')+'</nav><div class="tools"><button class="quiet" data-do="about" aria-label="'+t('About the data','データについて')+'">'+ic('info')+'<span class="tooltext">'+t('About the data','データについて')+'</span></button><button class="box" data-do="locale">'+ic('globe')+t('日本語','English')+'</button></div>';
 $('map').inert=$('aside').inert=compare;$('map').ariaLabel=t('Map','地図');
 $('handle').ariaLabel=t('Expand or collapse list','一覧の開閉');$('canvas').ariaLabel=t('Tokyo map. Use arrow keys to pan, plus and minus to zoom.','東京地図。矢印キーで移動、プラス・マイナスで拡大縮小。');
}
function setSearch(){
 $('top').innerHTML='<div class="row titles"><div class="flex"><h1>'+t('Church directory','教会一覧')+'</h1><span id="num" class="tag count"></span></div><div class="flex">'+button('csv','download',t('Download filtered CSV','検索結果をCSVで保存'))+button('toggle',$('aside').classList.contains('open')?'down':'up',t('Toggle directory','一覧の開閉'),'ico mobonly')+'</div></div><label class="search">'+ic('search')+'<input id="query" type="search" autocomplete="off" placeholder="'+t(mobile()?'Search churches or areas':'Search churches or neighbourhoods','教会名・地域名で検索')+'" aria-label="'+t('Search churches or neighbourhoods','教会名・地域名で検索')+'" value="'+esc(query)+'"></label><div class="filters"><label><select id="ward" aria-label="'+t('Ward','区')+'">'+opt(ward,'',t('All wards','すべての区'))+[...W].sort((a,b)=>ja?0:wt(a).localeCompare(wt(b))).map(w=>opt(ward,w.code,wt(w))).join('')+'</select></label><label><select id="aff" aria-label="'+t('Church group','教派')+'">'+opt(aff,'',t('All traditions','すべての教派'))+['Protestant','Catholic','Orthodox'].map(k=>opt(aff,k,trad(k))).join('')+'<optgroup label="'+t('Protestant groups','プロテスタントの教団')+'">'+Object.keys(groups).filter(k=>!['Catholic','Orthodox'].includes(k)).map(k=>opt(aff,k,k==='Unconfirmed'?t('Unconfirmed group','所属未確認'):(!ja&&k==='Japan Baptist Convention'?'Japan Baptist Convention':groups[k][ja?1:0]))).join('')+'</optgroup></select></label>'+button('filters','filters',t('Worship filters','礼拝で絞り込み'),'ico'+(lang||inperson?' active':''))+'</div><div class="row result" id="result"></div>';
 $('query').oninput=e=>{query=e.target.value;group=[];update(true);moveForFilter()};$('query').onfocus=()=>expand(true);
 $('ward').onchange=e=>chooseWard(e.target.value);$('aff').onchange=e=>{aff=e.target.value;group=[];update(true);moveForFilter();expand(true)};
}
const normalize=s=>s.normalize('NFKC').normalize('NFD').replace(/[\u0300-\u036f]/g,'').normalize('NFC').toLowerCase().replace(/[\s\-’'.]/g,'');
function filtered(skipWard=false){
 let q=normalize(query);
 return C.filter(c=>(!q||c.search.includes(q))&&(skipWard||!ward||ward===c.ward_code)&&(!aff||aff===c.tradition||aff===c.affiliation)&&(!(lang||inperson)||serv(c).some(s=>s.status!=='Suspended'&&(!lang||s.language?.split(' / ').includes(lang))&&(!inperson||s.mode==='On site')))&&(!group.length||group.includes(c.id)))
}
function card(c){
 const g=groups[c.affiliation];
 return '<button class="entry" data-church="'+c.id+'" style="--hue:'+g[2]+';--tint:'+g[3]+'"><span class="churchicon">'+ic('church')+'</span><span class="copy"><span class="ename">'+esc(title(c))+'</span><span class="original">'+esc(other(c))+'</span><span class="where">'+ic('pin')+wt(wby(c.ward_code))+' <em>·</em> <span>'+abbr(c)+'</span></span></span>'+ic('right','end')+'</button>'
}
function profile(w){
 return '<div class="profile"><div class="row"><h2>'+wt(w)+(ja?'':' <small>'+w.ward_ja+'</small>')+'</h2><button data-ward="" class="textlink">'+t('All wards','全区')+'</button></div><div class="stats"><div><small>'+t('Residents · 2026','人口・2026年')+'</small><b>'+stat(w,'res')+'</b></div><div><small>'+t('Foreign share · 2026','外国人比率・2026年')+'</small><b>'+stat(w,'foreign')+'</b></div><div><small>'+t('Day / resident · 2020','昼夜比・2020年')+'</small><b>'+stat(w,'day')+'</b></div><div><small>'+t('Growth · 2020–45 est.','人口増減予測・2020～45年')+'</small><b>'+stat(w,'future')+'</b></div></div><button class="textlink" data-profile="'+w.code+'">'+t('Full ward profile','区の詳細')+' '+ic('chart')+'</button></div>'
}
function update(reset=false){
 let rows=filtered(),wardCount=new Set(rows.map(c=>c.ward_code)).size;$('num').textContent=rows.length;$('status').textContent=rows.length+t(' listings','件');let f=!!(ward||query||lang||aff||group.length||inperson);
 $('result').innerHTML='<span>'+(group.length?t('Selected neighbourhood','選択した町丁目'):lang?nameLang(lang)+(inperson?t(' · On site','・対面'):''):inperson?t('On-site schedules','対面礼拝'):t('Sample across ','調査対象 ')+wardCount+t(wardCount===1?' ward':' wards','区'))+'</span>'+(f?'<button class="textlink" data-do="clear">'+t('Clear filters','絞り込み解除')+'</button>':'<button class="textlink" data-do="filters">'+ic('globe')+t('Languages','言語')+'</button>');
 $('ward').classList.toggle('changed',!!ward);$('aff').classList.toggle('changed',!!aff);
 $('top').querySelector('[data-do="csv"]').disabled=!rows.length;
 $('list').innerHTML=(ward?profile(wby(ward)):'')+(rows.length?rows.map(card).join(''):'<div class="empty"><h3>'+t('No matches in this sample','該当する登録がありません')+'</h3><p>'+t('Other congregations may serve this area. Try a broader search.','未掲載の教会もあります。条件を変えて検索してください。')+'</p><button class="box" data-do="clear">'+t('Clear filters','絞り込み解除')+'</button></div>');
 if(reset)$('list').scrollTop=0;
 $('details').hidden=!active;$('aside').classList.toggle('detail',!!active);$('top').inert=!!active;$('list').inert=!!active;if(active)detail(cby(active));draw()
}
function detail(c){
 const w=wby(c.ward_code),s=serv(c),groupLabel=ja?(c.affiliation==='Unconfirmed'?'未確認':abbr(c)):c.affiliation==='UCCJ'?'United Church of Christ in Japan':c.affiliation;
 const url='https://www.google.com/maps/search/?api=1&query='+encodeURIComponent((c.address_ja||'東京都'+w.ward_ja)+' '+c.name_ja);
 $('details').innerHTML='<div class="row"><button data-do="back" class="back">'+ic('back')+t('Directory','一覧に戻る')+'</button><button data-profile="'+w.code+'" class="textlink">'+wt(w)+' '+ic('chart')+'</button></div><h2 class="detailTitle">'+esc(title(c))+'</h2><div class="alt">'+esc(other(c))+'</div><span class="tag">'+trad(c.tradition)+'</span> <span class="tag">'+(ja?({Church:'教会','Mission station':'伝道所',Cathedral:'大聖堂'})[c.listing]:c.listing)+'</span><div class="note"><strong>'+(c.address_ja?t('Published address','掲載住所'):t('Approximate location','町丁目の代表点'))+'</strong><p>'+esc(c.address_ja||(w.ward_ja+c.town))+(c.postcode?'　〒'+c.postcode:'')+'</p><p>'+t('The pin marks the neighbourhood. Check the current venue before travelling.','地図のピンは町丁目の代表点です。訪問前に礼拝場所をご確認ください。')+'</p><div class="links">'+link(url,t('Search Google Maps','Google マップで検索'))+link(location.pathname+(ja?'?lang=ja':'')+'#church='+c.id,t('Link to listing','個別リンク'))+'</div></div>'+facts([[t('Affiliation','所属'),groupLabel],[t('Source','出典'),src(c.source,(c.source==='NSKK'?'NSKK · 2022':c.tradition==='Catholic'?t('Parish page','教区の案内'):c.source))],...(c.listed_access?[[t('Access','アクセス'),esc(c.listed_access)]]:[])])+'<h3 class="sectionhead">'+(c.tradition==='Catholic'?t('Mass times','ミサの時間'):t('Worship services','礼拝案内'))+'</h3>'+(s.length?'<p class="small">'+t('Selected published times in Japan Standard Time. Confirm changes with the church.','掲載例は日本時間です。最新の案内は教会にご確認ください。')+'</p>'+s.map((r,i)=>'<div class="service"><div class="row"><strong>'+nameLang(r.language)+'</strong><b class="'+(r.status!=='Listed'?'warn':'')+'">'+(r.status==='Suspended'?t('Suspended','休止中'):r.time_jst||t('Time disputed','時刻要確認'))+'</b></div><small>'+(ja?recurr[r.recurrence]:r.recurrence)+' · '+(r.mode==='Online'?t('Online','オンライン'):t('In person','対面'))+'</small><p>'+esc(ja?(serviceNotes[c.id]?.[i]||''):r.note)+'</p>'+src(r.source,t('Schedule','礼拝案内'))+(r.second_source?'　'+src(r.second_source,t('Second source','別の案内')):'')+'</div>').join(''):'<p class="note">'+t('No schedule has been checked for this listing. Follow its source for further details.','礼拝時間・言語は未確認です。出典をご確認ください。')+'</p>')+'<button class="box" data-ward="'+w.code+'">'+t('Explore '+w.ward_en+' ward',w.ward_ja+'の教会を表示')+'</button>';
 $('details').scrollTop=0
}
const facts=arr=>'<dl class="facts">'+arr.map(([a,b])=>'<div><dt>'+a+'</dt><dd>'+b+'</dd></div>').join('')+'</dl>';
function expand(on){$('aside').classList.toggle('open',on);$('handle').setAttribute('aria-expanded',String(on));let b=$('top').querySelector('[data-do="toggle"]');if(b)b.innerHTML=ic(on?'down':'up')}
function moveForFilter(){if(ward)fitWard(ward);else go(-875,-600,1)}
function chooseWard(id){active='';ward=id;group=[];compare=false;setHeader();$('compare').hidden=true;setSearch();expand(true);update(true);moveForFilter()}
function openChurch(id){if(layer!=='church'){layer='church';controls()}active=id;let c=cby(id);expand(false);update();go(c.x,c.y+((mobile()?ch*.25:0)/(base*5)),5)}
function clearAll(home){ward=aff=query=lang=active='';inperson=false;group=[];if(home){layer='church';country='all';compare=false;$('compare').hidden=true;setHeader();controls();expand(false)}setSearch();update(true);moveForFilter()}
const colors=['#d8ece5','#a1d0c2','#68b3a9','#368a88','#166269'];
let sorted=[],stretch=1,lastPaint=0;
function nationSelect(id){return '<select aria-label="'+t('Nationality or region','国籍・地域')+'" id="'+id+'">'+Object.entries(countries).map(([k,a])=>opt(country,k,a[ja?1:0])).join('')+'</select>'}
function controls(){
 const m=metric();
 $('layers').innerHTML='<button data-do="layers" aria-haspopup="true" aria-expanded="false">'+ic('layers')+m[layer][0]+ic('down')+'</button><div class="popup" hidden>'+Object.entries(m).map(([k,a])=>'<button data-layer="'+k+'" class="'+(k===layer?'sel':'')+'">'+ic(a[1])+a[0]+(k===layer?ic('check'):'')+'</button>').join('')+'</div>';
 $('navigation').innerHTML='<div>'+button('plus','plus',t('Zoom in','拡大'),'')+button('minus','minus',t('Zoom out','縮小'),'')+'</div><div>'+button('fit','fit',t('Fit all wards','全区を表示'),'')+'</div>';
}
function makeLegend(){
 if(!D)return;
 let close=z>1.55&&layer==='church',m=metric()[layer];
 let state=[layer,ja,close,country].join();if($('legend').dataset.state===state)return;$('legend').dataset.state=state;
 if(layer==='church'){
 $('legend').innerHTML=(!close?'<div class="flex"><i class="dot"></i><strong>'+t('Sample listings by ward','区ごとの掲載例')+'</strong></div>':'<div class="key">'+[['#1c776e','Protestant'],['#b63d2a','Catholic'],['#99601a','Orthodox']].map(([col,k])=>'<span><i class="dot" style="--bg:'+col+'"></i>'+trad(k)+'</span>').join('')+'</div>')+'<small>'+(!close?t('Select a ward to explore churches','区を選んで詳しく見る'):t('Neighbourhoods only · Check venues','町丁目の代表点・会場は要確認'))+'</small>';return
 }
 sorted=W.map(w=>m[2](w)).sort((a,b)=>a-b);
 $('legend').innerHTML=(layer==='nation'?nationSelect('nation')+'<br>':'')+'<strong>'+m[4]+'</strong><div class="ramp">'+colors.map(c=>'<i style="background:'+c+'"></i>').join('')+'</div><div class="rampLabels"><span>'+m[3](sorted[0])+'</span><span>'+t('Ward rank','23区内の順位')+'</span><span>'+m[3](sorted.at(-1))+'</span></div>';
 if($('nation'))$('nation').onchange=e=>{country=e.target.value;draw()}
}
function resize(){
 let a=$('canvas'),r=$('map').getBoundingClientRect();if(!r.width||!r.height)return;cw=r.width;ch=r.height;
 let ratio=Math.min(devicePixelRatio||1,2);a.width=Math.round(cw*ratio);a.height=Math.round(ch*ratio);ctx=a.getContext('2d');ctx.setTransform(ratio,0,0,ratio,0,0);
 base=Math.min((cw-30)/32050,(ch-(mobile()?64:27))/31400);base=Math.max(.006,base);smallMap=base<.0167;
 if(active){let c=cby(active);cy=c.y+(mobile()?ch*.25/(base*z):0)}
 draw()
}
function zoomAt(value,px=cw/2,py=ch/2){
 let next=Math.max(1,Math.min(value,12));let a=1/base*(1/z-1/next);
 go(cx+(px-cw/2)*a,cy+(py-ch/2)*a,next)
}
function go(x,y,value){
 let to=Math.max(1,Math.min(value,12));if(to===1){x=-875;y=-600}
 let start=performance.now(),x0=cx,y0=cy,z0=z,dur=matchMedia('(prefers-reduced-motion: reduce)').matches?0:245;
 cancelAnimationFrame(anim);
 const step=now=>{let f=dur?Math.min(1,(now-start)/dur):1;f=1-(1-f)**3;z=z0+(to-z0)*f;cx=x0+(x-x0)*f;cy=y0+(y-y0)*f;draw();if(f<1)anim=requestAnimationFrame(step)};anim=requestAnimationFrame(step)
}
function fitWard(id){
 let w=wby(id);if(!w)return;
 let rows=C.filter(c=>c.ward_code===id), xs=rows.map(c=>c.x),ys=rows.map(c=>c.y);
 let x1=Math.min(...xs),x2=Math.max(...xs),y1=Math.min(...ys),y2=Math.max(...ys);
 let target=Math.max(1.9,Math.min(4.6,(cw-85)/(x2-x1+1400)/base,(ch-130)/(y2-y1+1400)/base));
 go((x1+x2)/2,(y1+y2)/2,target)
}
function screen(x,y){return [(x-cx)*z*base+cw/2,(y-cy)*z*base+ch/2+offsetY]}
function draw(){
 if(!ctx||!D)return;makeLegend();let s=base*z;
 offsetY=mobile()&&ch<560&&ch>280&&layer!=='church'?-Math.min(23,Math.max(0,23*(2-z))):0;
 ctx.save();ctx.fillStyle='#eef0eb';ctx.fillRect(0,0,cw,ch);ctx.translate(cw/2,ch/2+offsetY);ctx.scale(s,s);ctx.translate(-cx,-cy);
 ctx.lineJoin='round';ctx.lineCap='round';
 const fill=(p,c)=>{if(!p)return;ctx.fillStyle=c;ctx.fill(p,'evenodd')},stroke=(p,c,w)=>{if(!p)return;ctx.strokeStyle=c;ctx.lineWidth=w/s;ctx.stroke(p)};
 const sea='#abd7e5';
 fill(bay,sea);
 for(let p of ext){fill(p,'#edeFea');stroke(p,'#d4dad5',.85)}
 for(let w of W)fill(paths[w.code],'#faf9f4');
 let level=Math.min(2.2,z**.47);
 fill(os.parks,'#cbe2c1');
 stroke(os.secondary,'#e5e3db',.95*level);stroke(os.secondary,'#fffefa',.48*level);
 stroke(os.main,'#dbd9cd',1.7*level);stroke(os.main,'#ffffff',1.03*level);
 fill(os.water,sea);stroke(os.water,sea,.37);
 if(layer!=='church'){
 ctx.save();ctx.globalAlpha=.81;
 for(let w of W){let v=metric()[layer][2](w);let rank=sorted.indexOf(v);fill(paths[w.code],colors[Math.floor(rank*5/23)])}ctx.restore()
 }
 if(ward)fill(paths[ward],layer==='church'?'#dc533318':'#ffffff16');
 if(hover&&hover!==ward)fill(paths[hover],'#d7483218');
 for(let w of W){
 let p=paths[w.code];
 if(layer==='church'){ctx.setLineDash([3.4,2.8].map(x=>x/s));stroke(p,'#a8b2aa',.9);ctx.setLineDash([])}else stroke(p,'#f8fffe',1.3)
 }
 if(ward)stroke(paths[ward],layer==='church'?'#be4835':'#173c43',2.2);
 ctx.restore();
 function areaLabel(lon,lat,a,b,w,water=false){
 let [x,y]=screen(xpix(lon),ypix(lat));ctx.save();ctx.font=(water?'italic 500 ':'500 ')+(smallMap?12:14)+'px '+(water?'Georgia, serif':'Arial, sans-serif');ctx.textAlign='center';ctx.fillStyle=water?'#487e96':'#89968f';if('letterSpacing'in ctx)ctx.letterSpacing=smallMap?'1px':'2.4px';let label=t(a,b),half=ctx.measureText(label).width/2;if(x>half+4&&x<cw-half-4&&y>16&&y<ch-2)ctx.fillText(label,x,y);ctx.restore()
 }
 areaLabel(139.846,35.574,'Tokyo Bay','東京湾',1,true);
 areaLabel(139.54,35.712,'MUSASHINO','武蔵野市');
 areaLabel(139.555,35.652,'CHOFU','調布市');
 areaLabel(139.664,35.558,'KAWASAKI','川崎市');
 areaLabel(139.948,35.714,'ICHIKAWA','市川市');
 areaLabel(139.925,35.646,'URAYASU','浦安市');
 areaLabel(139.698,35.82,'SAITAMA','埼玉県');
 markers();let size=[5000,2000,1000,500,200,100].find(v=>v*s<(mobile()?60:94))||100;$('scale').style.width=size*s+'px';$('scale').innerHTML='<span>'+(size>=1000?size/1000+' km':size+' m')+'</span>';
 $('navigation').querySelector('[data-do=minus]').disabled=z<=1.001;$('navigation').querySelector('[data-do=plus]').disabled=z>=11.99;
}
let bay=new Path2D('M-4800 30000 L-4400 16200 L-1600 12200 L-2200 7800 L-1700 2800 L-500 1600 L2500 950 L8800 -480 L14950 2900 L26000 2550 L38000 5000 L48000 50000 L-4700 40000Z');
let lastMarkers='';
function markers(){
 const show=filtered(),s=base*z, small=smallMap&&z<1.52;let out='',laid=[];
 const vis=(x,y)=>x>-36&&y>-50&&x<cw+38&&y<ch+32;
 const place=(x,y,r)=>'left:'+x.toFixed(1)+'px;top:'+y.toFixed(1)+'px;--sz:'+r+'px;';
 if(z<=1.55||layer!=='church'){
 let rows=[],m=metric()[layer],area=layer!=='church';
 for(let w of W){
 let [x,y]=screen(w.x,w.y);if(!vis(x,y))continue;
 let count=show.filter(c=>c.ward_code===w.code).length,tx=area?stat(w,layer):count;
 if(!area&&!count){if(!small)out+='<div class="place" style="'+place(x,y,1)+'">'+wt(w)+'</div>';continue}
 let size=small?25+Math.sqrt(count)*1.05:29+Math.sqrt(count)*3.3;
 let useval=area&&(small||s<.021)&&z<1.55?false:true;
 let label=wt(w),b=area?(useval?tx:label):tx,r=area?Math.max(42,String(b).length*7+11):size;
 rows.push({x,y,w,count,size,r,b,tx,label,showlabel:useval})
 }
 // Resolve collisions between proportional count symbols at small scales.
 for(let k=0;k<12;k++)for(let i=0;i<rows.length;i++)for(let j=i+1;j<rows.length;j++){
 const a=rows[i],b=rows[j],dx=b.x-a.x,dy=b.y-a.y,h=area?(a.showlabel?48:26):((a.size+b.size)*.5+(small?9:17)),width=area?((a.r+b.r)/2+5):((a.r+b.r)*.5+(small?4:13));
 if(Math.abs(dx)>=width||Math.abs(dy)>=h)continue;
 if(width-Math.abs(dx)<h-Math.abs(dy)){let f=Math.sign(dx||1)*(width-Math.abs(dx))*.45;a.x-=f;b.x+=f}else{let f=Math.sign(dy||1)*(h-Math.abs(dy))*.48;a.y-=f;b.y+=f}
 }
 for(let a of rows){
 const {w,count,tx,size,x,y,b,label}=a, desc=label+' · '+tx+(area?'':t(count===1?' listing':' listings','件'));
 let showlabel=a.showlabel&&(!small||z>1.2||count>=10||ward===w.code);
 if(showlabel&&small){for(let q of rows)if(a!==q&&Math.abs(q.x-x)<36&&Math.abs(q.y-y-size/2-8)<q.size/2+8)showlabel=false}
 out+='<button data-region="'+w.code+'" aria-label="'+esc(desc)+'" title="'+esc(desc)+'" class="mk '+(small?'compact ':'')+(area?'area ':'')+(ward===w.code?'sel ':'')+(hover===w.code?'hot':'')+'" style="'+place(x,y,size)+'"><b>'+b+'</b>'+(showlabel?'<span>'+label+'</span>':'')+'</button>'
 }
 }else{
 let piles=[];const selected=active?cby(active):null;
 for(let c of show){
 let [x,y]=screen(c.x,c.y);if(!vis(x,y))continue;
 let same=piles.find(p=>(p.x-x)**2+(p.y-y)**2<(z>7?28:34)**2);
 if(same){same.a.push(c);if(c===selected){same.x=x;same.y=y}}else piles.push({x,y,a:[c]})
 }
 for(let w of W){let [x,y]=screen(w.x,w.y);if(vis(x,y)&&!piles.some(p=>Math.abs(p.x-x)<60&&Math.abs(p.y-y)<36))out+='<div class="place" style="'+place(x,y,0)+'">'+wt(w)+'</div>'}
 for(let p of piles){
 let a=p.a,c=a[0],size=a.length>1?36:32,isSel=a.includes(selected),showOne=a.length===1,co=showOne?({Protestant:'#1c776e',Catholic:'#b63d2a',Orthodox:'#99601a'})[c.tradition]:'#d74832',label=isSel?title(selected):showOne?title(c):a.length+t(' listings','件');
 out+='<button data-pile="'+a.map(c=>c.id).join(',')+'" title="'+esc(label)+'" aria-label="'+esc(label)+'" class="mk '+(showOne?'pin ':'')+(isSel?'sel':'')+'" style="'+place(p.x,p.y,size)+'--hue:'+co+';z-index:'+(isSel?4:2)+'"><b>'+(showOne?ic('church'):a.length)+'</b>'+(isSel?'<span>'+esc(label)+'</span>':'')+'</button>'
 }
 }
 if(lastMarkers!==out){$('markers').innerHTML=out;lastMarkers=out}
}
function pile(ids){
 let rows=ids.split(',').map(cby);
 if(rows.length===1){openChurch(rows[0].id);return}
 const first=rows[0],same=rows.every(c=>first.x===c.x&&first.y===c.y);
 if(!same&&z<11.5){go(rows.reduce((a,b)=>a+b.x,0)/rows.length,rows.reduce((a,b)=>a+b.y,0)/rows.length,Math.min(12,z*2.2));return}
 popup(t('Choose a church','教会を選択'),'<p>'+t('These listings have identical or nearby neighbourhood points.','同じ町丁目、または近くの代表点にある教会です。')+'</p>'+rows.map(card).join(''))
}
function gestures(){
 let host=$('map'),pts=new Map(),start=null,prev=null,drag=false;const norm=e=>{let r=$('canvas').getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top]};
 const avg=()=>{let [p,q]=[...pts.values()];return q?[(p[0]+q[0])/2,(p[1]+q[1])/2,Math.hypot(p[0]-q[0],p[1]-q[1])]:[...p,0]};
 function prevent(){return !$('layers').querySelector('.popup').hidden}
 host.addEventListener('pointerdown',e=>{
 if(e.button!==0||!e.target.closest('#canvas,#markers')||prevent())return;
 cancelAnimationFrame(anim);pts.set(e.pointerId,norm(e));if(pts.size===1){drag=false;start=norm(e)}else drag=true;prev=avg()
 });
 host.addEventListener('pointermove',e=>{
 if(!pts.has(e.pointerId))return;pts.set(e.pointerId,norm(e));let p=avg();
 if(!drag&&Math.hypot(p[0]-start[0],p[1]-start[1])<5)return;
 drag=true;host.setPointerCapture(e.pointerId);$('canvas').classList.add('dragging');
 let nz=prev[2]>0&&p[2]>0?Math.min(12,Math.max(1,z*p[2]/prev[2])):z;
 cx+=(prev[0]-cw/2)/(base*z)-(p[0]-cw/2)/(base*nz);cy+=(prev[1]-ch/2)/(base*z)-(p[1]-ch/2)/(base*nz);z=nz;
 cx=Math.min(16700,Math.max(-18800,cx));cy=Math.min(16200,Math.max(-15500,cy));prev=p;requestDraw()
 });
 const end=e=>{if(!pts.has(e.pointerId))return;pts.delete(e.pointerId);if(pts.size){prev=avg();return}
 $('canvas').classList.remove('dragging');
 if(!drag&&e.target.id==='canvas'){
 let [x,y]=norm(e),wx=cx+(x-cw/2)/(base*z),wy=cy+(y-ch/2-offsetY)/(base*z);ctx.save();ctx.resetTransform();let w=W.find(w=>ctx.isPointInPath(paths[w.code],wx,wy,'evenodd'));ctx.restore();
 if(w){if(layer==='church'){if(z<=1.55)chooseWard(w.code);else if(mobile())expand(false)}else openProfile(w.code)}
 }
 };
 host.addEventListener('pointerup',end);host.addEventListener('pointercancel',e=>{drag=true;end(e)});
 host.addEventListener('click',e=>{if(drag&&e.target.closest('#markers')){e.stopPropagation();drag=false}},true);
 host.addEventListener('wheel',e=>{if(!e.target.closest('#canvas,#markers'))return;e.preventDefault();let [x,y]=norm(e);cancelAnimationFrame(anim);let nz=Math.min(12,Math.max(1,z*Math.exp(-Math.min(220,Math.max(-220,e.deltaY))*.0027)));cx+=(x-cw/2)*(1/z-1/nz)/base;cy+=(y-ch/2)*(1/z-1/nz)/base;z=nz;if(z===1){cx=-875;cy=-600}requestDraw()},{passive:false});
 $('canvas').onkeydown=e=>{if(['+','=','-'].includes(e.key))zoomAt(z*(e.key==='-'?.64:1.6));else if(e.key.startsWith('Arrow')){e.preventDefault();cx+=({ArrowLeft:-1,ArrowRight:1}[e.key]||0)*60/base/z;cy+=({ArrowUp:-1,ArrowDown:1}[e.key]||0)*60/base/z;draw()}};
 let y0=0;$('handle').onpointerdown=e=>{y0=e.clientY;e.currentTarget.setPointerCapture(e.pointerId)};$('handle').onpointerup=e=>{if(Math.abs(y0-e.clientY)>18){$('handle').dataset.swipe='yes';if(active){active='';update()}expand(y0>e.clientY);setTimeout(()=>delete $('handle').dataset.swipe,250)}}
}
function requestDraw(){if(lastPaint)return;lastPaint=requestAnimationFrame(()=>{lastPaint=0;draw()})}
function popup(head,body){
 let d=$('modal');d.innerHTML='<div class="dhead row"><h2 id="dtitle">'+head+'</h2>'+button('close','close',t('Close','閉じる'))+'</div><div class="dbody">'+body+'</div>';d.setAttribute('aria-labelledby','dtitle');if(!d.open)d.showModal();d.scrollTop=0
}
function openProfile(code){
 const w=wby(code),f=w.foreign_20261001,ct=C.filter(c=>c.ward_code===code).length;
 popup(wt(w)+' <small>'+(ja?w.ward_en:w.ward_ja)+'</small>', '<div class="row"><strong>'+ct+t(' sample listings','件掲載')+'</strong><button class="primary" data-ward="'+code+'">'+t('Explore churches','教会を見る')+'</button></div><h3>'+t('Resident register · 1 Jan 2026','住民基本台帳・2026年1月1日')+'</h3>'+facts([[t('Total residents','総人口'),stat(w,'res')],[t('Foreign residents','外国人人口'),n(w.register_20260101.foreign)+' ('+stat(w,'foreign')+')']])+
 '<h3>'+t('Weekday population · 2020 census','2020年国勢調査')+'</h3>'+facts([[t('Usual residents','常住人口'),n(w.census_2020.resident)],[t('Daytime population','昼間人口'),n(w.census_2020.daytime)],[t('Daytime / residents','昼夜間人口比'),stat(w,'day')]])+
 '<h3>'+t('Resident projections','常住人口の予測')+'</h3><p class="mini">'+t('March 2025 model using the 2020 census. Compare growth with the census baseline.','2020年国勢調査を基にした2025年3月公表の予測。増減率は2020年比です。')+'</p>'+facts(w.projections_202503.filter(p=>p.year>=2030).map(p=>[p.year,n(p.resident)+' ('+sign(p.resident/w.census_2020.resident-1)+')']))+
 '<h3>'+t('Foreign residents · 1 Oct 2026','外国人人口・2026年10月1日')+'</h3><p class="mini">'+t('Nationality or region does not establish language or faith.','国籍・地域から言語や信仰を推定することはできません。')+'</p>'+facts([[t('Total','総数'),n(f.all)],[t('Annual change','前年同月比'),(f.change>0?'+':'')+n(f.change)],...Object.entries(countries).slice(1).sort(([a],[b])=>f[b]-f[a]).map(([k,o])=>[o[ja?1:0],n(f[k])])])+'<div class="links">'+src('registry',t('Register','人口'))+src('forecast',t('Projections','予測'))+src('foreign',t('Nationality data','外国人人口'))+'</div>')
}
function filterModal(){popup(t('Worship filters','礼拝で絞り込み'),'<label class="field">'+t('Service language','礼拝言語')+'<select id="language">'+opt(lang,'',t('All languages','すべての言語'))+Object.entries(languages).map(([k,a])=>opt(lang,k,ja?a:k)).join('')+'</select></label><label class="check"><input type="checkbox" id="person" '+(inperson?'checked':'')+'>'+t('Only churches with listed in-person services','対面礼拝の情報がある教会のみ')+'</label><div class="note">'+t('Worship information covers 54 churches. A missing language means we have no matching schedule on file. Suspended services are excluded.','礼拝情報は54教会の掲載例です。該当なしは未確認を含みます。休止中の礼拝は除外しています。')+'</div><div class="row act"><button class="textlink" data-do="resetw">'+t('Reset','リセット')+'</button><button class="primary" data-do="apply">'+t('Apply filters','適用')+'</button></div>')}
function about(){
 popup(t('About ChurchMaps Tokyo','ChurchMaps 東京について'),
 '<div class="links">'+link('https://churchmaps.org/',t('All cities','都市一覧'))+link('https://churchmaps.org/research/#tokyo',t('Cite this map','引用方法'))+link('https://linktr.ee/freddylaw',t('Contact Freddy Law','制作者に連絡'))+'</div><p>'+t('Explore a working directory of 311 churches and mission stations in Tokyo’s 23 special wards. The directory was compiled on 13 December 2026. It includes 290 published addresses. The churches have not confirmed these directly.','東京23区の教会と伝道所311件を収録した試作版です。2026年12月13日に資料をまとめました。290件に公表住所があります。各教会への直接確認は行っていません。')+'</p>'+
 '<div class="note">'+t('Coverage varies by denomination. The largest source, the United Church of Christ in Japan, accounts for 195 listings. A low count here cannot establish a shortage of churches.','日本基督教団の掲載が195件を占め、教派別の網羅率には差があります。件数の少ない区が教会の少ない地域とは限りません。')+'</div>'+
 '<h3>'+t('Reading the map','地図の見方')+'</h3><p>'+t('Select a ward to explore listings, then zoom in to see neighbourhoods. Each point is a town or chōme reference point. Multiple churches can share one point. Verify venues directly before travel. English names are descriptive search labels.','区を選び、地図を拡大すると町丁目ごとの掲載情報を確認できます。ピンは町丁目の代表点で、複数の教会が重なることがあります。訪問前に会場をご確認ください。英語名は検索用の参考表記です。')+'</p>'+
 '<p>'+t('Selected service times cover 54 churches. Languages are shown where reported. Times are in Japan Standard Time. The Anglican directory dates to April 2022. Individual links show the sources checked.','礼拝時間は54教会の一部のみで、日本時間です。聖公会の一覧は2022年4月時点の資料です。各詳細の出典をご参照ください。')+'</p><div class="links">'+src('UCCJ','日本基督教団')+src('JBC','日本バプテスト連盟')+src('NSKK','日本聖公会')+src('Tokyo Archdiocese','カトリック東京大司教区')+src('JELC','日本福音ルーテル教会')+src('study',t('2025 study of 677 listings','677教会を対象にした2025年の研究'))+'</div>'+
 '<h3>'+t('Ward statistics','区別の統計')+'</h3><p>'+t('Darker shades indicate higher values among the 23 wards, grouped into five ranks. Statistics cover the whole ward regardless of directory filters. Daytime population accounts for work and study travel. The 2045 projections use the 2020 census as their baseline.','色の濃さは23区を値の順に5段階で示しています。統計は教会の絞り込みにかかわらず区全体が対象です。昼間人口は通勤・通学を考慮した数値です。2045年予測の基準は2020年国勢調査です。')+'</p><div class="links">'+src('registry',t('January register','1月の人口'))+src('foreign',t('October register','10月の外国人人口'))+src('forecast',t('Tokyo report 76','東京都・推計人口資料第76号'))+'</div>'+
 '<h3>'+t('Map credits and downloads','地図の出典とダウンロード')+'</h3><p class="mini">'+t('Roads, parks and water are simplified. Selected layers from hwcharlton/geo-data v1.3.0 were reprojected and filtered.','道路・公園・水域は簡略表示です。hwcharlton/geo-data v1.3.0の一部を抽出し、座標変換しました。')+' '+link('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors')+' · '+link('https://opendatacommons.org/licenses/odbl/1-0/','ODbL 1.0')+'</p><div class="links">'+src('context','geo-data')+link('context.json',t('Map data (ODbL)','背景地図データ (ODbL)'))+'</div><p class="mini">'+t('Ward boundaries adapted from MLIT N03 (2020) via JapanCityGeoJson. Location references matched to Geolonia’s Japanese Addresses based on MLIT data.','行政界は国土交通省の国土数値情報（行政区域、2020年）をJapanCityGeoJson経由で加工。町丁目の座標は国土交通省の位置参照情報を基にしたGeolonia住所データを照合。')+'</p><div class="links">'+src('boundaries','JapanCityGeoJson')+src('Geolonia','Geolonia')+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+'</div><div class="links"><a class="ext" href="tokyo.json" download="ChurchMaps-Tokyo.json">'+ic('download')+t('Research sample (JSON)','掲載データ (JSON)')+'</a><a class="ext" href="tokyo-site.zip" download="ChurchMaps-Tokyo-site.zip">'+ic('download')+t('Website files (ZIP)','サイト一式 (ZIP)')+'</a>'+link('https://github.com/Freddylaw17/freddylaw17.github.io/tree/main/tokyo',t('Source on GitHub','ソースコード'))+'</div>')
}
function fields(){return [[t('Ward','区名'),wt,String],[t('Residents 2026','人口 2026'),w=>w.register_20260101.all,n],[t('Foreign % 2026','外国人比率 2026'),metric().foreign[2],pct],[t('Day / resident 2020','昼夜比 2020'),metric().day[2],fmt],[t('2045 projection','2045年予測'),w=>w.projections_202503[4].resident,n],[t('2020–45 change','2020～45年増減'),metric().future[2],sign],[countries[country][ja?1:0]+t(' · Oct 2026','・2026年10月'),metric().nation[2],n]]}
function showCompare(){
 compare=true;setHeader();$('compare').hidden=false;let f=fields(),[id,dir]=sorting,key=f[id][1],arr=[...W].sort((a,b)=>dir*(id?key(a)-key(b):key(a).localeCompare(key(b))));
 $('compare').innerHTML='<div class="bound"><div class="row"><h1>'+t('Compare Tokyo’s 23 wards','東京23区を比較')+'</h1><button data-do="map" class="box">'+ic('map')+t('Map','地図')+'</button></div><p class="intro">'+t('Compare resident populations, daytime activity and projected change. Select a ward to see its full profile.','居住人口・昼間人口・将来の変化を比較できます。区名を選ぶと詳細が表示されます。')+'</p><div class="row comparetools"><label>'+t('Nationality or region','国籍・地域')+nationSelect('ccountry')+'</label>'+button('csvward','download',t('Download ward CSV','区別CSVを保存'))+'</div><div class="tablewrap"><table><thead><tr>'+f.map(([a],i)=>'<th aria-sort="'+(i===id?(dir>0?'ascending':'descending'):'none')+'"><button data-sort="'+i+'">'+a+ic(i===id?(dir>0?'up':'down'):'sort')+'</button></th>').join('')+'</tr></thead><tbody>'+arr.map(w=>'<tr><td><button data-profile="'+w.code+'">'+wt(w)+' <span class="small">'+(ja?w.ward_en:w.ward_ja)+'</span></button></td>'+f.slice(1).map(([,fun,pr])=>'<td>'+pr(fun(w))+'</td>').join('')+'</tr>').join('')+'</tbody></table></div><p class="foot">'+t('January 2026 register for residents and foreign share. Nationality counts are from October 2026. Daytime ratios and growth projections use the 2020 census.','人口と外国人比率は2026年1月、国籍別人口は同年10月時点。昼夜比と将来の増減予測は2020年国勢調査に基づきます。')+' <button data-do="about" class="textlink">'+t('Sources','出典')+'</button></p></div>';
 $('ccountry').onchange=e=>{country=e.target.value;sorting=[6,-1];showCompare();draw()}
}
function download(isW){
 let list=isW?[['ward_code','ward_en','ward_ja','residents_2026_01','foreign_2026_01','resident_2020','daytime_2020','projected_residents_2045',...Object.keys(countries).map(a=>'foreign_2026_10_'+a)],...W.map(w=>[w.code,w.ward_en,w.ward_ja,w.register_20260101.all,w.register_20260101.foreign,w.census_2020.resident,w.census_2020.daytime,w.projections_202503[4].resident,...Object.keys(countries).map(a=>w.foreign_20261001[a])])]:[['id','name_ja','english_search_label','ward','tradition','affiliation','published_address_ja','town_reference_only','lat_approx','lng_approx','source','review_date','geocoding_credit'],...filtered().map(c=>[c.id,c.name_ja,c.name_en,wt(wby(c.ward_code)),c.tradition,c.affiliation,c.address_ja||'',c.town,c.lat,c.lng,D.sources[c.source],D.review_date,'Geolonia Japanese Addresses / MLIT (CC BY 4.0) https://github.com/geolonia/japanese-addresses'])];
 let blob=new Blob(['\uFEFF'+list.map(row=>row.map(k=>'"'+String(k).replaceAll('"','""')+'"').join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}),a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='ChurchMaps-Tokyo-'+(isW?'wards':'sample')+'.csv';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
function hideLayers(){
 let pop=$('layers').querySelector('.popup');if(!pop)return;pop.hidden=true;$('layers').firstChild.setAttribute('aria-expanded','false')
}
function action(e){
 const b=e.target.closest('button');if(!b||!D)return;
 const {do:act,ward:target,church,profile,layer:l,sort,pile:ids,region}=b.dataset;
 if(act!=='layers')hideLayers();
 if(church){$('modal').close();openChurch(church);return}
 if(profile){openProfile(profile);return}
 if(region){if(layer!=='church')openProfile(region);else chooseWard(region);return}
 if(target!==undefined){$('modal').close();layer='church';controls();chooseWard(target);return}
 if(ids){pile(ids);return}
 if(sort!==undefined){let box=$('compare').querySelector('.tablewrap'),left=box.scrollLeft;sorting=[+sort,+sort===sorting[0]?-sorting[1]:+sort===0?1:-1];showCompare();$('compare').querySelector('.tablewrap').scrollLeft=left;return}
 if(l){layer=l;active='';if(l!=='church'){go(-875,-600,1);expand(false)}else moveForFilter();controls();update();return}
 switch(act){
 case 'home':clearAll(true);break;
 case 'map':compare=false;$('compare').hidden=true;setHeader();resize();break;
 case 'compare':showCompare();break;
 case 'about':about();break;
 case 'locale':ja=!ja;setHeader();setSearch();controls();update();if(compare)showCompare();break;
 case 'csv':download(false);break;case 'csvward':download(true);break;
 case 'filters':filterModal();break;
 case 'resetw':$('language').value='';$('person').checked=false;break;
 case 'apply':lang=$('language').value;inperson=$('person').checked;$('modal').close();setSearch();expand(true);moveForFilter();update(true);break;
 case 'clear':clearAll(false);break;
 case 'layers':{let popup=$('layers').querySelector('.popup');popup.hidden=!popup.hidden;b.setAttribute('aria-expanded',String(!popup.hidden));break}
 case 'plus':zoomAt(z*1.65);break;
 case 'minus':zoomAt(z/1.65);break;
 case 'fit':active='';expand(false);update();go(-875,-600,1);break;
 case 'close':$('modal').close();break;
 case 'back':active='';expand(true);update();moveForFilter();break;
 case 'toggle':if($('handle').dataset.swipe)return;if(active){active='';update();expand(false)}else expand(!$('aside').classList.contains('open'));break
 }
}
const file=async p=>{let res=await fetch(p);if(!res.ok)throw Error(p);return res.json()};
function pathOf(rings){return new Path2D(rings.map(r=>'M'+r.map(p=>p.join(' ')).join(' ')+'Z').join(''))}
async function start(){
 let [d,geo,outer]=await Promise.all(['tokyo.json','wards.json','surroundings.json'].map(file));
 D=d;W=D.wards;C=D.churches;S=D.services;
 W.forEach((w,i)=>{w.x=xpix(coords[i][0]);w.y=ypix(coords[i][1]);paths[w.code]=pathOf(geo[w.code])});
 ext=Object.values(outer).map(pathOf);
 C.forEach(c=>{c.x=xpix(c.lng);c.y=ypix(c.lat);let w=wby(c.ward_code);c.search=normalize([c.name_en,c.name_ja,c.neighbourhood_ja,c.town,c.address_ja,c.tradition,trad(c.tradition),w.ward_en,w.ward_ja,c.affiliation,...groups[c.affiliation].slice(0,2),c.postcode,c.listed_access,c.id==='O001'?'Nikolai Do ニコライ堂':c.id==='C001'?'Kojimachi 麹町 聖イグナチオ':c.id==='P002'?'Korean':c.id==='P003'?'Okubo':''].join('|'))});
 const featured=['C001','I001','L008','P002','U128','O001','I002','C026','C045','P003','P001','C004','C003','C002','O002'];
 const rank=c=>featured.includes(c.id)?featured.indexOf(c.id):100;
 C.sort((a,b)=>rank(a)-rank(b)||a.name_en.localeCompare(b.name_en));
 setHeader();controls();setSearch();resize();update();$('busy').hidden=true;
 document.addEventListener('click',action);document.addEventListener('pointerdown',e=>{if(!e.target.closest('#layers'))hideLayers()});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!$('modal').open){hideLayers();if(active){active='';update();moveForFilter()}else expand(false)}});
 $('modal').addEventListener('click',e=>{if(e.target===$('modal')){let r=e.target.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)e.target.close()}});
 $('list').onmouseover=e=>{let id=e.target.closest('[data-church]')?.dataset.church;let k=id?cby(id).ward_code:'';if(k!==hover&&!mobile()){hover=k;requestDraw()}};
 $('list').onmouseleave=()=>{hover='';requestDraw()};
 gestures();new ResizeObserver(resize).observe($('map'));
 if(location.hash==='#v=table')showCompare();
 if(location.hash==='#v=about')about();
 if(location.hash.startsWith('#church=')&&cby(location.hash.slice(8)))openChurch(location.hash.slice(8));
 let context=await file('context.json');for(let key of ['main','secondary','water','parks'])os[key]=new Path2D(context[key]);draw()
}
start().catch(e=>{console.error(e);$('busy').hidden=false;$('busy').innerHTML='<button class="box" onclick="location.reload()">Reload map · 再読み込み</button>'})
