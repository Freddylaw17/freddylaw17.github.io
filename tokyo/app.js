'use strict';
const $=id=>document.getElementById(id), mobile=()=>matchMedia('(max-width:820px)').matches;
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
let wcol=true,ja=false, layer='res',query='',ward='',aff='',lang='',inperson=false,active='',profile='',scope='',kind='',address=false,country='all',
    D,W,C,S,geo,paths={},ctx,os={},cw=0,ch=0,base=1,z=1,cx=-875,cy=0,hover='',anim=0;
let mode='map',panel='c',folded=false,points=false,legend=!mobile(),labels=true,roads=false,parks=false,water=true,palette='heat',
    band=-1,table='wards',wardSort=[1,-1],churchSort=[0,1],rows=[],focusChurch='',mapDirty=true,limit=40,showMore=false;
Object.assign(shapes,{table:'M3 5h18v14H3zM3 10h18M3 15h18M9 5v14',eye:'M2 12S5 5 12 5 22 12 22 12 19 19 12 19 2 12 2 12 M15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0',off:'M3 3l18 18M9 5q9-1 13 7l-3 4M6 7l-4 5q6 10 15 5M10 10q-2 5 4 4',copy:'M10 14a5 5 0 0 0 7 0l3-3a5 5 0 1 0-7-7l-2 2M14 10a5 5 0 0 0-7 0l-3 3a5 5 0 1 0 7 7l2-2'});
const servicesByChurch=new Map();
const t=(a,b)=>ja?b:a, title=c=>ja?c.name_ja:c.name_en,other=c=>ja?c.name_en:c.name_ja,wt=w=>ja?w.ward_ja:w.ward_en,wb=w=>ja?w.ward_ja:w.ward_en+' '+w.ward_ja,wh=w=>ja?w.ward_ja:w.ward_en+' <span class="jn" lang="ja">'+w.ward_ja+'</span>',wby=k=>W.find(w=>w.code===k),cby=id=>C.find(c=>c.id===id),serv=c=>servicesByChurch.get(c.id);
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
 'Japan Alliance Christ Church':['Domei','日本同盟基督教団','#1c776e','#e4f3ee'],
 'Church of Christ in Japan':['Church of Christ in Japan','日本キリスト教会','#1c776e','#e4f3ee'],
 'Japan Holiness Church':['Holiness','日本ホーリネス教団','#1c776e','#e4f3ee'],
 'Church of the Nazarene':['Nazarene','日本ナザレン教団','#1c776e','#e4f3ee'],
 'Presbyterian Church in Japan':['Presbyterian','日本長老教会','#1c776e','#e4f3ee'],
 'Reformed Church in Japan':['Reformed','日本キリスト改革派教会','#1c776e','#e4f3ee'],
 'Japan Assemblies of God':['Assemblies of God','日本アッセンブリーズ・オブ・ゴッド教団','#1c776e','#e4f3ee'],
 'Japan Lutheran Church':['Lutheran · JLC','日本ルーテル教団','#375690','#e7edf9'],
 'Independent':['Independent','単立','#434657','#ececf1'],
 'Other Protestant bodies':['Other bodies','その他の教団','#434657','#ececf1'],
 'Unconfirmed':['Protestant','プロテスタント','#1c776e','#e4f3ee']};
