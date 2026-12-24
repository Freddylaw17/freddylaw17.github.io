"""Mission-reader additions for churchmaps.org city pages (24 Dec 2026).

From the mission-reader journey review of 24 Dec 2026: a reader who comes to a city map
to see where the need is should see how many people are affected, not only rates, and
should be able to find an area by name. This injects one <style id="missionfix"> and one
<script id="missionfix-js"> block into each template page given on the command line
(pages built from the shared openNta template whose `beyond` measure is a 15-minute walk).
Idempotent: an older copy of the block is removed first, so re-run it after a page is rebuilt.

Adds, in the page language:
 1. A one-line city summary above the yellow notice: residents, and how many of them
    (number and share) have no church on this map within a 15-minute walk, with the
    reminder that unlisted congregations make the true number lower. On maps that show only
    public church buildings (coverage "public" in tools/home_cities.json) it says so.
    Figures are summed from the page's own area data (population x share beyond walk).
 2. On every area card: about how many residents there have no church on this map within a
    15-minute walk, and the area's rank among all areas by that number (1 = most people).
    The Church Presence Gap Index ranks rates; this ranks people, so large areas are not hidden.
 3. Area names in the church search: typing 3+ letters of an area's name shows up to 5
    matching areas under the search box; choosing one opens its card and zooms to it.

It never adds estimates of Christians, private gatherings or anything not already in the
page's data. Pages without the openNta template or without `beyond` are skipped.
Check: node tests/mission_check.js
Usage: python3 tools/mission_fix.py path/to/index.html [...]
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# {pop} residents, {n} people beyond walk, {p} share, {r} rank, {t} number of areas
T = {
 'en': dict(
  sum='About {pop} people live here. {n} of them ({p}) have no church on this map within a 15-minute walk. Many congregations are not listed, so the true number is likely lower.',
  sumpub='About {pop} people live here. This map shows only public church buildings: {n} residents ({p}) live more than a 15-minute walk from one.',
  card='About {n} residents here have no church on this map within a 15-minute walk.',
  rank='By number of people, {r} of {t} areas (1 = most).',
  areas='Areas', mil='million'),
 'fr': dict(
  sum='Environ {pop} habitants. {n} d’entre eux ({p}) n’ont aucune église de cette carte à 15 minutes à pied. Beaucoup d’assemblées ne sont pas répertoriées : le chiffre réel est sans doute plus bas.',
  sumpub='Environ {pop} habitants. Cette carte ne montre que les églises publiques : {n} habitants ({p}) vivent à plus de 15 minutes à pied de l’une d’elles.',
  card='Ici, environ {n} habitants n’ont aucune église de cette carte à 15 minutes à pied.',
  rank='En nombre de personnes : {r}e sur {t} secteurs (1 = le plus).',
  areas='Secteurs', mil='millions'),
 'es': dict(
  sum='Aquí viven unos {pop} habitantes. {n} de ellos ({p}) no tienen ninguna iglesia de este mapa a 15 minutos a pie. Muchas congregaciones no figuran, así que la cifra real probablemente es menor.',
  sumpub='Aquí viven unos {pop} habitantes. Este mapa muestra solo templos públicos: {n} habitantes ({p}) viven a más de 15 minutos a pie de uno.',
  card='Aquí, unos {n} habitantes no tienen ninguna iglesia de este mapa a 15 minutos a pie.',
  rank='Por número de personas: {r} de {t} zonas (1 = más).',
  areas='Zonas', mil='millones'),
 'pt': dict(
  sum='Vivem aqui cerca de {pop} pessoas. {n} delas ({p}) não têm nenhuma igreja deste mapa a 15 minutos a pé. Muitas congregações não estão listadas, por isso o número real é provavelmente menor.',
  sumpub='Vivem aqui cerca de {pop} pessoas. Este mapa mostra apenas igrejas públicas: {n} residentes ({p}) vivem a mais de 15 minutos a pé de uma.',
  card='Aqui, cerca de {n} residentes não têm nenhuma igreja deste mapa a 15 minutos a pé.',
  rank='Por número de pessoas: {r} de {t} áreas (1 = mais).',
  areas='Áreas', mil='milhões'),
 'it': dict(
  sum='Vi abitano circa {pop} persone. {n} di loro ({p}) non hanno alcuna chiesa di questa mappa entro 15 minuti a piedi. Molte comunità non sono elencate, quindi il numero reale è probabilmente più basso.',
  sumpub='Vi abitano circa {pop} persone. Questa mappa mostra solo chiese pubbliche: {n} residenti ({p}) vivono a più di 15 minuti a piedi da una.',
  card='Qui circa {n} residenti non hanno alcuna chiesa di questa mappa entro 15 minuti a piedi.',
  rank='Per numero di persone: {r}ª di {t} zone (1 = più persone).',
  areas='Zone', mil='milioni'),
 'nl': dict(
  sum='Hier wonen ongeveer {pop} mensen. {n} van hen ({p}) hebben geen kerk van deze kaart binnen 15 minuten lopen. Veel gemeenten staan er niet op, dus het echte aantal is waarschijnlijk lager.',
  sumpub='Hier wonen ongeveer {pop} mensen. Deze kaart toont alleen openbare kerkgebouwen: {n} inwoners ({p}) wonen meer dan 15 minuten lopen van een kerk.',
  card='Hier hebben ongeveer {n} inwoners geen kerk van deze kaart binnen 15 minuten lopen.',
  rank='Naar aantal mensen: {r} van {t} gebieden (1 = meeste).',
  areas='Gebieden', mil='miljoen'),
 'sw': dict(
  sum='Takriban watu {pop} wanaishi hapa. {n} kati yao ({p}) hawana kanisa lililo kwenye ramani hii ndani ya mwendo wa dakika 15. Makusanyiko mengi hayajaorodheshwa, kwa hiyo idadi halisi huenda ni ndogo zaidi.',
  sumpub='Takriban watu {pop} wanaishi hapa. Ramani hii inaonyesha majengo ya makanisa ya umma tu: wakazi {n} ({p}) wanaishi zaidi ya mwendo wa dakika 15 kutoka kwa moja.',
  card='Hapa, takriban wakazi {n} hawana kanisa lililo kwenye ramani hii ndani ya mwendo wa dakika 15.',
  rank='Kwa idadi ya watu: {r} kati ya maeneo {t} (1 = wengi zaidi).',
  areas='Maeneo', mil='milioni'),
 'ar': dict(
  sum='يعيش هنا نحو {pop} نسمة. {n} منهم ({p}) لا توجد كنيسة على هذه الخريطة على مسافة 15 دقيقة سيرًا منهم. كثير من الجماعات غير مدرجة، لذا فالعدد الحقيقي أقل على الأرجح.',
  sumpub='يعيش هنا نحو {pop} نسمة. تعرض هذه الخريطة مباني الكنائس العامة فقط: يعيش {n} من السكان ({p}) على مسافة تزيد على 15 دقيقة سيرًا من أقربها.',
  card='هنا، لا توجد كنيسة على هذه الخريطة على مسافة 15 دقيقة سيرًا من نحو {n} من السكان.',
  rank='بحسب عدد الأشخاص: {r} من {t} منطقة (1 = الأكثر).',
  areas='المناطق', mil='مليون'),
 'he': dict(
  sum='חיים כאן כ־{pop} תושבים. ל־{n} מהם ({p}) אין כנסייה מהמפה במרחק הליכה של 15 דקות. קהילות רבות אינן ברשימה, ולכן המספר האמיתי כנראה נמוך יותר.',
  sumpub='חיים כאן כ־{pop} תושבים. המפה מציגה רק מבני כנסייה ציבוריים: {n} תושבים ({p}) גרים במרחק של יותר מ־15 דקות הליכה מאחד מהם.',
  card='כאן, לכ־{n} תושבים אין כנסייה מהמפה במרחק הליכה של 15 דקות.',
  rank='לפי מספר האנשים: {r} מתוך {t} אזורים (1 = הכי הרבה).',
  areas='אזורים', mil='מיליון'),
 'am': dict(
  sum='እዚህ ወደ {pop} ሰዎች ይኖራሉ። ከእነዚህ ውስጥ {n} ({p}) በ15 ደቂቃ የእግር መንገድ ውስጥ በዚህ ካርታ ላይ ያለ ቤተ ክርስቲያን የላቸውም። ብዙ ጉባኤዎች ስላልተዘረዘሩ ትክክለኛው ቁጥር ከዚህ ያነሰ ሊሆን ይችላል።',
  sumpub='እዚህ ወደ {pop} ሰዎች ይኖራሉ። ይህ ካርታ የሕዝብ ቤተ ክርስቲያን ሕንፃዎችን ብቻ ያሳያል፤ {n} ነዋሪዎች ({p}) ከአንዱ ከ15 ደቂቃ የእግር መንገድ በላይ ርቀው ይኖራሉ።',
  card='እዚህ ወደ {n} ነዋሪዎች በ15 ደቂቃ የእግር መንገድ ውስጥ በዚህ ካርታ ላይ ያለ ቤተ ክርስቲያን የላቸውም።',
  rank='በሰዎች ቁጥር፦ ከ{t} አካባቢዎች {r}ኛ (1 = ብዙ)።',
  areas='አካባቢዎች', mil='ሚሊዮን'),
 'th': dict(
  sum='มีผู้อยู่อาศัยประมาณ {pop} คน ในจำนวนนี้ {n} คน ({p}) ไม่มีคริสตจักรบนแผนที่นี้ภายในระยะเดิน 15 นาที คริสตจักรจำนวนมากยังไม่อยู่ในรายการ ตัวเลขจริงจึงน่าจะต่ำกว่านี้',
  sumpub='มีผู้อยู่อาศัยประมาณ {pop} คน แผนที่นี้แสดงเฉพาะอาคารคริสตจักรสาธารณะ ผู้อยู่อาศัย {n} คน ({p}) อยู่ไกลจากอาคารเหล่านี้เกินระยะเดิน 15 นาที',
  card='ที่นี่มีผู้อยู่อาศัยประมาณ {n} คนที่ไม่มีคริสตจักรบนแผนที่นี้ภายในระยะเดิน 15 นาที',
  rank='ตามจำนวนคน: อันดับ {r} จาก {t} พื้นที่ (1 = มากที่สุด)',
  areas='พื้นที่', mil='ล้าน'),
 'de': dict(
  sum='Hier leben etwa {pop} Menschen. {n} von ihnen ({p}) haben keine Kirche dieser Karte in 15 Gehminuten. Viele Gemeinden sind nicht erfasst, die wahre Zahl ist daher wohl kleiner.',
  sumpub='Hier leben etwa {pop} Menschen. Diese Karte zeigt nur öffentliche Kirchengebäude: {n} Einwohner ({p}) wohnen mehr als 15 Gehminuten von einem entfernt.',
  card='Hier haben etwa {n} Einwohner keine Kirche dieser Karte in 15 Gehminuten.',
  rank='Nach Zahl der Menschen: Platz {r} von {t} Gebieten (1 = die meisten).',
  areas='Gebiete', mil='Millionen'),
 'ru': dict(
  sum='Здесь живёт около {pop} человек. У {n} из них ({p}) нет церкви с этой карты в 15 минутах ходьбы. Многие общины не учтены, поэтому настоящее число, вероятно, меньше.',
  sumpub='Здесь живёт около {pop} человек. На карте только открытые церковные здания: {n} жителей ({p}) живут дальше 15 минут ходьбы от ближайшего.',
  card='Здесь примерно у {n} жителей нет церкви с этой карты в 15 минутах ходьбы.',
  rank='По числу людей: {r} из {t} районов (1 = больше всего).',
  areas='Районы', mil='млн'),
 'uk': dict(
  sum='Тут мешкає близько {pop} осіб. У {n} з них ({p}) немає церкви з цієї мапи в межах 15 хвилин пішки. Багато громад не внесено, тож справжнє число, імовірно, менше.',
  sumpub='Тут мешкає близько {pop} осіб. На мапі лише відкриті церковні будівлі: {n} мешканців ({p}) живуть далі ніж 15 хвилин пішки від найближчої.',
  card='Тут приблизно {n} мешканців не мають церкви з цієї мапи в межах 15 хвилин пішки.',
  rank='За кількістю людей: {r} з {t} районів (1 = найбільше).',
  areas='Райони', mil='млн'),
 'el': dict(
  sum='Εδώ ζουν περίπου {pop} άνθρωποι. {n} από αυτούς ({p}) δεν έχουν εκκλησία αυτού του χάρτη σε 15 λεπτά με τα πόδια. Πολλές κοινότητες δεν είναι καταγεγραμμένες, οπότε ο πραγματικός αριθμός είναι μάλλον μικρότερος.',
  sumpub='Εδώ ζουν περίπου {pop} άνθρωποι. Ο χάρτης δείχνει μόνο δημόσια κτίρια εκκλησιών: {n} κάτοικοι ({p}) ζουν πάνω από 15 λεπτά με τα πόδια από ένα.',
  card='Εδώ περίπου {n} κάτοικοι δεν έχουν εκκλησία αυτού του χάρτη σε 15 λεπτά με τα πόδια.',
  rank='Κατά αριθμό ανθρώπων: {r} από {t} περιοχές (1 = οι περισσότεροι).',
  areas='Περιοχές', mil='εκατ.'),
 'ro': dict(
  sum='Aici locuiesc aproximativ {pop} de oameni. {n} dintre ei ({p}) nu au nicio biserică de pe această hartă la 15 minute de mers pe jos. Multe comunități nu sunt listate, deci numărul real este probabil mai mic.',
  sumpub='Aici locuiesc aproximativ {pop} de oameni. Harta arată doar clădiri publice de biserică: {n} locuitori ({p}) stau la peste 15 minute de mers pe jos de una.',
  card='Aici, aproximativ {n} locuitori nu au nicio biserică de pe această hartă la 15 minute de mers pe jos.',
  rank='După numărul de oameni: {r} din {t} zone (1 = cei mai mulți).',
  areas='Zone', mil='milioane'),
 'hu': dict(
  sum='Itt mintegy {pop} ember él. Közülük {n} főnek ({p}) nincs a térképen szereplő temploma 15 perces sétán belül. Sok gyülekezet nem szerepel a listán, így a valós szám valószínűleg kisebb.',
  sumpub='Itt mintegy {pop} ember él. A térkép csak nyilvános templomépületeket mutat: {n} lakos ({p}) 15 perces sétánál messzebb lakik a legközelebbitől.',
  card='Itt mintegy {n} lakosnak nincs a térképen szereplő temploma 15 perces sétán belül.',
  rank='Az emberek száma szerint: {t} terület közül {r}. (1 = a legtöbb).',
  areas='Területek', mil='millió'),
 'da': dict(
  sum='Her bor omkring {pop} mennesker. {n} af dem ({p}) har ingen kirke fra dette kort inden for 15 minutters gang. Mange menigheder er ikke med, så det reelle tal er sandsynligvis lavere.',
  sumpub='Her bor omkring {pop} mennesker. Kortet viser kun offentlige kirkebygninger: {n} indbyggere ({p}) bor mere end 15 minutters gang fra en.',
  card='Her har omkring {n} indbyggere ingen kirke fra dette kort inden for 15 minutters gang.',
  rank='Efter antal mennesker: {r} af {t} områder (1 = flest).',
  areas='Områder', mil='mio.'),
 'nb': dict(
  sum='Her bor rundt {pop} mennesker. {n} av dem ({p}) har ingen kirke fra dette kartet innen 15 minutters gange. Mange menigheter er ikke med, så det reelle tallet er trolig lavere.',
  sumpub='Her bor rundt {pop} mennesker. Kartet viser bare offentlige kirkebygg: {n} innbyggere ({p}) bor mer enn 15 minutters gange fra ett.',
  card='Her har rundt {n} innbyggere ingen kirke fra dette kartet innen 15 minutters gange.',
  rank='Etter antall mennesker: {r} av {t} områder (1 = flest).',
  areas='Områder', mil='mill.'),
 'sv': dict(
  sum='Här bor omkring {pop} människor. {n} av dem ({p}) har ingen kyrka från den här kartan inom 15 minuters promenad. Många församlingar saknas, så det verkliga antalet är troligen lägre.',
  sumpub='Här bor omkring {pop} människor. Kartan visar bara offentliga kyrkobyggnader: {n} invånare ({p}) bor mer än 15 minuters promenad från en.',
  card='Här har omkring {n} invånare ingen kyrka från den här kartan inom 15 minuters promenad.',
  rank='Efter antal människor: {r} av {t} områden (1 = flest).',
  areas='Områden', mil='miljoner'),
 'fi': dict(
  sum='Täällä asuu noin {pop} ihmistä. Heistä {n} ({p}) asuu yli 15 minuutin kävelymatkan päässä tämän kartan kirkoista. Monia seurakuntia puuttuu, joten todellinen luku on luultavasti pienempi.',
  sumpub='Täällä asuu noin {pop} ihmistä. Kartalla ovat vain julkiset kirkkorakennukset: {n} asukasta ({p}) asuu yli 15 minuutin kävelymatkan päässä niistä.',
  card='Täällä noin {n} asukasta asuu yli 15 minuutin kävelymatkan päässä tämän kartan kirkoista.',
  rank='Ihmisten määrän mukaan: {r}. / {t} aluetta (1 = eniten).',
  areas='Alueet', mil='miljoonaa'),
 'cs': dict(
  sum='Žije zde asi {pop} lidí. {n} z nich ({p}) nemá žádný kostel z této mapy do 15 minut chůze. Mnoho sborů chybí, takže skutečné číslo je nejspíš nižší.',
  sumpub='Žije zde asi {pop} lidí. Mapa ukazuje jen veřejné kostely: {n} obyvatel ({p}) bydlí dál než 15 minut chůze od nejbližšího.',
  card='Zde asi {n} obyvatel nemá žádný kostel z této mapy do 15 minut chůze.',
  rank='Podle počtu lidí: {r}. z {t} oblastí (1 = nejvíce).',
  areas='Oblasti', mil='mil.'),
 'pl': dict(
  sum='Mieszka tu około {pop} osób. {n} z nich ({p}) nie ma żadnego kościoła z tej mapy w zasięgu 15 minut pieszo. Wielu wspólnot brakuje, więc prawdziwa liczba jest zapewne mniejsza.',
  sumpub='Mieszka tu około {pop} osób. Mapa pokazuje tylko publiczne budynki kościołów: {n} mieszkańców ({p}) mieszka dalej niż 15 minut pieszo od najbliższego.',
  card='Tutaj około {n} mieszkańców nie ma żadnego kościoła z tej mapy w zasięgu 15 minut pieszo.',
  rank='Według liczby osób: {r}. z {t} obszarów (1 = najwięcej).',
  areas='Obszary', mil='mln'),
 'id': dict(
  sum='Sekitar {pop} orang tinggal di sini. {n} di antaranya ({p}) tidak punya gereja di peta ini dalam 15 menit jalan kaki. Banyak jemaat belum tercatat, jadi angka sebenarnya mungkin lebih kecil.',
  sumpub='Sekitar {pop} orang tinggal di sini. Peta ini hanya menampilkan gedung gereja publik: {n} penduduk ({p}) tinggal lebih dari 15 menit jalan kaki dari salah satunya.',
  card='Di sini sekitar {n} penduduk tidak punya gereja di peta ini dalam 15 menit jalan kaki.',
  rank='Menurut jumlah orang: {r} dari {t} wilayah (1 = terbanyak).',
  areas='Wilayah', mil='juta'),
 'zh-Hant': dict(
  sum='約有 {pop} 人居住於此，其中 {n} 人（{p}）步行約 15 分鐘內沒有本地圖上的教會。許多教會未被收錄，實際人數應較低。',
  sumpub='約有 {pop} 人居住於此。本地圖只顯示公開的教堂建築：{n} 名居民（{p}）距最近一座步行超過 15 分鐘。',
  card='此區約有 {n} 名居民步行約 15 分鐘內沒有本地圖上的教會。',
  rank='按人數排名：{t} 個地區中第 {r} 位（1 = 最多）。',
  areas='地區', mil='萬'),
}

CSS = """<style id="missionfix">
.mf-sum{margin:0;padding:8px 18px;font-size:14px;line-height:1.4;font-weight:600;background:var(--panel,#fff);border-bottom:1px solid var(--line,#e2e2ea)}
.mf-line{margin:6px 0 10px;font-size:14px;line-height:1.4}
.mf-line small{display:block;color:var(--muted,#555);font-size:13px}
.mf-areas{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:6px 0 2px;font-size:13px}
.mf-areas[hidden]{display:none}
.mf-areas b{font-weight:700}
@media (max-width:860px){.mf-sum{font-size:13px;font-weight:500;padding:6px 12px;line-height:1.35}}
.mf-areas button{border:1px solid var(--line,#ccc);background:var(--panel,#fff);border-radius:999px;padding:6px 10px;min-height:32px;font:inherit;cursor:pointer;color:var(--accent,#2a2a8a)}
</style>"""

JS = r"""<script id="missionfix-js">
(function(){
 if(typeof D==='undefined'||!D.nta||!D.nta.features||typeof openNta!=='function')return;
 var T=__T__,PUB=__PUB__,lang=document.documentElement.lang||'en',t=T[lang]||T[lang.split('-')[0]]||T.en;
 var nf=new Intl.NumberFormat(lang),pf=new Intl.NumberFormat(lang,{style:'percent',maximumFractionDigits:0});
 function rnd(x){return x>=100000?Math.round(x/1000)*1000:x>=1000?Math.round(x/100)*100:Math.round(x/10)*10}
 function big(x){if(t.mil==='萬')return x>=1e5?nf.format(Math.round(x/1e4))+'萬':nf.format(rnd(x));return x>=1e6?new Intl.NumberFormat(lang,{maximumFractionDigits:2}).format(x/1e6)+'\u00a0'+t.mil:nf.format(rnd(x))}
 var FIX={es:[/(millones) (habitantes|de ellos)/,'$1 de $2'],pt:[/(milhões) (pessoas)/,'$1 de $2'],it:[/(milioni) (persone)/,'$1 di $2'],fr:[/(millions) habitants/,'$1 d’habitants']};
 function f(s,o){s=s.replace(/\{(\w+)\}/g,function(_,k){return o[k]});var x=FIX[lang.split('-')[0]];if(x)s=s.replace(new RegExp(x[0].source,'g'),x[1]).replace(/millones de de/g,'millones de');return s}
 function pct(v){return new Intl.NumberFormat(lang,{style:'percent',maximumFractionDigits:v<0.01?1:0}).format(v)}
 var A=D.nta.features.map(function(x){return x.properties}),pop=0,bey=0,R=[];
 A.forEach(function(p){var m=p.m||{};if(!m.pop||!m.beyond||m.pop[0]==null||m.beyond[0]==null)return;
  pop+=m.pop[0];var b=m.pop[0]*m.beyond[0]/100;bey+=b;if(p.res!==false){p.__mfb=b;R.push(p)}});
 if(!pop||!R.length)return;
 R.sort(function(a,b){return b.__mfb-a.__mfb});R.forEach(function(p,i){p.__mfr=i+1});
 window.__missionfix={pop:pop,beyond:bey,areas:R.length,top:R.slice(0,5).map(function(p){return [p.n,Math.round(p.__mfb)]})};
 // 1. city summary above the notice
 var no=document.querySelector('.notice');
 if(no&&!document.querySelector('.mf-sum')){var s=document.createElement('p');s.className='mf-sum';
  s.textContent=f(PUB?t.sumpub:t.sum,{pop:big(pop),n:big(bey),p:pct(bey/pop)});no.parentNode.insertBefore(s,no)}
 // 2. area card line
 var o=openNta;openNta=function(n,l){var r=o.apply(this,arguments);try{
  if(n&&n.__mfr){var c=document.getElementById('card'),h=c&&c.querySelector('h2');
   if(h&&!c.querySelector('.mf-line')){var p=document.createElement('p');p.className='mf-line';
    p.textContent=f(t.card,{n:nf.format(rnd(n.__mfb))});var sm=document.createElement('small');sm.textContent=f(t.rank,{r:nf.format(n.__mfr),t:nf.format(R.length)});p.appendChild(sm);
    var ref=h.nextElementSibling&&h.nextElementSibling.classList.contains('refline')?h.nextElementSibling:h;ref.parentNode.insertBefore(p,ref.nextSibling)}}}catch(e){}return r};
 // 3. area names in the search
 var q=document.getElementById('q');if(!q)return;
 var box=document.createElement('div');box.className='mf-areas';box.hidden=true;box.setAttribute('aria-live','polite');
 (q.closest('label,.search,.srch')||q).insertAdjacentElement('afterend',box);
 var norm=function(s){return String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()};
 var N=A.filter(function(p){return p.n}).map(function(p){return [norm(p.n),p]});
 q.addEventListener('input',function(){var v=norm(q.value.trim());box.innerHTML='';
  if(v.length<3){box.hidden=true;return}
  var hit=N.filter(function(x){return x[0].indexOf(v)===0}).concat(N.filter(function(x){return x[0].indexOf(v)>0})).slice(0,5);
  if(!hit.length){box.hidden=true;return}
  var b=document.createElement('b');b.textContent=t.areas+':';box.appendChild(b);
  hit.forEach(function(x){var p=x[1],bt=document.createElement('button');bt.type='button';bt.textContent=p.n+(p.b?' · '+p.b:'');
   bt.onclick=function(){var lay=null;map.eachLayer(function(l){if(l.feature&&l.feature.properties===p)lay=l});
    if(!lay)return;openNta(p,lay);var z=document.getElementById('zoomnta');if(z)z.click();else if(lay.getBounds)map.fitBounds(lay.getBounds(),{padding:[30,30]})};
   box.appendChild(bt)});box.hidden=false});
})();
</script>"""


def coverage(path):
    rel = os.path.relpath(os.path.abspath(path), ROOT).split(os.sep)[0]
    try:
        c = json.load(open(os.path.join(ROOT, 'tools', 'home_cities.json')))
        return (c.get(rel) or {}).get('coverage')
    except Exception:
        return None


def fix(path):
    s = open(path, encoding='utf-8').read()
    m = re.search(r"\bbeyond\s*:\s*\[\s*[\"']([^\"']*)", s)
    if 'function openNta(' not in s or not m or '15' not in m.group(1):
        print('skip (no walking-access template):', path); return False
    s = re.sub(r'<style id="missionfix">.*?</style>\s*', '', s, flags=re.S)
    s = re.sub(r'<script id="missionfix-js">.*?</script>\s*', '', s, flags=re.S)
    js = JS.replace('__T__', json.dumps(T, ensure_ascii=False)).replace('__PUB__', 'true' if coverage(path) == 'public' else 'false')
    s = s.replace('</head>', CSS + '\n</head>', 1)
    i = s.rfind('</body>')
    s = s[:i] + js + '\n' + s[i:]
    open(path, 'w', encoding='utf-8').write(s)
    print('ok:', path); return True


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for p in sys.argv[1:]:
        fix(p)