const abbr=c=>groups[c.affiliation][ja?1:0],trad=k=>ja?({Protestant:'プロテスタント',Catholic:'カトリック',Orthodox:'正教会'})[k]:k;
const countries={all:['All nationalities','外国人総数'],CN:['China','中国'],KR:['South Korea','韓国'],NP:['Nepal','ネパール'],VN:['Vietnam','ベトナム'],MM:['Myanmar','ミャンマー'],PH:['Philippines','フィリピン'],TW:['Taiwan','台湾'],US:['United States','米国'],IN:['India','インド'],ID:['Indonesia','インドネシア'],other:['Other','その他']};
const languages={Japanese:'日本語',English:'英語',Chinese:'中国語',Korean:'韓国語',Taiwanese:'台湾語',Indonesian:'インドネシア語',Portuguese:'ポルトガル語',Spanish:'スペイン語',Vietnamese:'ベトナム語',Polish:'ポーランド語',Tagalog:'タガログ語'};
const recurr={'1st Wednesday':'第1水曜','Every Wednesday':'毎週水曜','Every Friday':'毎週金曜','Monday to Friday':'月〜金曜','3rd Sunday':'第3日曜','4th Sunday':'第4日曜','Every Saturday':'毎週土曜','Every Sunday':'毎週日曜','2nd, 3rd, 4th Sundays':'第2・3・4日曜','2nd Sunday':'第2日曜',Sunday:'日曜','2nd Saturday':'第2土曜','1st Sunday':'第1日曜','2nd, 4th Sundays':'第2・4日曜','Most Sundays':'通常の日曜','Excludes 3rd Sunday':'第3日曜を除く'};
const serviceNotes={B058:['9時の礼拝は新大久保チャペル2階です。11時の礼拝は別会場です。教会の案内で場所をご確認ください。'],U118:['入口は教会にご確認ください。'],A017:['第1日曜には8:30の聖餐式もあります。'],A019:['8:00の聖餐式は第2・3・5日曜です。'],C020:['','第2・第4日曜の10:30のミサには手話通訳があります。'],'U128':['台湾語の表記は教区資料によります。','中国語の種類は未確認です。','台湾語礼拝との重複を要確認。'],'P001':['日本語ページは13:30、英語ページは14:30と記載。','中国語の種類は未確認です。'],'P002':['通訳なし。','日本語の同時通訳あり。','暫定休止中。'],'P003':['オンラインのみ。','大久保会堂。他の土曜は場所が変わる場合があります。'],'C001':['手話あり。','','','マリア聖堂。','','マリア聖堂。','マリア聖堂。'],'C004':['イエズス会中国センター。復活祭・聖霊降臨祭は正午から。'],'O001':['聖体礼儀。使用言語は未確認です。'],'O002':['第2日曜は代式祈祷。教会にご確認ください。']};
const opt=(v,k,label)=>'<option value="'+esc(k)+'" '+(k===v?'selected':'')+'>'+esc(label)+'</option>';
const link=(url,label)=>'<a class="ext" href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">'+esc(label)+ic('link')+'</a>',src=(k,label=k)=>link(D.sources[k],label);
const nameLang=k=>k?k.split(' / ').map(l=>ja?languages[l]:l).join(' / '):t('Language unconfirmed','言語未確認');
const metric=()=>({res:[t('Resident population','常住人口'),'people',w=>w.register_20260101.all,n,t('Registered residents · Jan 2026','住民基本台帳人口・2026年1月')],single:[t('One-person households','単身世帯の割合'),'people',w=>w.households_2020.single/w.households_2020.general,pct,t('Share of general households · 2020 census','一般世帯に占める割合・2020年国勢調査')],foreign:[t('Foreign resident share','外国人比率'),'globe',w=>w.register_20260101.foreign/w.register_20260101.all,pct,t('Share of residents · Jan 2026','外国人住民の割合・2026年1月')],day:[t('Daytime population ratio','昼夜間人口比率'),'sun',w=>w.census_2020.daytime/w.census_2020.resident,fmt,t('Daytime / resident population · 2020','昼間人口 ÷ 常住人口・2020年')],future:[t('Projected growth to 2045','2045年までの人口増減予測'),'chart',w=>w.projections_202503[4].resident/w.census_2020.resident-1,sign,t('Projected resident change · 2020–45','常住人口の増減予測・2020～45年')],nation:[t('Nationality or region','国籍・地域'),'people',w=>w.foreign_20261001[country],n,t('Registered residents · Oct 2026','外国人住民・2026年10月')]}),stat=(w,key)=>{let m=metric()[key];return m[3](m[2](w))};
const normalize=s=>s.normalize('NFKC').normalize('NFD').replace(/[\u0300-\u036f]/g,'').normalize('NFC').toLowerCase().replace(/[\s\-’'.]/g,'');
const facts=arr=>'<dl class="facts">'+arr.map(([a,b])=>'<div><dt>'+a+'</dt><dd>'+b+'</dd></div>').join('')+'</dl>';
const file=async p=>{let res=await fetch(p);if(!res.ok)throw Error(p);return res.json()};
function pathOf(rings){return new Path2D(rings.map(r=>'M'+r.map(p=>p.join(' ')).join(' ')+'Z').join(''))}
function fields(){return [[t('Ward','区名'),wt,String],[t('Residents 2026','人口 2026'),w=>w.register_20260101.all,n],[t('Foreign % 2026','外国人比率 2026'),metric().foreign[2],pct],[t('Day / resident 2020','昼夜比 2020'),metric().day[2],fmt],[t('2045 projection','2045年予測'),w=>w.projections_202503[4].resident,n],[t('2020–45 change','2020～45年増減'),metric().future[2],sign],[countries[country][ja?1:0]+t(' · Oct 2026','・2026年10月'),metric().nation[2],n],[t('One-person % 2020','単身世帯率 2020'),metric().single[2],pct]]}

const shades={heat:['#ffffcc','#fed976','#feb24c','#fd8d3c','#fc4e2a','#e31a1c','#bd0026','#800026'],teal:['#e9f6f1','#cfeae1','#a8dace','#79c3b9','#4eaaa3','#258787','#12646b','#053e4d'],mono:['#f4f4f6','#dedee4','#c3c4ce','#a6a7b6','#848597','#606173','#3f4154','#232537']};
const pincolor=c=>({'UCCJ':'#3b2a8c','Catholic':'#c2448a','Japan Baptist Convention':'#0f7c86','Anglican (NSKK)':'#2f6fd1','Japan Evangelical Lutheran Church':'#2e8b3d','Orthodox':'#995a0a'})[c.affiliation]||'#434657';
const byName=(a,b)=>a.localeCompare(b,ja?'ja':'en'), any=()=>t('Any','すべて'), optionList=(val,pairs)=>pairs.map(([k,v])=>opt(val,k,v)).join('');
const select=(id,label,value,pairs)=>`<label class="field">${label}<select id="${id}">${optionList(value,pairs)}</select></label>`;
const check=(id,label,on)=>`<label class="check"><input id="${id}" type="checkbox" ${on?'checked':''}>${label}</label>`;
const btn=(act,label,cls='',other='')=>`<button type="button" data-act="${act}" class="${cls}" ${other}>${label}</button>`;
const iconbtn=(act,shape,label,cl='')=>btn(act,ic(shape),cl,`aria-label="${label}" title="${label}"`);
const nationField=(id='country')=>select(id,t('Nationality or region','国籍・地域'),country,Object.entries(countries).map(([k,a])=>[k,a[ja?1:0]]));
const layers=()=>Object.entries(metric()).map(([k,v])=>[k,v[0]]);
const layersOff=()=>[['off',t('No ward colours (plain map)','色分けなし（白地図）')],...layers()];
const median=k=>{const v=W.map(w=>metric()[k][2](w)).filter(x=>x!=null&&isFinite(x)).sort((a,b)=>a-b);return v.length?(v.length%2?v[(v.length-1)/2]:(v[v.length/2-1]+v[v.length/2])/2):null};
const langList=c=>[...new Set(serv(c).filter(x=>x.status!=='Suspended'&&x.language).flatMap(x=>x.language.split(' / ')))].map(nameLang).join(', ');
const countText=k=>ja?`${k}件`:`${n(k)} ${k===1?'listing':'listings'}`;
const typed=c=>ja?({'Church':'教会','Mission station':'伝道所','Cathedral':'大聖堂','Chapel':'礼拝堂'})[c.listing]:c.listing;
const pg=p=>(ja?'ja/':'')+p;
const nServ=()=>C.filter(c=>serv(c).length).length,nAddr=()=>C.filter(c=>c.address_ja).length,nAff=k=>C.filter(c=>c.affiliation===k).length,nReg=()=>C.filter(c=>c.source==='legal').length;
const coverage=()=>t('Pins mark neighbourhoods. Coverage varies by denomination.','ピンは町丁目の代表点です。掲載範囲は教派により異なります。');
function header(){
 document.documentElement.lang=ja?'ja':'en';
 if(ja){document.title='東京23区のキリスト教会マップと地域データ｜ChurchMaps';const cl=document.querySelector('link[rel=canonical]');if(cl)cl.href='https://churchmaps.org/tokyo/?lang=ja';const md=document.querySelector('meta[name=description]');if(md)md.content='東京23区のキリスト教会'+C.length+'件の掲載、礼拝言語、人口・外国人住民・昼間人口などの地域データを地図で確認できます。全数調査ではありません。'}
 $('head').innerHTML=`<div class="brand"><a class="cm-home" href="/" aria-label="${t('ChurchMaps home','ChurchMaps ホーム')}"><svg class="cm-mark" aria-hidden="true" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 78" fill="currentColor"><path fill-rule="evenodd" d="M0 1L22 11L22 78L0 68ZM25 11L50 0L75 11L75 78L50 68L25 78ZM78 11L100 1L100 68L78 78ZM45 13L55 13L55 27L70 27L70 37L55 37L55 64L45 64L45 37L30 37L30 27L45 27Z"/></svg></a><h1>${t('Tokyo Churches and <em>Tokyo Data</em>','東京23区の教会と<em>地域データ</em>')}</h1><div class="by">${t('Made by','制作')} <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · <a href="https://docs.google.com/forms/d/e/1FAIpQLSdaLDKCJtkuvz92Xxd69RItHqAGXkJtExk556lm7zQhsX7q_A/viewform" target="_blank" rel="noopener">${t('Report a correction','修正を報告')}</a> · <button data-act="locale" lang="${ja?'en':'ja'}">${t('日本語','English')}</button></div></div>
 <nav class="views" aria-label="${t('View','表示切替')}">${[['map','map',t('Map','地図')],['find','chart',t('Findings','分析')],['table','table',t('Compare<span> table</span>','比較')],['about','info',t('Method<span> and sources</span>','出典')]].map(([v,i,s])=>btn('page',ic(i)+s,'',`data-v="${v}" aria-pressed="${mode===v}"`)).join('')}</nav>${btn('share',ic('copy')+'<span>'+t('Copy link','リンクをコピー')+'</span>','share',`aria-label="${t('Copy link','リンクをコピー')}"`)}`;
 $('tabs').innerHTML=[['c',t('Churches','教会')],['w',t('Areas','地域')],['x',t('Layers','レイヤー')]].map(([k,a])=>btn('panel',a,'',`data-panel="${k}" aria-pressed="${panel===k}"`)).join('');
 $('tabs').ariaLabel=t('Side panel','表示設定');$('workspace').ariaLabel=t('Interactive map','地図');
 $('canvas').ariaLabel=t('Tokyo wards. Use arrows to pan, plus or minus to zoom. All wards are also listed in Areas.','東京23区。矢印で移動、プラス・マイナスでズーム。地域タブで各区を選べます。');
 const ph=t('Church or place','教会名・地名で検索');
 $('search').innerHTML=ic('search')+`<input autocomplete="off" type="search" id="query" role="combobox" aria-autocomplete="list" aria-label="${ph}" placeholder="${ph}" value="${esc(query)}" aria-controls="suggest" aria-expanded="false">`;
}
const hasFilter=()=>!!(query||ward||aff||lang||inperson||address||scope||kind);
const churchFilters=()=>({q:normalize(query),ward,aff,scope,kind,address,lang,inperson});
function matchesChurch(c,f){
 return (!f.q||c.search.includes(f.q)) &&
  (!f.ward||f.ward===c.ward_code) &&
  (!f.aff||f.aff===c.affiliation||f.aff===c.tradition) &&
  (!f.scope||serv(c).length>0) &&
  (!f.kind||f.kind===c.listing) &&
  (!f.address||!!c.address_ja) &&
  (!(f.lang||f.inperson)||serv(c).some(s=>s.status!=='Suspended'&&
   (!f.lang||s.language?.split(' / ').includes(f.lang))&&(!f.inperson||s.mode==='On site')));
}
// Each option replaces just its own filter. A listing with several services still counts once.
function optionCount(filters,key,value){
 const next={...filters,[key]:value};
 return C.reduce((total,c)=>total+Number(matchesChurch(c,next)),0);
}
function filterRows(){
 const filters=churchFilters();
 rows=C.filter(c=>matchesChurch(c,filters));
 let [col,dir]=churchSort,f=[title,c=>wt(wby(c.ward_code)),abbr,langList,c=>c.address_ja||'',c=>serv(c).length][col];
 rows.sort((a,b)=>dir*(col===5?f(a)-f(b):byName(f(a),f(b)))||byName(title(a),title(b)));
}
function resetFilters(){ward=aff=lang=query=scope=kind='';inperson=address=false;if($('query'))$('query').value='';limit=40}
function renderPanel(){
 let html='';
 if(mode==='table'&&table==='wards'){
 html='<h2>'+t('Ward comparisons','区別の比較')+'</h2><p>'+t('Compare all 23 wards. Select a column to sort, then choose a row to see the ward on the map.','23区を比較できます。列名を選んで並べ替え、行を選んで地図に表示します。')+'</p>'+btn('page',t('Back to map','地図に戻る'),'outline','data-v="map"');
 }else if(panel==='c'){
 const filters=churchFilters();
 const count=(key,value)=>'('+n(optionCount(filters,key,value))+')';
 const counted=(key,pairs,addAny=true)=>(addAny?[['',any()],...pairs]:pairs).map(([v,label])=>[v,label+' '+count(key,v)]);
 const dropdown=(key,label,pairs)=>select(key,label,filters[key],counted(key,pairs));
 const af=['Protestant','Catholic','Orthodox'].map(k=>[k,trad(k)]);
 const den=Object.keys(groups).filter(k=>!['Catholic','Orthodox'].includes(k)).map(k=>[k,k==='Unconfirmed'?t('Unconfirmed group','所属未確認'):ja?groups[k][1]:k==='Japan Evangelical Lutheran Church'?'Lutheran · JELC':k]);
 html=`<div class="caption"><span>${t('Church directory · '+C.length+' listings','教会・伝道所 '+C.length+' 件')}</span>${btn('index',ic('info')+t('About this index','収録範囲'),'plain idx')}${hasFilter()?btn('clear',t('Reset','リセット'),'plain'):''}</div>
 <div class="seg">${btn('scope',t('All churches','全教会')+' <b>'+count('scope','')+'</b>','',`data-s="" aria-pressed="${!scope}"`)}${btn('scope',t('Service times','礼拝時間あり')+' <b>'+count('scope','services')+'</b>','',`data-s="services" aria-pressed="${!!scope}"`)}</div>
 <div class="grid">
 <label class="field denomination">${t('Denomination','教派')}<select id="aff">${optionList(aff,counted('aff',af))}<optgroup label="${t('Protestant groups','プロテスタントの教団')}">${optionList(aff,counted('aff',den,false))}</optgroup></select></label>
 ${dropdown('ward',t('Ward','区'),W.map(w=>[w.code,wb(w)]).sort((a,b)=>byName(a[1],b[1])))}
 ${dropdown('lang',t('Language','礼拝言語'),Object.keys(languages).map(l=>[l,nameLang(l)]).sort((a,b)=>byName(a[1],b[1])))}</div>
 <details id="more" ${showMore?'open':''}><summary>${t('More filters and map colours','条件の追加と地図の色')}</summary>
 ${dropdown('kind',t('Listing type','施設の種類'),['Church','Mission station','Cathedral','Chapel'].map(x=>[x,typed({listing:x})]))}
 ${check('address',t('Published street address','住所掲載あり')+' '+count('address',true),address)}${check('inperson',t('Listed in-person worship','対面礼拝の情報あり')+' '+count('inperson',true),inperson)}
 ${select('metric',t('Colour wards by','区の色分け'),wcol?layer:'off',layersOff())}${wcol&&layer==='nation'?nationField():''}
 <p class="hint">${t(nServ()+' listings have service records. Unconfirmed languages and formats are excluded from the corresponding filters.',nServ()+'件に礼拝情報があります。言語や形式が未確認の場合、該当の絞り込みには含まれません。')}</p></details>`;
 }else if(panel==='w'){
 html=`<h2>${t('Ward colours and figures','区別の色と統計')}</h2><p>${t('Select a measure to colour all 23 wards. Choose a ward below to see its profile.','統計項目を選んで23区を色分けし、各区の詳細を確認できます。')}</p>
 ${select('metric',t('Colour the 23 wards by','23区を色分け'),wcol?layer:'off',layersOff())}${wcol&&layer==='nation'?nationField():''}
 ${select('palette',t('Colour scale','配色'),palette,[['heat',t('Pale yellow to dark red','薄い黄から濃い赤')],['teal',t('Light to dark teal','青緑の濃淡')],['mono',t('Greyscale','グレースケール')]])}
 <p class="hint">${wcol?metric()[layer][4]+' · ':''}${t('All wards, independent of church filters.','教会の絞り込みにかかわらず全区を表示。')}</p>${btn('table',t('Compare all wards','全区を比較'),'outline')}`;
 }else{
 html=`<h2>${t('Map layers','地図レイヤー')}</h2><p>${t('Show neighbourhood points, labels and local geography.','町丁目の代表点や区名、地形を選べます。')}</p>`+
 select('basemap',t('Base map','背景地図'),roads&&parks?'detail':!roads&&!parks?'plain':'custom',[['plain',t('Plain','シンプル')],['detail',t('Streets and parks','道路と公園')],...((roads!==parks)?[['custom',t('Custom','カスタム')]]:[])])+
 `<h3>${t('Churches','教会')}</h3>${check('points',t('Show church points','教会を表示'),points)}<p class="hint">${coverage()}</p>`+
 [...new Set(rows.map(pincolor))].map(k=>`<div class="linekey"><i style="--col:${k}"></i>${k==='#434657'?t('Other groups','その他'):abbr(rows.find(c=>pincolor(c)===k))}</div>`).join('')+
 `<h3>${t('Map detail','地図の詳細')}</h3>`+check('labels',t('Ward names','区名'),labels)+check('roads',t('Main roads','主要道路'),roads)+check('parks',t('Parks','公園'),parks)+check('water',t('Waterways','河川'),water)+btn('resetmap',t('Reset map layers','レイヤーをリセット'),'outline');
 }
 $('filters').innerHTML=html;
 if($('more'))$('more').ontoggle=()=>{if($('more'))showMore=$('more').open};
}
function churchCard(c,i){
 const count=serv(c).length;
 return `<button class="entry ${active===c.id?'selected':''}" data-church="${c.id}" style="--col:${pincolor(c)}"><span class="no">${i+1}</span><i></i><span class="label"><strong>${esc(title(c))}</strong><small>${esc(other(c))}</small><small>${esc(abbr(c))} · ${wh(wby(c.ward_code))}</small></span>${count?`<span class="score">${count}<small>${t(count===1?'service':'services','礼拝')}</small></span>`:''}</button>`;
}
function renderList(){
 if(panel==='x'||mode==='table'){$('results').innerHTML='';return}
 if(panel==='w'){
 let m=metric()[layer];
 $('results').innerHTML=`<div class="listtitle">${m[0]}</div>`+[...W].sort((a,b)=>m[2](b)-m[2](a)).map((w,i)=>`<button class="wardrow" data-profile="${w.code}"><small>${i+1}</small><i style="--col:${fillFor(w)}"></i><strong>${wh(w)}</strong><span>${stat(w,layer)}</span></button>`).join('');return
 }
 const sort=churchSort[0];
 $('results').innerHTML=`<div class="listtop"><div class="caption" aria-live="polite">${hasFilter()?countText(rows.length):t('All '+n(rows.length)+' listings','全'+n(rows.length)+'件')}${hasFilter()?btn('clear',t('Clear filters','条件を解除'),'plain'):''}</div>
 <p class="hint">${coverage()} ${t('Numbers show service records.','右の数字は掲載した礼拝の数です。')}</p>
 <div class="actions"><select id="order" aria-label="${t('Sort','並べ替え')}">${optionList(String(sort),['Name','Ward','Group','Language','Address','Services'].map((s,i)=>[String(i),t('Sort by '+s.toLowerCase(),['教会名順','区名順','教派順','言語順','住所順','礼拝数順'][i])]))}</select>${exportButtons()}</div></div>
 ${rows.length?rows.slice(0,limit).map(churchCard).join(''):`<div class="padded">${t('No matches in this sample. Try fewer filters.','条件に合う掲載はありません。条件を減らしてください。')}</div>`}
 ${limit<rows.length?btn('moreRows',t('Show more','さらに表示'),'moreRows'):''}`;
}
function exportButtons(){let off=(mode!=='table'||table==='churches')&&!rows.length?'disabled':'';return btn('copylist',t('Copy list','リストをコピー'),'outline',off)+btn('csv','CSV','outline',off)}
function suggest(){
 const q=normalize(query),found=q?W.filter(w=>normalize(w.ward_en+' '+w.ward_ja).includes(q)):[];
 $('suggest').hidden=!q;$('query').setAttribute('aria-expanded',String(!!q));
 $('suggest').innerHTML=found.slice(0,3).map(w=>`<button data-profile="${w.code}">${ic('map')}${wh(w)} · ${t('Ward profile','区の詳細')}</button>`).join('')+rows.slice(0,5).map(c=>`<button data-church="${c.id}">${ic('pin')}<span>${esc(title(c))}<small>${wh(wby(c.ward_code))} · ${abbr(c)}</small></span></button>`).join('')+btn('match',t('View '+countText(rows.length),rows.length+'件を表示'),'plain')
}
function hideSuggest(){$('suggest').hidden=true;$('query')?.setAttribute('aria-expanded','false')}


let boundaries=[],bins=new Map(),markers=[],hot='',pixel=1,originX=0,originY=0,scale=1,sea,land,hideHint=false;
function classify(){
 let value=metric()[layer][2],sorted=W.slice().sort((a,b)=>value(a)-value(b));
 boundaries=Array.from({length:8},()=>[]);
 sorted.forEach((w,i)=>{let idx=Math.floor(sorted.findIndex(x=>value(x)===value(w))*8/sorted.length);bins.set(w.code,idx);boundaries[idx].push(value(w))})
}
const fillFor=w=>wcol?shades[palette][bins.get(w.code)]:'#f1efe9';
const layerTitle=()=>layer==='nation'?t('Foreign residents · ','外国人人口・')+countries[country][ja?1:0]:metric()[layer][0];
function legendControls(){
 classify();
 const m=metric()[layer],f=m[3],cols=shades[palette];
 $('legend').hidden=!legend;
 let label=i=>boundaries[i].length?f(boundaries[i][0])+' – '+f(boundaries[i].at(-1)):'';
 const scopeNote=hasFilter()?`<p class="scope" role="note">${t('Ward colours come from public data and are not affected by your filters. Filters change the list and the pins only.','区の色は公的統計によるもので、絞り込みの影響を受けません。絞り込みで変わるのはリストとピンだけです。')}</p>`:'';
 if(!wcol)$('legend').innerHTML=`<div class="row"><strong>${t('No ward colours','色分けなし')}</strong>${btn('change',t('Choose','選ぶ'),'outline')}</div><small>${t('Church pins on a plain map. Choose a measure to colour the 23 wards.','白地図に教会のピンを表示。統計を選ぶと23区を色分けします。')}</small>`;
 else $('legend').innerHTML=`<div class="row"><strong>${layerTitle()}</strong><span class="hb">${btn('change',t('Change','変更'),'outline')}${btn('wcoloff','×','wmoff',`aria-label="${t('Turn off ward colours','色分けをやめる')}" title="${t('Turn off ward colours','色分けをやめる')}"`)}</span></div><small>${m[4]}</small>
 <p>${band===-1?t('Darker wards have higher values.','色が濃いほど値が大きくなります。'):label(band)+' · '+t('Tap again to clear','再選択で解除')}</p>
 <div class="ramp">${cols.map((c,i)=>btn('shade','','',`style="background:${c}" data-band="${i}" aria-pressed="${i===band}" title="${label(i)}" aria-label="${label(i)}" ${boundaries[i].length?'':'disabled'}`)).join('')}</div>
 <div class="ends"><span>${t('Lowest','最小')} · ${f(boundaries[0][0])}</span><span>${f(boundaries.flat().at(-1))} · ${t('Highest','最大')}</span></div>
 <small>${t('Select a colour to highlight wards; select it again to clear.','色を選んで区を強調表示。もう一度選ぶと解除。')} ${btn('method',t('Method','出典'),'plain')}</small>${scopeNote}`;
 $('bar').innerHTML=btn('legend',t(legend?'Hide legend':'Show legend',legend?'凡例を隠す':'凡例を表示')+ic(legend?'down':'up'),'pill',`aria-expanded="${legend}"`)+btn('points',ic(points?'eye':'off')+t(points?'Hide churches':'Show churches',points?'教会を隠す':'教会を表示'),'pill',`aria-pressed="${points}"`)+btn('export',ic('download')+'<span>'+t('Export image','画像を保存')+'</span>','pill save',`aria-label="${t('Export image','画像を保存')}" title="${t('Export image','画像を保存')}"`);
 $('pinHint').hidden=points||hideHint||!!(active||profile)||!rows.length||z>=1.75;
 $('pinHint').innerHTML=`<span>${t('Zoom in to see church points','拡大して教会を表示')}</span>`+btn('points',t('Show them now','今すぐ表示'),'primary');
 $('controls').innerHTML=iconbtn('fit','fit',t('Fit all wards','全区を表示'))+iconbtn('plus','plus',t('Zoom in','拡大'))+iconbtn('minus','minus',t('Zoom out','縮小'));
 $('fold').innerHTML=ic(folded?'right':'back')+t(folded?'Show panel':'Hide panel',folded?'パネルを表示':'パネルを隠す');
 $('fold').setAttribute('aria-expanded',String(!folded));
 $('credits').innerHTML=btn('method',roads||parks||water?'© OpenStreetMap · MLIT · Geolonia':'MLIT · Geolonia');
}
function mapSize(){
 let width=$('map').clientWidth,height=$('map').clientHeight;if(!width||!height)return;
 cw=width;ch=height;pixel=Math.min(2,devicePixelRatio||1);
 let el=$('canvas');el.width=Math.round(cw*pixel);el.height=Math.round(ch*pixel);ctx=el.getContext('2d');
 draw()
}
function layout(){
 let small=mobile(),dock=!!(active||profile),right=dock&&!small?Math.min(444,Math.max(cw*.56,0)):0;
 let width=cw-right,top=small?49:54,bottom=small?24:58;
 if(small&&!dock&&cw<580)width-=40;
 if(dock&&small){top=13;bottom=ch*.51}
 let height=ch-bottom-top, reserve=!small&&!dock&&legend?Math.min(84,Math.max(0,(width-700)*.32)):0;
 originX=(width+reserve)/2;originY=top+height/2;
 base=Math.max(.003,Math.min((width-reserve-(small?24:82))/32400,height/32400));scale=base*z;
}
const screen=(x,y)=>[originX+(x-cx)*scale,originY+(y-cy)*scale];
const world=(x,y)=>[cx+(x-originX)/scale,cy+(y-originY)/scale];
const clamp=(n,a,b)=>Math.min(b,Math.max(a,n));
function draw(){
 if(!ctx||!W||mode!=='map')return;
 layout();const m=$('canvas'),g=ctx,s=scale;
 g.setTransform(pixel,0,0,pixel,0,0);g.fillStyle='#c9d6e6';g.fillRect(0,0,cw,ch);
 g.save();g.translate(originX,originY);g.scale(s,s);g.translate(-cx,-cy);
 g.lineJoin='round';g.lineCap='round';
 const fill=(p,col)=>{if(!p)return;g.fillStyle=col;g.fill(p,'evenodd')};
 const stroke=(p,col,v)=>{if(!p)return;g.strokeStyle=col;g.lineWidth=v/s;g.stroke(p)};
 if((roads||parks)&&!ctxState)loadContext();
 if(roads||parks){for(let p of land){fill(p,'#e1e6ed');stroke(p,'#c3c8d4',.8)}}
 for(const w of W){
   let p=paths[w.code],dim=band!==-1&&bins.get(w.code)!==band;
   fill(p,dim?'#e2e6ef':fillFor(w));
   if(w.code===hover)fill(p,'#ffffff47');
   if(w.code===ward||profile===w.code)fill(p,'#ffffff2c')
 }
 if(parks)fill(os.parks,'#9ecb9ab5');
 if(roads){stroke(os.secondary,'#ffffff78',.6);stroke(os.main,'#9d887088',1.85);stroke(os.main,'#ffffffdc',1.28)}
 if(water&&(z>1.5||roads||parks))fill(os.water,'#c9d6e6');
 for(const w of W){stroke(paths[w.code],'#5b536933',2);stroke(paths[w.code],'#ffffffdd',.83)}
 for(const code of [ward,profile,hover])if(paths[code])stroke(paths[code],'#30226c',2.15);
 g.restore();
 markers=[];
 if(points||active){
  let members=active&& !rows.some(c=>c.id===active)?rows.concat(cby(active)):rows;
  for(let c of members){
   let [x,y]=screen(c.x,c.y);if(x<-10||y<-10||x>cw+10||y>ch+10)continue;
   markers.push({c,x,y});
   let big=c.id===active||c.id===hot;
   g.beginPath();g.arc(x,y,big?6.5:clamp(s*145+1.55,2.6,5),0,Math.PI*2);
   g.fillStyle=pincolor(c);g.fill();g.strokeStyle='#fff';g.lineWidth=big?2:1;g.stroke()
  }
 }
 if(labels&&(!mobile()||z>1.4||cw>520)){
  g.fillStyle='#25273b';g.strokeStyle='#ffffffdf';g.lineWidth=3;g.lineJoin='round';g.font='600 '+(mobile()?12:13)+'px "DM Sans",system-ui,sans-serif';g.textAlign='center';g.textBaseline='middle';let boxes=[];
  for(let w of W){
    let [x,y]=screen(w.x,w.y),label=wt(w),two=!ja,hh=two?26:17,len=g.measureText(label).width/2;
    if(x<len||x>cw-len||y<10||y>ch-(two?24:10)||boxes.some(b=>Math.abs(b.x-x)<len+b.len+3&&Math.abs(b.y-y)<hh))continue;
    if(points&&markers.some(a=>Math.abs(a.x-x)<len+4&&Math.abs(a.y-y)<11))continue;
    boxes.push({x,y,len});g.strokeText(label,x,y);g.fillText(label,x,y);
    if(two){const f=g.font;g.font='500 '+(mobile()?10.5:11.5)+'px "DM Sans","Hiragino Sans","Noto Sans JP",system-ui,sans-serif';g.strokeText(w.ward_ja,x,y+14);g.fillText(w.ward_ja,x,y+14);g.font=f}
  }
 }
 if(active||hot){
  let c=cby(active||hot);
  if(c){let [x,y]=screen(c.x,c.y);g.beginPath();g.arc(x,y,9,0,Math.PI*2);g.strokeStyle='#221861';g.lineWidth=2;g.stroke();g.fillStyle='#3b2a8c';g.fill();g.strokeStyle='#fff';g.beginPath();g.arc(x,y,6,0,Math.PI*2);g.stroke()}
 }
 $('pinHint').hidden=points||hideHint||!!(active||profile)||!rows.length||z>=1.75;
 $('controls').querySelector('[data-act="fit"]').hidden=mobile()&&z===1&&cx===-875&&cy===0;
 $('controls').querySelector('[data-act="minus"]').disabled=z<=1;
 $('controls').querySelector('[data-act="plus"]').disabled=z>=14;
 mapDirty=false
}
let frame=0;
function requestDraw(){if(!frame)frame=requestAnimationFrame(()=>{frame=0;draw()})}
function home(){cx=-875;cy=0;z=1;$('hover').hidden=true;hover=hot=''}
function zoom(newZ,x=originX,y=originY,auto=true){
 let prev=z;z=clamp(newZ,1,14);
 cx+=(x-originX)/base*(1/prev-1/z);cy+=(y-originY)/base*(1/prev-1/z);
 if(z===1)home();
 if(auto&&!hideHint&&!points&&z>=1.75){points=true;legendControls();if($('points'))$('points').checked=true}
 requestDraw()
}
function locate(x,y,touch=false){
 const [wx,wy]=world(x,y);
 let hits=markers.filter(p=>Math.hypot(p.x-x,p.y-y)<(touch?13:7)).sort((a,b)=>Math.hypot(a.x-x,a.y-y)-Math.hypot(b.x-x,b.y-y));
 ctx.save();ctx.resetTransform();
 const w=W.find(w=>ctx.isPointInPath(paths[w.code],wx,wy,'evenodd'));ctx.restore();
 return {w,hits}
}
function gestures(){
 const el=$('canvas'),pointers=new Map();let prev,drag=false,start;
 const pos=e=>{let r=el.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top]};
 const avg=()=>{let [a,b]=[...pointers.values()];return b?[(a[0]+b[0])/2,(a[1]+b[1])/2,Math.hypot(b[0]-a[0],b[1]-a[1])]:[...a,0]};
 el.onpointerdown=e=>{if(e.button!==0)return;el.setPointerCapture(e.pointerId);pointers.set(e.pointerId,pos(e));drag=pointers.size>1;start=prev=avg();$('hover').hidden=true;hot=hover=''};
 el.onpointermove=e=>{
  let [x,y]=pos(e);
  if(!pointers.has(e.pointerId)){
   if(e.pointerType==='touch')return;
   let {w,hits}=locate(x,y),tip=$('hover'),c=hits[0]?.c;
   tip.hidden=!c&&!w;
   if(c||w){
    tip.innerHTML=c?esc(title(c))+(hits.length>1?' +'+(hits.length-1):''):`<strong>${wh(w)}</strong>`+(wcol?`<br>${layerTitle()} · ${stat(w,layer)}`:'');
    tip.style.left=clamp(x+14,4,cw-tip.offsetWidth-6)+'px';tip.style.top=(y>ch-78?y-tip.offsetHeight-10:y+15)+'px'
   }
   el.style.cursor=c||w?'pointer':'grab';
   if(hover!==(w?.code||'')||hot!==(c?.id||'')){hover=w?.code||'';hot=c?.id||'';requestDraw()}
   return
  }
  pointers.set(e.pointerId,[x,y]);let v=avg();if(!drag&&Math.hypot(v[0]-start[0],v[1]-start[1])<5)return;
  drag=true;el.style.cursor='grabbing';
  cx+=(prev[0]-v[0])/(base*z);cy+=(prev[1]-v[1])/(base*z);
  if(prev[2]&&v[2])zoom(z*v[2]/prev[2],v[0],v[1]);
  cx=clamp(cx,-17200,15200);cy=clamp(cy,-15500,16200);prev=v;requestDraw()
 };
 el.onpointerleave=()=>{hover=hot='';$('hover').hidden=true;requestDraw()};
 el.onpointerup=e=>{
  if(!pointers.delete(e.pointerId))return;
  if(pointers.size){prev=avg();return}
  el.style.cursor='grab';if(drag){sync();return}
  let {w,hits}=locate(...pos(e),e.pointerType==='touch');
  if(hits.length>1){popup(t('Choose a church','教会を選択'),'<p>'+t('Several listings share this part of the map.','この付近に複数の教会があります。')+'</p>'+hits.map((a,i)=>churchCard(a.c,i)).join(''));return}
  if(hits.length)openChurch(hits[0].c.id);else if(w)openProfile(w.code);else closeDetails()
 };
 el.onpointercancel=e=>{pointers.delete(e.pointerId);drag=true;if(pointers.size)prev=avg()};
 el.onwheel=e=>{e.preventDefault();zoom(z*Math.exp(-clamp(e.deltaY,-190,190)*.003),...pos(e));sync()}; 
 el.onkeydown=e=>{if(['+','-','='].includes(e.key))zoom(z*(e.key==='-'?.67:1.5));else if(e.key.startsWith('Arrow')){e.preventDefault();cx+=({ArrowLeft:-1,ArrowRight:1}[e.key]||0)*60/scale;cy+=({ArrowUp:-1,ArrowDown:1}[e.key]||0)*60/scale;draw()}sync()}
}

function popup(head,body){
 let d=$('modal');d.innerHTML='<div class="dhead row"><h2 id="dtitle">'+head+'</h2>'+iconbtn('close','close',t('Close','閉じる'))+'</div><div class="dbody">'+body+'</div>';d.setAttribute('aria-labelledby','dtitle');if(!d.open)d.showModal();d.scrollTop=0
}
function refLine(w){if(!wcol)return '';const m=metric()[layer],md=median(layer);return `<p class="refline"><b>${layerTitle()}</b>: ${stat(w,layer)} ${t('here','（この区）')} · ${md==null?'':m[3](md)+' '+t('in the middle ward of the 23','（23区の中央値）')}<small>${t('Data','データ')}: ${m[4]}</small></p>`}
function wardDetails(code){
 const w=wby(code),f=w.foreign_20261001,ct=C.filter(c=>c.ward_code===code).length;
 return (refLine(w)+'<div class="row"><strong>'+ct+t(' listings','件掲載')+'</strong><button class="primary" data-ward="'+code+'">'+t('Explore churches','教会を見る')+'</button></div><p class="mini">'+t('Not a full count: coverage differs by denomination, so do not compare wards by this number alone. ','全数ではありません。教派により網羅率が異なるため、この件数だけで区を比較しないでください。')+btn('index',t('About this index','収録範囲'),'plain')+' <a class="plain" href="'+pg('ward/'+w.ward_en.toLowerCase().replace(/ /g,'-')+'/')+'">'+t('Text page for this ward','この区のテキストページ')+'</a></p><h3>'+t('Resident register · 1 Jan 2026','住民基本台帳・2026年1月1日')+'</h3>'+facts([[t('Total residents','総人口'),stat(w,'res')],[t('Foreign residents','外国人人口'),n(w.register_20260101.foreign)+' ('+stat(w,'foreign')+')']])+
 '<h3>'+t('One-person households','単身世帯')+'</h3>'+facts([2015,2020].map(y=>{const h=w['households_'+y];return [y,n(h.single)+' / '+n(h.general)+' ('+pct(h.single/h.general)+')']}))+'<p class="mini">'+t('Share of general households in each census. Household size alone cannot tell us who feels lonely.','各年の国勢調査における一般世帯に占める割合です。世帯人数だけで孤独感を判断することはできません。')+'</p><div class="links">'+src('hhAll',t('Census table','国勢調査の比較表'))+'</div>'+community(code)+
 '<h3>'+t('Weekday population · 2020 census','2020年国勢調査')+'</h3>'+facts([[t('Usual residents','常住人口'),n(w.census_2020.resident)],[t('Daytime population','昼間人口'),n(w.census_2020.daytime)],[t('Daytime / residents','昼夜間人口比'),stat(w,'day')]])+
 '<h3>'+t('Resident projections','常住人口の予測')+'</h3><p class="mini">'+t('March 2025 model using the 2020 census. Compare growth with the census baseline.','2020年国勢調査を基にした2025年3月公表の予測。増減率は2020年比です。')+'</p>'+facts(w.projections_202503.filter(p=>p.year>=2030).map(p=>[p.year,n(p.resident)+' ('+sign(p.resident/w.census_2020.resident-1)+')']))+
 '<h3>'+t('Foreign residents · 1 Oct 2026','外国人人口・2026年10月1日')+'</h3><p class="mini">'+t('Nationality or region does not establish language or faith.','国籍・地域から言語や信仰を推定することはできません。')+'</p>'+facts([[t('Total','総数'),n(f.all)],[t('Annual change','前年同月比'),(f.change>0?'+':'')+n(f.change)],...Object.entries(countries).slice(1).sort(([a],[b])=>f[b]-f[a]).map(([k,o])=>[o[ja?1:0],n(f[k])])])+'<div class="links">'+src('registry',t('Register','人口'))+src('forecast',t('Projections','予測'))+src('foreign',t('Nationality data','外国人人口'))+'</div>')
}
const reportURL='https://churchmaps.org/tokyo/research/';
const researchLinks=()=>'<div class="links">'+link(reportURL,t('Research report · 繁中','調査報告書（繁体字）'))+link(reportURL+'Tokyo-Leaders.pdf',t('Leader briefs · PDF · 繁中','リーダー資料（繁体字 PDF）'))+link(reportURL+'Tokyo-Data.zip',t('Research data · ZIP','調査データ ZIP'))+'</div>';
function community(code){
 if(!['13104','13112'].includes(code))return '';
 const sj=code==='13104';
 return '<h3>'+t('Community survey','地域のアンケート')+'</h3><p>'+ (sj?t('In August 2023, 68.2% of the 578 foreign residents who reported no interaction with Japanese people cited a lack of opportunities to start a conversation. Multiple answers were allowed.','2023年8月の調査では、日本人との付き合いがないと答えた外国人住民578人のうち、68.2%が話しかけるきっかけがないと回答しました（複数回答）。'):t('In June and July 2025, 183 of 250 respondents to a question in the foreign resident survey (73.2%) had not heard of Crossing Setagaya.','2025年6〜7月の外国人区民調査で、この設問に回答した250人中183人（73.2%）が「クロッシングせたがや」を知りませんでした。'))+' '+t('These results describe the respondents only.','回答者に限った結果です。')+'</p><div class="links">'+src(sj?'sjgap':'sgall',t('Survey results','調査結果'))+src(sj?'shb':'sgcen',t('Local resources','地域の窓口'))+link(reportURL+'Tokyo-Leaders.pdf#page='+(sj?'1':'2'),t('Leader brief · 繁中','リーダー資料（繁体字）'))+'</div>'
}
function researchIntro(){return '<section class="story"><h3>'+t('Shinjuku and Setagaya review','新宿区・世田谷区の調査')+'</h3><p>'+t('We reviewed 65 listings and added 38 published Sunday times to the map. Three other times remain unresolved. The report separately lists 17 possible additional congregations. Check the date and venue before visiting.','掲載65件を調べ、日曜の礼拝時刻38件を追加しました。時刻3件は確認中です。新たな候補17件は報告書に別記し、地図の集計には含めていません。訪問前に日時と場所をご確認ください。')+'</p>'+researchLinks()+'</section>'}
function about(){
 return (
 '<div class="links">'+link('https://churchmaps.org/',t('All cities','都市一覧'))+link('https://churchmaps.org/research/#tokyo',t('Cite this map','引用方法'))+link('https://linktr.ee/freddylaw',t('Contact Freddy Law','制作者に連絡'))+'</div><p>'+t('Explore a working directory of '+C.length+' churches and mission stations in Tokyo’s 23 special wards. The directory was last revised on 15 December 2026. It includes '+nAddr()+' published addresses. The churches have not confirmed these directly.','東京23区の教会と伝道所'+C.length+'件を収録した試作版です。2026年12月15日に改訂しました。'+nAddr()+'件に公表住所があります。各教会への直接確認は行っていません。')+'</p>'+
 researchIntro()+'<div class="note">'+t('Coverage varies by denomination. The United Church of Christ in Japan accounts for '+nAff('UCCJ')+' of '+C.length+' listings. A low count here cannot establish a shortage of churches.','日本基督教団の掲載が'+C.length+'件中'+nAff('UCCJ')+'件を占め、教派別の網羅率には差があります。件数の少ない区が教会の少ない地域とは限りません。')+' '+btn('index',t('About this index','収録範囲を見る'),'plain')+'</div>'+'<h3>'+t('Register of religious corporations','宗教法人名簿')+'</h3><p>'+t(nReg()+' listings come from Tokyo’s register of religious corporations of 31 December 2025, for bodies the denominational directories did not supply. A registered office is not always where a congregation meets, and the register has no service times. Officers’ names and telephone numbers were not copied.',nReg()+'件は、教派の名簿にない団体を東京都宗教法人名簿（2025年12月31日現在）から補ったものです。事務所所在地が礼拝場所とは限らず、礼拝時間の記載はありません。代表役員名と電話番号は転載していません。')+'</p><div class="links">'+src('legal',t('Tokyo register · Dec 2025','東京都宗教法人名簿'))+'</div>'+
 '<h3>'+t('Reading the map','地図の見方')+'</h3><p>'+t('Select a ward for its profile. Zoom in or select Show churches to see neighbourhood points. Each point is a town or chōme reference point. Multiple churches can share one point. Verify venues directly before travel. English names are descriptive search labels.','区を選び、地図を拡大するか「教会を表示」で町丁目ごとの掲載情報を確認できます。ピンは町丁目の代表点で、複数の教会が重なることがあります。訪問前に会場をご確認ください。英語名は検索用の参考表記です。')+'</p>'+
 '<p>'+t(nServ()+' listings have service records, including 38 Sunday examples added for Shinjuku and Setagaya. Language filters exclude interpretation. Confirm times and venue with each church. Times are in Japan Standard Time. The Anglican listings were checked against the diocese’s directory in December 2026. Individual links show the sources checked.','掲載'+nServ()+'件に礼拝情報があり、このうち38件は新宿区・世田谷区で追加した日曜の例です。時刻は日本時間で、通訳言語は礼拝言語の絞り込みに含みません。聖公会の掲載は2026年12月に東京教区の一覧と照合しました。各詳細の出典をご参照ください。')+'</p><div class="links">'+src('UCCJ','日本基督教団')+src('JBC','日本バプテスト連盟')+src('NSKK','日本聖公会')+src('Tokyo Archdiocese','カトリック東京大司教区')+src('JELC','日本福音ルーテル教会')+src('study',t('2025 study of 677 listings','677教会を対象にした2025年の研究'))+'</div>'+
 '<h3>'+t('Ward statistics','区別の統計')+'</h3><p>'+t('Darker shades indicate higher values among the 23 wards, grouped into eight groups by rank. Statistics cover the whole ward regardless of directory filters. Daytime population accounts for work and study travel. The 2045 projections use the 2020 census as their baseline.','色の濃さは23区を値の順に8段階で示しています。統計は教会の絞り込みにかかわらず区全体が対象です。昼間人口は通勤・通学を考慮した数値です。2045年予測の基準は2020年国勢調査です。')+'</p><div class="links">'+src('hhAll',t('Households · 2015 and 2020','2015年・2020年の世帯'))+src('registry',t('January register','1月の人口'))+src('foreign',t('October register','10月の外国人人口'))+src('forecast',t('Tokyo report 76','東京都・推計人口資料第76号'))+'</div>'+
 '<h3>'+t('Map credits and downloads','地図の出典とダウンロード')+'</h3><p class="mini">'+t('Roads, parks and water are simplified. Selected layers from hwcharlton/geo-data v1.3.0 were reprojected and filtered.','道路・公園・水域は簡略表示です。hwcharlton/geo-data v1.3.0の一部を抽出し、座標変換しました。')+' '+link('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors')+' · '+link('https://opendatacommons.org/licenses/odbl/1-0/','ODbL 1.0')+'</p><div class="links">'+src('context','geo-data')+link('context.json',t('Map data (ODbL)','背景地図データ (ODbL)'))+'</div><p class="mini">'+t('Ward boundaries adapted from MLIT N03 (2020) via JapanCityGeoJson. Location references matched to Geolonia’s Japanese Addresses based on MLIT data.','行政界は国土交通省の国土数値情報（行政区域、2020年）をJapanCityGeoJson経由で加工。町丁目の座標は国土交通省の位置参照情報を基にしたGeolonia住所データを照合。')+'</p><div class="links">'+src('boundaries','JapanCityGeoJson')+src('Geolonia','Geolonia')+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+'</div><div class="links">'+link((ja?'ja/':'')+'facts/#check',t('Accuracy check: 50-listing sample','正確性の確認（50件抽出）'))+link('exports/churches.csv',t('Listings (CSV)','掲載一覧 (CSV)'))+link('exports/churches.geojson','GeoJSON')+link('exports/services.csv',t('Service records (CSV)','礼拝情報 (CSV)'))+link('exports/wards.csv',t('Ward statistics (CSV)','区別統計 (CSV)'))+link('tokyo.json',t('Everything (JSON)','全データ (JSON)'))+'<a class="ext" href="tokyo-site.zip" download="ChurchMaps-Tokyo-site.zip">'+ic('download')+t('Website files (ZIP)','サイト一式 (ZIP)')+'</a>'+link('https://github.com/Freddylaw17/freddylaw17.github.io/tree/main/tokyo',t('Source on GitHub','ソースコード'))+'</div>')
}

function showDetails(){
 const el=$('details');el.hidden=!active&&!profile;
 $('workspace').classList.toggle('open',!el.hidden);
 if(el.hidden){el.innerHTML='';return}
 const c=cby(active),w=wby(profile||c?.ward_code);
 let core='',head=wt(w),sub=ja?w.ward_en:w.ward_ja;
 if(c){
   head=title(c);sub=other(c);
   let times=serv(c),url='https://www.google.com/maps/search/?api=1&query='+encodeURIComponent((c.address_ja||'東京都'+w.ward_ja)+' '+c.name_ja);
   const group=c.affiliation==='Unconfirmed'?t('Unconfirmed','未確認'):ja?abbr(c):c.affiliation==='UCCJ'?'United Church of Christ in Japan':c.affiliation;
   core=`<div class="block">${facts([[t('Where','所在地'),esc(c.address_ja||w.ward_ja+c.town)+(c.postcode?'　〒'+c.postcode:'')],[t('Ward','区'),`<button class="plain" data-profile="${w.code}">${wh(w)}</button>`],[t('Affiliation','所属'),esc(group)],...(langList(c)?[[t('Language','礼拝言語'),langList(c)]]:[]),...(c.listed_access?[[t('Access','アクセス'),esc(c.listed_access)]]:[]),...(c.body_ja?[[t('Registered under','包括団体'),'<span lang="ja">'+esc(c.body_ja)+'</span>']]:[])])}
   <div class="links" data-track-links>${src(c.source,c.source==='NSKK'?t('NSKK · Dec 2026','聖公会・2026年12月'):c.source==='legal'?t('Tokyo register · Dec 2025','東京都宗教法人名簿'):t('Published source','掲載元'))}${link(url,t('Google Maps','Google マップ'))}</div></div>
   <p class="note">${c.source==='legal'?t('From Tokyo’s register of religious corporations. The address is the registered office, which may not be where the congregation meets. ','東京都宗教法人名簿による掲載です。住所は事務所所在地で、礼拝場所と異なる場合があります。'):''}${t('The pin marks the neighbourhood. Check the current venue before travelling.','ピンは町丁目の代表点です。訪問前に礼拝場所をご確認ください。')}</p>
   <h3>${c.tradition==='Catholic'?t('Mass times','ミサ時間'):t('Worship services','礼拝案内')}</h3>
   ${times.length?`<p class="hint">${t('Selected times in Japan Standard Time. Confirm with the church.','日本時間での掲載例です。詳しくは教会へご確認ください。')}</p>`+times.map((r,i)=>`<div class="service"><div class="row"><strong>${nameLang(r.language)}</strong><b class="${r.status!=='Listed'?'warn':''}">${r.status==='Suspended'?t('Suspended','休止中'):r.time_jst||t('Time disputed','時刻要確認')}</b></div><small>${ja?recurr[r.recurrence]||r.recurrence:r.recurrence} · ${r.mode==='Online'?t('Online','オンライン'):r.mode==='On site'?t('In person','対面'):r.mode==='On site and online'?t('In person and online','対面・オンライン'):t('Confirm venue and format','会場・形式は要確認')}</small><p>${esc(ja?(serviceNotes[c.id]?.[i]||r.note_ja||''):r.note)}</p>${src(r.source,t('Schedule','礼拝案内'))} ${r.second_source?src(r.second_source,t('Second source','別の案内')):''}</div>`).join(''):`<p>${t('We have no verified schedule for this listing. Check the published source for current times.','礼拝時間は未確認です。掲載元をご覧ください。')}</p>`}
   <button class="outline" data-ward="${w.code}">${t('Explore '+w.ward_en+' churches',w.ward_ja+'の教会を見る')}</button>`
 }else core=wardDetails(w.code);
 el.innerHTML=`<div class="row"><div class="badge"><i style="--col:${c?pincolor(c):fillFor(w)}"></i>${c?typed(c)+' · '+trad(c.tradition):t('Ward profile','区の詳細')}</div>${btn('share',t('Copy link','リンクをコピー'),'plain')}${iconbtn('back','close',t('Close details','閉じる'),'circle')}</div><h2>${esc(head)}</h2><small>${esc(sub)}</small>${core}`;
 el.scrollTop=0
}
function openChurch(id){
 if(!cby(id))return;
 active=id;profile='';let c=cby(id);document.dispatchEvent(new CustomEvent('cm:church',{detail:{name:c.name_en||c.name_ja}}));
 cx=c.x;cy=c.y;z=4.3;points=true;openOnMap()
}
function openProfile(code){
 if(!wby(code))return;
 profile=code;active='';let w=wby(code);cx=w.x;cy=w.y;z=2.8;openOnMap()
}
let returnView=null;
function openOnMap(){
 if($('details').hidden&&!returnView)returnView=lastView||[-875,0,1];
 if($('modal').open)$('modal').close();
 mode='map';hover=hot='';$('hover').hidden=true;hideSuggest();paint();
 window.scrollTo(0,0);$('details').focus({preventScroll:true})
}
let fromList=false;document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('button[data-church],button[data-profile]');if(b)fromList=!!b.closest('#results')},true);
function closeDetails(){
 if(!active&&!profile)return;const was=active||profile;active=profile='';[cx,cy,z]=returnView||[-875,0,1];returnView=null;paint();
 const back=fromList&&$('results').querySelector('button[data-church="'+was+'"],button[data-profile="'+was+'"]');fromList=false;(back&&back.offsetParent?back:$('canvas')).focus({preventScroll:true})
}
function areaFilter(code){
 resetFilters();ward=code;mode='map';panel='c';folded=false;active=profile='';returnView=null;points=true;hideHint=false;
 let w=wby(code);cx=w.x;cy=w.y;z=2.5;paint(true);window.scrollTo(0,0)
}
function contrasts(){
 const cnt={};for(const c of C)cnt[c.ward_code]=(cnt[c.ward_code]||0)+1;
 const k=w=>cnt[w.code]||0,per=(a,b)=>(a/b*1e5).toFixed(1),sum=f=>W.reduce((a,w)=>a+f(w),0);
 const tbl=(head,body)=>`<div class="tablewrap cmp" tabindex="0" role="region" aria-label="${t('Table','表')}: ${esc(head.slice(1).join(', ').replace(/<[^>]+>/g,''))}"><table><thead><tr>${head.map(h=>`<th scope="col">${h}</th>`).join('')}</tr></thead><tbody>${body.map(r=>'<tr>'+r.map((x,i)=>i?`<td>${x}</td>`:`<th scope="row">${x}</th>`).join('')+'</tr>').join('')}</tbody></table></div>`;
 const and=a=>a.length>1?a.slice(0,-1).join(', ')+' and '+a[a.length-1]:a.join('');
 const lim=x=>`<p class="mini"><b>${t('Limits','限界')}</b> · ${x}</p>`;
 // 1 daytime population
 const dr=w=>w.census_2020.daytime/w.census_2020.resident,byDay=W.slice().sort((a,b)=>dr(b)-dr(a)),core=byDay.filter(w=>dr(w)>=4);
 const cL=core.reduce((a,w)=>a+k(w),0),cR=core.reduce((a,w)=>a+w.census_2020.resident,0),cD=core.reduce((a,w)=>a+w.census_2020.daytime,0);
 const dayRows=[...byDay.slice(0,5),...byDay.slice(-5)].map(w=>[wh(w),fmt(dr(w)),k(w),per(k(w),w.census_2020.resident),per(k(w),w.census_2020.daytime)]);
 dayRows.splice(5,0,['…','','','','']);dayRows.push([t('All 23 wards','23区合計'),fmt(sum(w=>w.census_2020.daytime)/sum(w=>w.census_2020.resident)),C.length,per(C.length,sum(w=>w.census_2020.resident)),per(C.length,sum(w=>w.census_2020.daytime))]);
 const one=`<section class="story"><h3>${t('1 · Where people are by day, and where churches are listed','1 · 昼間の人口と教会の掲載場所')}</h3>
 <p>${t(`In ${and(core.map(w=>w.ward_en))} the daytime population is at least four times the resident population. Together they have ${cL} listings for ${n(cR)} residents, but ${n(cD)} people by day: ${per(cL,cR)} listings per 100,000 residents and ${per(cL,cD)} per 100,000 daytime people. Across all 23 wards the figures are ${per(C.length,sum(w=>w.census_2020.resident))} and ${per(C.length,sum(w=>w.census_2020.daytime))}.`,`${core.map(w=>w.ward_ja).join('・')}は昼間人口が常住人口の4倍以上です。${core.length}区合計の掲載は${cL}件で、常住人口${n(cR)}人に対し昼間人口は${n(cD)}人。人口10万人あたりの掲載数は常住人口で${per(cL,cR)}件、昼間人口で${per(cL,cD)}件です。23区全体ではそれぞれ${per(C.length,sum(w=>w.census_2020.resident))}件、${per(C.length,sum(w=>w.census_2020.daytime))}件です。`)}</p>
 ${tbl([t('Ward','区'),t('Day ÷ residents','昼夜比'),t('Listings','掲載数'),t('Per 100,000 residents','常住10万人あたり'),t('Per 100,000 by day','昼間10万人あたり')],dayRows)}
 ${lim(t('Listings are not a full count and coverage differs by denomination. Pins are town reference points. Daytime population is from the 2020 census and counts work and study travel on weekdays, not Sundays.','掲載は全数ではなく、教派により網羅率が異なります。ピンは町丁目の代表点です。昼間人口は2020年国勢調査の平日の通勤・通学を反映し、日曜の状況ではありません。'))}
 <div class="links">${src('census',t('2020 census','2020年国勢調査'))}${btn('story',t('Show daytime ratio on map','昼夜比を地図で見る'),'outline','data-layer="day"')}</div></section>`;
 // 2 nationality and worship language
 const L={};for(const x of S){if(x.status==='Suspended'||!x.language)continue;for(const l of x.language.split(' / '))(L[l]=L[l]||new Set).add(x.church_id)}
 const ln=l=>L[l]?L[l].size:0,tot=key=>sum(w=>w.foreign_20261001[key]);
 const pairs=[['CN',['Chinese','Taiwanese']],['KR',['Korean']],['NP',['Nepali']],['VN',['Vietnamese']],['MM',['Burmese']],['PH',['Tagalog','English']],['TW',['Chinese','Taiwanese']],['US',['English']],['IN',['Hindi','English']],['ID',['Indonesian']]];
 const lname=l=>ja?(languages[l]||({Nepali:'ネパール語',Burmese:'ミャンマー語',Hindi:'ヒンディー語'})[l]):l;
 const natRows=pairs.map(([c,ls])=>[countries[c][ja?1:0],n(tot(c)),ls.map(l=>lname(l)+' '+ln(l)).join(' · ')]);
 const zero=pairs.filter(([c,ls])=>ls.length===1&&ln(ls[0])===0);
 const two=`<section class="story"><h3>${t('2 · Foreign residents by nationality, and worship languages on record','2 · 外国人住民の国籍と記録された礼拝言語')}</h3>
 <p>${t(`${n(tot('all'))} foreign residents were registered in the 23 wards in October 2026. ${nServ()} of ${C.length} listings have a service record. Among them, ${ln('English')} list a service in English, ${ln('Chinese')} in Chinese and ${ln('Korean')} in Korean. No listing records a service in ${zero.map(([c,ls])=>ls[0]).join(' or ')}; residents with ${and(zero.map(([c])=>countries[c][0]+' nationality number '+n(tot(c))))}.`,`2026年10月の23区の外国人住民は${n(tot('all'))}人です。掲載${C.length}件のうち礼拝情報があるのは${nServ()}件で、英語礼拝の記録は${ln('English')}件、中国語${ln('Chinese')}件、韓国語${ln('Korean')}件です。${zero.map(([c,ls])=>lname(ls[0])).join('・')}の礼拝を記録した掲載はありません（${zero.map(([c])=>countries[c][1]+'籍 '+n(tot(c))+'人').join('、')}）。`)}</p>
 ${tbl([t('Nationality or region','国籍・地域'),t('Residents · Oct 2026','住民数・2026年10月'),t('Listings with a service in','礼拝言語の記録がある掲載数')],natRows)}
 ${lim(t('Nationality does not tell us a person’s language or faith. Service records are examples for a minority of listings, and fellowships meeting in rented rooms are not in this index, so a zero means “none recorded here”, not “none exists”.','国籍から言語や信仰は分かりません。礼拝情報は一部の掲載の例にとどまり、貸会場で集まる集会は収録していません。0件は「本索引に記録がない」という意味で、「存在しない」という意味ではありません。'))}
 <div class="links">${src('foreign',t('October register','10月の外国人人口'))}${btn('story',t('Show nationality on map','国籍別を地図で見る'),'outline','data-layer="nation"')}</div></section>`;
 // 3 projections
 const gr=w=>w.projections_202503[4].resident/w.census_2020.resident-1,byG=W.slice().sort((a,b)=>gr(b)-gr(a));
 const prRows=[...byG.slice(0,4),...byG.slice(-4)].map(w=>[wh(w),sign(gr(w)),k(w),per(k(w),w.census_2020.resident),per(k(w),w.projections_202503[4].resident)]);prRows.splice(4,0,['…','','','','']);
 const g0=byG[0],gz=byG[byG.length-1],up=W.filter(w=>gr(w)>0).length;
 const three=`<section class="story"><h3>${t('3 · Projected population in 2045, and today’s listings','3 · 2045年の推計人口と現在の掲載数')}</h3>
 <p>${t(`Tokyo’s projection has ${up} of 23 wards larger in 2045 than in 2020. ${g0.ward_en} grows most (${sign(gr(g0))}): with today’s ${k(g0)} listings it would go from ${per(k(g0),g0.census_2020.resident)} to ${per(k(g0),g0.projections_202503[4].resident)} listings per 100,000 residents. ${gz.ward_en} shrinks most (${sign(gr(gz))}).`,`東京都の推計では、23区のうち${up}区で2045年の人口が2020年を上回ります。増加率が最も高いのは${g0.ward_ja}（${sign(gr(g0))}）で、現在の掲載${k(g0)}件のままなら人口10万人あたり${per(k(g0),g0.census_2020.resident)}件から${per(k(g0),g0.projections_202503[4].resident)}件になります。減少率が最も大きいのは${gz.ward_ja}（${sign(gr(gz))}）です。`)}</p>
 ${tbl([t('Ward','区'),t('Change 2020–45','2020～45年増減'),t('Listings','掲載数'),t('Per 100,000 · 2020','10万人あたり・2020年'),t('Per 100,000 · 2045','10万人あたり・2045年')],prRows)}
 ${lim(t('The 2045 figures are a forecast published in March 2025 from the 2020 census. The listing count is held at today’s number, which is itself incomplete; churches will open and close.','2045年の数値は2020年国勢調査を基に2025年3月に公表された推計です。掲載数は現在の不完全な件数を固定したもので、教会の新設・閉鎖は考慮していません。'))}
 <div class="links">${src('forecast',t('Tokyo report 76','東京都・推計人口資料第76号'))}${btn('story',t('Show projected growth on map','増減予測を地図で見る'),'outline','data-layer="future"')}</div></section>`;
 return `<h2>${t('Three comparisons with the church listings','教会の掲載と地域データの3つの対照')}</h2><p>${t('Each sets a ward statistic beside the listings in this index, with its source and its limits.','区の統計と本索引の掲載を並べ、出典と限界を添えています。')} ${btn('index',t('About this index','収録範囲'),'plain')}</p>`+one+two+three
}
function findings(){
 const entries=['res','single','foreign','day','future','nation'];
 let stories=entries.map(k=>{
 const m=metric()[k],val=k==='nation'?w=>w.foreign_20261001.all:m[2],w=W.slice().sort((a,b)=>val(b)-val(a))[0],v=m[3](val(w)),f=w.foreign_20261001;
 const [name,desc]=({
 res:[t(`${w.ward_en} has the largest resident population`,`${wt(w)}の人口が23区で最多`),t(`The January 2026 register lists ${v} residents in ${w.ward_en}. Compare population size with nearby wards when planning local outreach.`,`2026年1月の住民基本台帳によると、${wt(w)}の人口は${v}人です。近隣の区と比較できます。`)],
 single:[t('One-person households in '+w.ward_en,wt(w)+'の単身世帯'),t('In 2020, '+n(w.households_2020.single)+' out of '+n(w.households_2020.general)+' general households in '+w.ward_en+' had one person ('+v+'), the highest share in the 23 wards. Household size does not measure loneliness.','2020年、'+wt(w)+'では一般世帯'+n(w.households_2020.general)+'世帯のうち'+n(w.households_2020.single)+'世帯が単身世帯でした（'+v+'、23区内で最高）。世帯人数だけで孤独感を判断することはできません。')],
 foreign:[t(`${v} of ${w.ward_en} residents are foreign nationals`,`${wt(w)}の外国人住民の割合は${v}`),t(`The January 2026 register counts ${n(w.register_20260101.foreign)} foreign residents out of ${n(w.register_20260101.all)}. A nationality alone cannot tell us a resident’s language or faith.`,`2026年1月の住民${n(w.register_20260101.all)}人のうち外国人住民は${n(w.register_20260101.foreign)}人です。国籍だけでは言語や信仰は分かりません。`)],
 day:[t(`The daytime population in ${w.ward_en} is ${v} its resident population`,`${wt(w)}の昼間人口は夜間人口の${v.replace('×','倍')}`),t(`The 2020 census counted ${n(w.census_2020.daytime)} people during the day and ${n(w.census_2020.resident)} residents. Weekday activities may reach a very different mix of people from Sunday services.`,`2020年国勢調査では昼間人口は${n(w.census_2020.daytime)}人、常住人口は${n(w.census_2020.resident)}人でした。平日と日曜では地域で出会う人々が異なる可能性があります。`)],
 future:[t(`${w.ward_en} has the highest projected growth through 2045`,`${wt(w)}の2045年までの人口増加率が最大の見込み`),t(`Tokyo’s March 2025 projections put ${w.ward_en} at ${n(w.projections_202503[4].resident)} residents by 2045, a change of ${v} from the 2020 census. This is a forecast.`,`東京都の2025年3月の推計では、${wt(w)}の2045年人口は${n(w.projections_202503[4].resident)}人で、2020年比${v}の見込みです。`)],
 nation:[t(`${w.ward_en} has the most registered foreign residents`,`${wt(w)}の外国人住民数が最多`),t(`In October 2026, ${v} foreign residents were registered in ${w.ward_en}, compared with ${n(f.prior_oct)} a year earlier. Switch between nationalities and regions in Areas to see how the pattern changes.`,`2026年10月の${wt(w)}の外国人住民は${v}人、前年同月は${n(f.prior_oct)}人です。地域タブで国籍・地域別の分布を確認できます。`)]
 })[k];
 return `<section class="story"><h3>${name}</h3><p>${desc}</p>${btn('story',t('Show on map','地図で見る'),'outline',`data-layer="${k}"`)} <button class="plain" data-profile="${w.code}">${wh(w)} · ${t('Profile','詳細')}</button></section>`
 });
 return `<h2>${t('What the data shows','データから分かること')}</h2><p>${t('Six findings from Tokyo’s 23 wards. Each opens the map behind it. Population comparisons use all wards and are independent of church filters.','東京23区のデータから読み取れる6つの特徴です。教会の検索条件にかかわらず、全区の数値を比較しています。')}</p>`+researchIntro()+stories.join('')+contrasts()
}
function wardRows(){
 let [idx,dir]=wardSort,field=fields()[idx][1];return W.slice().sort((a,b)=>dir*(idx?field(a)-field(b):byName(field(a),field(b))))
}
function indexInfo(){
 const cv=D.coverage,reg=cv.register_by_body,by={};
 for(const c of C)by[c.affiliation]=(by[c.affiliation]||0)+1;
 const regOf={'UCCJ':'日本基督教団','Japan Baptist Convention':'日本バプテスト連盟','Japan Evangelical Lutheran Church':'日本福音ルーテル教会','Japan Alliance Christ Church':'日本同盟基督教団','Church of Christ in Japan':'日本キリスト教会','Japan Holiness Church':'日本ホーリネス教団','Church of the Nazarene':'日本ナザレン教団','Presbyterian Church in Japan':'日本長老教会','Reformed Church in Japan':'日本キリスト改革派教会','Korean Christian Church in Japan':'在日大韓基督教会','Wesleyan Holiness':'ウェスレアン・ホーリネス教団','Japan Assemblies of God':'日本アッセンブリーズ・オブ・ゴッド教団','Japan Lutheran Church':'日本ルーテル教団','Independent':'単立・キリスト教系'};
 const basis=k=>['UCCJ','Japan Baptist Convention','Japan Evangelical Lutheran Church','Anglican (NSKK)','Catholic'].includes(k)?t('Denominational directory','教派の名簿'):['Orthodox','Tokyo Baptist Church','Interdenominational','Unconfirmed'].includes(k)?t('Church websites','各教会のサイト'):t('Register only','法人名簿のみ');
 const rowsHtml=Object.entries(by).sort((a,b)=>b[1]-a[1]).map(([k,v])=>`<tr><td>${esc(ja?groups[k][1]:k==='UCCJ'?'United Church of Christ in Japan':k)}</td><td>${v}</td><td>${regOf[k]&&reg[regOf[k]]!=null?reg[regOf[k]]:'—'}</td><td>${basis(k)}</td></tr>`).join('');
 const lo=cv.left_out;
 popup(t('About this index','収録範囲について'),`<p>${t(`This map lists ${C.length} churches, mission stations and chapels in the 23 wards. It is a working index, not a census of churches.`,`東京23区の教会・伝道所・礼拝堂${C.length}件を収録しています。全数調査ではなく、作業中の索引です。`)}</p>
 <div class="tablewrap cov" tabindex="0" role="region" aria-label="${t('Table','表')}"><table><thead><tr><th scope="col">${t('Body','教団・教派')}</th><th scope="col">${t('Listed here','掲載数')}</th><th scope="col">${t('In Tokyo register','法人名簿')}</th><th scope="col">${t('Based on','主な出典')}</th></tr></thead><tbody>${rowsHtml}</tbody></table></div>
 <p class="mini">${t(`“In Tokyo register” counts corporations in the 23 wards under the Governor of Tokyo on 31 December 2025 (${cv.register_christian_23wards} in the Christian section). A dash means the body’s churches are not registered singly: Catholic parishes and Anglican churches belong to diocesan corporations.`,`「法人名簿」は2025年12月31日現在の東京都知事所轄法人（23区内、キリスト教系${cv.register_christian_23wards}法人）の数です。「—」は個別の法人登記がないことを示します（カトリック小教区・聖公会の教会は教区法人に属します）。`)}</p>
 <h3>${t('Covered well','比較的そろっているもの')}</h3><p>${t('United Church of Christ in Japan, Japan Baptist Convention, Japan Evangelical Lutheran Church, Anglican (checked December 2026) and Catholic parishes, each from its own directory.','日本基督教団、日本バプテスト連盟、日本福音ルーテル教会、日本聖公会（2026年12月照合）、カトリック小教区。いずれも各教派の名簿によります。')}</p>
 <h3>${t('Covered only in part','一部のみ収録')}</h3><p>${t('Evangelical, Holiness, Pentecostal, Reformed and independent churches appear only when they hold their own corporation under the Governor of Tokyo. Their directories have not been read, so many congregations are missing.','福音派・ホーリネス・ペンテコステ・改革派・単立の教会は、東京都知事所轄の法人格を持つ場合のみ掲載しています。各教団の名簿は未参照のため、多くの教会が含まれていません。')}</p>
 <h3>${t('Not covered','収録していないもの')}</h3><ul><li>${t('Congregations without their own corporation: house churches, church plants, and international or language fellowships meeting in rented rooms.','法人格のない集まり（家の教会、開拓教会、貸会場で集まる国際・外国語の集会）。')}</li><li>${t('Corporations under the national minister rather than the Governor.','文部科学大臣所轄の法人。')}</li><li>${t(`${lo.not_a_congregation.length} registered bodies that are mission agencies, religious orders or offices, not congregations.`,`宣教団体・修道会・事務所など、会衆ではない${lo.not_a_congregation.length}法人。`)}</li><li>${t(`${lo.outside_protestant_catholic_orthodox.length} bodies the register files under Christianity but which fall outside the Protestant, Catholic and Orthodox groupings this map uses.`,`名簿上はキリスト教系だが、本地図のプロテスタント・カトリック・正教会の区分に当てはまらない${lo.outside_protestant_catholic_orthodox.length}法人。`)}</li><li>${t(`${lo.address_no_longer_exists.length} register entries whose address uses a town name that no longer exists.`,`現存しない町名で登記されている${lo.address_no_longer_exists.length}法人。`)}</li></ul>
 <div class="note">${t('Because coverage is uneven, the number of listings in a ward says more about our sources than about the ward. Use it to find churches, not to rank wards.','網羅率に差があるため、区ごとの掲載件数は地域の実態よりも出典の偏りを反映します。教会を探す手がかりとして使い、区の順位付けには使わないでください。')}</div>
 <div class="links">${src('legal',t('Tokyo register · Dec 2025','東京都宗教法人名簿'))}<a class="ext" href="${pg('facts/')}">${t('Key facts page','要点ページ')}</a><a class="ext" href="${pg('ward/')}">${t('The 23 wards','23区の一覧')}</a></div>`)
}
function compareTable(){
 const isW=table==='wards',arr=isW?wardRows():rows;
 const [idx,dir]=isW?wardSort:churchSort;
 let headings=isW?fields().map(x=>x[0]):[t('Church','教会名'),t('Ward','区'),t('Denomination','教派'),t('Language','言語'),t('Published address','掲載住所'),t('Services','礼拝情報')];
 let head=headings.map((h,i)=>`<th scope="col" aria-sort="${idx===i?(dir>0?'ascending':'descending'):'none'}">${btn('sort',h+(idx===i?(dir>0?' ▲':' ▼'):' ↕'),'',`data-sort="${i}"`)}</th>`).join('');
 $('compare').innerHTML=`<div class="seg">${[['churches',t('Churches','教会')],['wards',t('Wards (23)','23区')]].map(([k,a])=>btn('tab',a,'',`data-table="${k}" aria-pressed="${table===k}"`)).join('')}</div>
 <div class="row"><h2>${isW?t('Compare Tokyo’s 23 wards','東京23区の比較'):countText(rows.length)}</h2><div class="actions">${exportButtons()}</div></div>
 <p>${isW?t('Whole-ward figures. Select a column to sort or a ward to open its profile.','区全体の統計です。列名で並べ替え、区名で詳細を表示します。'):t('Search and filters apply here too. Select a column to sort or a listing to open its profile.','検索と絞り込みが反映されます。列名で並べ替え、教会名で詳細を表示します。')+' '+t('Not a full count.','全数ではありません。')+' '+btn('index',t('About this index','収録範囲'),'plain')}</p>
 ${isW?nationField('countryTable'):''}
 <div class="tablewrap" tabindex="0" role="region" aria-label="${t('Table','表')}"><table><thead><tr>${head}</tr></thead><tbody>${arr.map(item=>isW?`<tr data-profile="${item.code}"><td><button data-profile="${item.code}">${wt(item)} <small>${ja?item.ward_en:item.ward_ja}</small></button></td>${fields().slice(1).map(([_,val,fmt])=>'<td>'+fmt(val(item))+'</td>').join('')}</tr>`:`<tr data-church="${item.id}"><td><button data-church="${item.id}">${esc(title(item))}</button></td><td>${wh(wby(item.ward_code))}</td><td>${abbr(item)}</td><td>${esc(langList(item)||'—')}</td><td>${esc(item.address_ja||'—')}</td><td>${serv(item).length||'—'}</td></tr>`).join('')}</tbody></table>${arr.length?'':`<p>${t('No matches. Try fewer filters.','該当なし。条件を減らしてください。')}</p>`}</div>
 <small>${isW?t('Resident totals and foreign shares use the January 2026 register. Nationality counts use October 2026. One-person shares use general households from the 2020 census. Growth projections use the 2020 census baseline.','総人口と外国人比率は2026年1月、国籍別人口は同年10月。単身世帯率は2020年国勢調査の一般世帯に占める割合です。将来推計の基準は2020年です。'):t('A dash means no data recorded. Service records include status notes.','「—」は未掲載です。礼拝情報には休止・要確認を含みます。')}</small>`;
}


function exportRows(){
 let isW=mode==='table'&&table==='wards';
 let list=isW?[['ward_code','ward_en','ward_ja','residents_2026_01','foreign_2026_01','resident_2020','daytime_2020','projected_residents_2045','general_households_2015','one_person_2015','general_households_2020','one_person_2020','one_person_share_pct_2020',...Object.keys(countries).map(a=>'foreign_2026_10_'+a)],...wardRows().map(w=>[w.code,w.ward_en,w.ward_ja,w.register_20260101.all,w.register_20260101.foreign,w.census_2020.resident,w.census_2020.daytime,w.projections_202503[4].resident,w.households_2015.general,w.households_2015.single,w.households_2020.general,w.households_2020.single,(metric().single[2](w)*100).toFixed(1),...Object.keys(countries).map(a=>w.foreign_20261001[a])])]:[['id','name_ja','english_search_label','ward','tradition','affiliation','published_address_ja','town_reference_only','lat_approx','lng_approx','source','review_date','geocoding_credit','service_languages','service_records','schedule_sources'],...rows.map(c=>[c.id,c.name_ja,c.name_en,wt(wby(c.ward_code)),c.tradition,c.affiliation,c.address_ja||'',c.town,c.lat,c.lng,D.sources[c.source],D.review_date,'Geolonia Japanese Addresses / MLIT (CC BY 4.0) https://github.com/geolonia/japanese-addresses',langList(c),serv(c).length,[...new Set(serv(c).flatMap(r=>[D.sources[r.source],D.sources[r.second_source]]).filter(Boolean))].join(' | ')])];
 return list;
}

let timer,lastView;
function notify(text){$('toast').textContent=text;$('toast').hidden=false;clearTimeout(timer);timer=setTimeout(()=>$('toast').hidden=true,2400)}
async function copy(value){
 try{await navigator.clipboard.writeText(value);notify(t('Copied','コピーしました'))}
 catch{popup(t('Copy the text below','コピーしてください'),`<textarea readonly>${esc(value)}</textarea>`);$('modal').querySelector('textarea').select()}
}
function save(blob,filename){
 if(!blob){notify(t('Export unavailable','保存できません'));return}
 let a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='ChurchMaps-Tokyo-'+filename;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),10000)
}
function csv(){
 let text=exportRows().map(row=>row.map(x=>'"'+String(x).replaceAll('"','""')+'"').join(',')).join('\r\n');
 save(new Blob(['\uFEFF'+text],{type:'text/csv;charset=utf-8'}),mode==='table'&&table==='wards'?'wards.csv':'churches.csv')
}
function picture(){
 hover=hot='';draw();
 let out=document.createElement('canvas'),g=out.getContext('2d'),w=Math.max(730,cw),h=Math.round(ch*w/cw);
 out.width=w*2;out.height=(h+206)*2;g.scale(2,2);
 g.fillStyle='#fbfbfd';g.fillRect(0,0,w,h+206);g.drawImage($('canvas'),0,72,w,h);
 function line(s,x,y,sz=15,weight=500,col='#17192a',limit=w-44){g.font=weight+' '+sz+'px system-ui,sans-serif';g.fillStyle=col;g.fillText(s,x,y,limit)}
 line(t('Tokyo Churches · ','東京23区の教会 · ')+(wcol?layerTitle():t('No ward colours','色分けなし')),22,32,23,750);
 line((wcol?metric()[layer][4]+'   ·   ':'')+(points?countText(rows.length)+' · '+coverage():t('Church points hidden','教会の位置は非表示')),22,57,15);
 let top=h+91,len=w-44;
 if(wcol){shades[palette].forEach((c,i)=>{g.fillStyle=c;g.fillRect(22+len*i/8,top,len/8+.5,15)});
 let format=metric()[layer][3];
 line(format(boundaries.flat()[0]),22,top+35,14,650);
 g.textAlign='right';line(format(boundaries.flat().at(-1)),w-22,top+35,14,650);g.textAlign='center';line(t('Wards grouped by rank','区別の順位による色分け')+(band>=0?' · '+t('Highlighted group ','強調グループ ')+(band+1):''),w/2,top+35,14,500,'#515773');g.textAlign='left'}
 line('ChurchMaps · '+D.review_date+' · '+t('Tokyo Metropolitan Government','東京都')+' · © OpenStreetMap · MLIT · Geolonia',22,top+66,14);
 line(location.href,22,top+91,13,500,'#1D426F');
 out.toBlob(b=>save(b,'map.png'),'image/png')
}
function sync(){
 if(!D)return;
 if(!profile&&!active&&mode==='map')lastView=[cx,cy,z];
 let u=new URL(location.href);if(ja)u.searchParams.set('lang','ja');else u.searchParams.delete('lang');
 let values={nocol:wcol?'':'1',v:mode==='map'?'':mode,p:panel==='c'?'':panel,layer:layer==='res'?'':layer,nation:country==='all'?'':country,ward,aff,lang,q:query,kind,scope,person:+inperson,addr:+address,
 church:active,area:profile,basemap:palette==='heat'?'':palette,group:band+1,points:points?1:hideHint?'off':'',roads:+roads,parks:+parks,water:water?'':'off',names:labels?'':'off',hide:+folded,legend:legend===!mobile()?'':legend?'yes':'no',
 table:table==='churches'?'churches':'',order:churchSort.join()!=='0,1'?churchSort.join():'',sort:wardSort.join()!=='1,-1'?wardSort.join():'',pos:z!==1||cy!==0||cx!==-875?[Math.round(cx),Math.round(cy),z.toFixed(2)].join(','):''};
 let params=new URLSearchParams();for(const [k,v] of Object.entries(values))if(v)params.set(k,v);
 u.hash=params.toString();if(location.href!==u.href)history.replaceState(null,'',u)
}
function restore(){
 let p=new URLSearchParams(location.hash.slice(1)),get=k=>p.get(k)||'',pick=(key,allowed,def='')=>allowed.includes(get(key))?get(key):def;
 ja=new URLSearchParams(location.search).get('lang')==='ja';
 wcol=get('nocol')!=='1';mode=pick('v',['table','find','about'],'map');panel=pick('p',['w','x'],'c');
 layer=pick('layer',Object.keys(metric()),'res');country=pick('nation',Object.keys(countries),'all');palette=pick('basemap',Object.keys(shades),'heat');
 ward=pick('ward',W.map(w=>w.code));aff=pick('aff',[...Object.keys(groups),'Protestant']);lang=pick('lang',Object.keys(languages));kind=pick('kind',['Church','Mission station','Cathedral','Chapel']);query=get('q').slice(0,120);
 scope=pick('scope',['services']);address=get('addr')==='1';inperson=get('person')==='1';band=+pick('group',['1','2','3','4','5','6','7','8'],'0')-1;
 roads=get('roads')==='1';parks=get('parks')==='1';water=get('water')!=='off';labels=get('names')!=='off';folded=get('hide')==='1';legend=get('legend')?get('legend')==='yes':!mobile();
 table=pick('table',['churches'],'wards');points=get('points')==='1';hideHint=get('points')==='off';
 churchSort=/^[0-5],-?1$/.test(get('order'))?get('order').split(',').map(Number):[0,1];wardSort=/^[0-7],-?1$/.test(get('sort'))?get('sort').split(',').map(Number):[1,-1];
 active=profile='';home();returnView=lastView=null;
 const place=get('pos').split(',').map(Number);
 const c=cby(get('church')),w=wby(get('area'));
 if(mode==='map'&&(c||w)){if(c){active=c.id;points=true}else profile=w.code;cx=(c||w).x;cy=(c||w).y;z=c?4.3:2.8}
 if(place.length===3&&place.every(Number.isFinite)){cx=clamp(place[0],-20000,20000);cy=clamp(place[1],-20000,20000);z=clamp(place[2],1,14)}
 paint(true)
}
function paint(reset=false){
 if(mode==='table')panel=table==='churches'?'c':'w';
 let side=$('side'),article=$('article'),reading=['about','find'].includes(mode);
 document.body.dataset.view=mode;document.body.dataset.panel=panel;document.body.classList.toggle('folded',folded&&mode==='map');
 $('workspace').hidden=mode!=='map';$('compare').hidden=mode!=='table';article.hidden=!reading;side.hidden=reading;
 header();hideSuggest();filterRows();classify();renderPanel();renderList();legendControls();showDetails();
 if(mode==='table')compareTable();
 if(reading)article.innerHTML=`<article>${mode==='find'?findings():`<h2>${t('Tokyo Churches and Tokyo Data','東京23区の教会と地域データ')}</h2>${about()}`}</article>`;
 if(reset){side.scrollTop=0;article.scrollTop=0;$('compare').scrollTop=0}
 if(mode==='map')mapSize();sync()
}
function navigate(v){
 if(active||profile){[cx,cy,z]=returnView||[-875,0,1];active=profile='';returnView=null}
 if(v==='table'){if(panel==='w')table='wards';else if(panel==='c'&&hasFilter())table='churches'}mode=v;paint(true);window.scrollTo(0,0)
}
function filteredChange(){
 limit=40;active=profile='';returnView=null;hot=hover='';if(hasFilter()){points=true;hideHint=false}
 if(ward){let w=wby(ward);cx=w.x;cy=w.y;z=2.1}else home();
 paint();if(mobile())scrollTo(0,0)
}
function switchLayer(k,reset=false){
 if(mode==='table'){mode='map';panel='w'}
 layer=k;band=-1;active=profile='';returnView=null;
 if(reset){legend=!mobile();mode='map';country='all';panel='w';folded=false;points=false;hideHint=false}
 home();paint(true);scrollTo(0,0)
}
function setPanel(p){
 if(mode==='table'){if(p==='x'){panel=p;folded=false;navigate('map');if(mobile())$('tabs').scrollIntoView({block:'start'});return}table=p==='c'?'churches':'wards'}
 panel=p;folded=false;
 if(mode==='table'){paint(true);window.scrollTo(0,0);return}
 if(active||profile){active=profile='';returnView=null;home()}
 paint(true);if(mobile())$('tabs').scrollIntoView({block:'start'})
}
function action(e){
 const el=e.target.closest('button,[data-profile],[data-church]');if(!el)return;
 const {act,church,profile:code,ward:wc}=el.dataset,d=el.dataset;
 if(church)return openChurch(church);if(code)return openProfile(code);if(wc)return areaFilter(wc);
 switch(act){
  case 'page':navigate(d.v);break;
  case 'locale':ja=!ja;paint();break;
  case 'share':sync();copy(location.href);break;
  case 'panel':setPanel(d.panel);break;
  case 'scope':scope=d.s;filteredChange();break;
  case 'clear':resetFilters();points=hideHint=false;filteredChange();break;
  case 'match':hideSuggest();$('query').blur();if(rows.length===1)openChurch(rows[0].id);else $(mode==='table'?'compare':'results').scrollIntoView({block:'start'});break;
  case 'moreRows':limit+=60;renderList();break;
  case 'copylist':copy(exportRows().map(a=>a.join('\t')).join('\n'));break;
  case 'csv':csv();break;
  case 'sort':{let box=$('compare').querySelector('.tablewrap'),left=box.scrollLeft;
   let idx=+d.sort,isW=table==='wards',s=isW?wardSort:churchSort;s[1]=s[0]===idx?-s[1]:isW&&idx||!isW&&idx===5?-1:1;s[0]=idx;
   filterRows();renderList();compareTable();$('compare').querySelector('.tablewrap').scrollLeft=left;sync();break}
  case 'tab':table=d.table;panel=table==='wards'?'w':'c';paint(true);break;
  case 'method':navigate('about');break;
  case 'index':indexInfo();break;
  case 'story':switchLayer(d.layer,true);break;
  case 'table':table='wards';wardSort=[{res:1,foreign:2,day:3,future:5,nation:6,single:7}[layer],-1];navigate('table');break;
  case 'back':closeDetails();break;
  case 'close':$('modal').close();break;
  case 'change':setPanel('w');if(!mobile())$('metric')?.focus();break;
  case 'shade':band=band===+d.band?-1:+d.band;legendControls();draw();sync();break;
  case 'wcoloff':wcol=false;band=-1;paint();break;
  case 'fold':folded=!folded;paint();break;
  case 'points':points=!points;hideHint=!points;if(!points&&active)closeDetails();legendControls();draw();if($('points'))$('points').checked=points;sync();break;
  case 'legend':legend=!legend;legendControls();draw();sync();break;
  case 'export':picture();break;
  case 'plus':zoom(z*1.55);sync();break;
  case 'minus':zoom(z/1.55);sync();break;
  case 'fit':active=profile='';returnView=null;home();paint();break;
  case 'resetmap':active=profile='';returnView=null;roads=parks=points=hideHint=false;water=labels=true;palette='heat';band=-1;home();paint();break;
 }
}
function change(e){
 let v=e.target.value,on=e.target.checked;
 switch(e.target.id){
 case 'ward':ward=v;return filteredChange();
 case 'aff':aff=v;return filteredChange();
 case 'lang':lang=v;return filteredChange();
 case 'address':address=on;return filteredChange();
 case 'inperson':inperson=on;return filteredChange();
 case 'kind':kind=v;return filteredChange();
 case 'order':churchSort=[+v,v==='5'?-1:1];filterRows();renderList();if(mode==='table')compareTable();sync();return;
 case 'metric':if(v==='off'){wcol=false;band=-1;break}wcol=true;return switchLayer(v);
 case 'palette':palette=v;break;
 case 'countryTable':case 'country':country=v;band=-1;if(mode==='table'){wardSort=[6,-1];layer='nation'}break;
 case 'basemap':roads=parks=v==='detail';break;
 case 'points':points=on;hideHint=!on;if(!points&&active)closeDetails();break;
 case 'labels':labels=on;break;
 case 'parks':parks=on;break;
 case 'roads':roads=on;break;
 case 'water':water=on;break;
 default:return
 }
 paint();if(mobile()&&mode==='map')window.scrollTo(0,0)
}
function attach(){
 document.addEventListener('click',action);document.addEventListener('change',change);
 document.addEventListener('input',e=>{
  if(e.target.id!=='query')return;query=e.target.value;limit=40;
  if(active||profile){active=profile='';returnView=null;showDetails()}
  if(query){points=true;hideHint=false}
  home();filterRows();if(panel!=='c'){panel='c';document.body.dataset.panel=panel;document.querySelectorAll('[data-act="panel"]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.panel===panel)))}renderPanel();renderList();suggest();if(mode==='table')compareTable();legendControls();draw();sync()
 });
 document.addEventListener('pointerdown',e=>{if(!e.target.closest('#find'))hideSuggest()});
 document.addEventListener('focusin',e=>{if(!e.target.closest('#find'))hideSuggest();else if(e.target.id==='query'&&query)suggest()});
 document.addEventListener('keydown',e=>{
  if($('modal').open)return;
  if(e.key==='Escape'){if(!$('suggest').hidden){hideSuggest();$('query').blur()}else if(active||profile)closeDetails();else if(mode!=='map')navigate('map')}
  if(e.target.id==='query'&&e.key==='Enter'){e.preventDefault();const first=$('suggest').querySelector('button');if(first)first.click()}
  if(e.target.closest('#find')&&!$('suggest').hidden&&['ArrowDown','ArrowUp'].includes(e.key)){e.preventDefault();let items=[$('query'),...$('suggest').querySelectorAll('button')],idx=items.indexOf(e.target);items[(idx+(e.key==='ArrowUp'?-1:1)+items.length)%items.length].focus()}
 });
 $('results').onmouseover=e=>{if(mobile())return;let el=e.target.closest('[data-church],[data-profile]');hot=el?.dataset.church||'';hover=el?.dataset.profile||'';requestDraw()};
 $('results').onmouseleave=()=>{hot=hover='';requestDraw()};
 $('modal').onclick=e=>{if(e.target===$('modal')){let r=$('modal').getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)$('modal').close()}};
 gestures();new ResizeObserver(mapSize).observe($('map'));
 matchMedia('(max-width:820px)').addEventListener('change',()=>{legend=!mobile();paint()});window.addEventListener('hashchange',restore)
}

let ctxState=0;
async function loadContext(){
 if(ctxState)return;ctxState=1;
 try{const c=await file('context.json');for(let key of ['main','secondary','parks'])os[key]=new Path2D(c[key]);ctxState=2;draw()}
 catch{ctxState=0;roads=parks=false;notify(t('Street and park layers unavailable','道路と公園の読み込みに失敗しました'));paint()}
}
async function start(){
 let [d,geo,outer]=await Promise.all(['tokyo.json?v=5','wards.json','surroundings.json'].map(file));
 D=d;W=D.wards;C=D.churches;S=D.services;
 for(const c of C)servicesByChurch.set(c.id,[]);
 for(const s of S)servicesByChurch.get(s.church_id)?.push(s);
 W.forEach((w,i)=>{w.x=xpix(coords[i][0]);w.y=ypix(coords[i][1]);paths[w.code]=pathOf(geo[w.code])});
 land=Object.values(outer).map(pathOf);
 C.forEach(c=>{c.x=xpix(c.lng);c.y=ypix(c.lat);let w=wby(c.ward_code);c.search=normalize([c.id,c.name_en,c.name_ja,c.neighbourhood_ja,c.town,c.address_ja,c.tradition,trad(c.tradition),w.ward_en,w.ward_ja,c.affiliation,...groups[c.affiliation].slice(0,2),c.postcode,c.listed_access,c.id==='O001'?'Nikolai Do ニコライ堂':c.id==='C001'?'Kojimachi 麹町 聖イグナチオ':c.id==='P002'?'Korean':c.id==='P003'?'Okubo':''].join('|'))});
 restore();attach();$('busy').hidden=true;
 file('water.json').then(c=>{os.water=new Path2D(c.water);draw()}).catch(()=>{});
 if(roads||parks)loadContext();
}
start().catch(e=>{console.error(e);$('busy').hidden=false;$('busy').innerHTML='<button class="box" onclick="location.reload()">Reload map · 再読み込み</button>'})