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
 4. Under the summary, "Use this map": a printable prayer sheet (the summary, the 10 areas with most
    people beyond a walk and, where the map has them, the 10 most stable high-gap areas, one line of
    prayer and the source), a link to the map's key facts and data, and the map's own correction form.
    Maps that show only public church buildings get the data link only (no prayer sheet, no form).
 3. Area names in the church search: typing 3+ letters of an area's name shows up to 5
    matching areas under the search box; choosing one opens its card and zooms to it.

It never adds estimates of Christians, private gatherings or anything not already in the
page's data. Pages without the openNta template or without `beyond` are skipped.
Check: node tests/mission_check.js
Usage: python3 tools/mission_fix.py path/to/index.html [...]
"""
import html, json, os, re, sys, urllib.parse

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

# "Use this map" row and prayer sheet (added 24 Dec 2026, phase 2-3 of the review)
U = {
 'en': dict(use='Use this map:', pray='Prayer sheet', data='Data and key facts', fix='Report a missing church', title='Praying for {city}', far='Areas where most people live far from a church', gap='Areas with the largest church presence gap', abt='about {n} people', pr='Pray for the people of these areas, for the churches nearest to them, and for those planning new work among them.', note='Figures from churchmaps.org, a sourced directory, not a census. Many congregations are not listed.', print='Print', close='Close'),
 'fr': dict(use='Utiliser cette carte :', pray='Fiche de prière', data='Données et chiffres clés', fix='Signaler une église manquante', title='Prier pour {city}', far='Secteurs où le plus de gens vivent loin d’une église', gap='Secteurs où l’écart de présence d’Église est le plus grand', abt='environ {n} personnes', pr='Priez pour les habitants de ces secteurs, pour les églises les plus proches et pour ceux qui préparent une œuvre nouvelle parmi eux.', note='Chiffres de churchmaps.org, un répertoire sourcé, pas un recensement. Beaucoup d’assemblées ne sont pas répertoriées.', print='Imprimer', close='Fermer'),
 'es': dict(use='Usar este mapa:', pray='Hoja de oración', data='Datos y cifras clave', fix='Avisar de una iglesia que falta', title='Orar por {city}', far='Zonas donde más personas viven lejos de una iglesia', gap='Zonas con la mayor brecha de presencia de iglesias', abt='unas {n} personas', pr='Oren por la gente de estas zonas, por las iglesias más cercanas y por quienes preparan una obra nueva entre ellos.', note='Cifras de churchmaps.org, un directorio con fuentes, no un censo. Muchas congregaciones no figuran.', print='Imprimir', close='Cerrar'),
 'pt': dict(use='Usar este mapa:', pray='Folha de oração', data='Dados e números principais', fix='Indicar uma igreja em falta', title='Orar por {city}', far='Áreas onde mais pessoas vivem longe de uma igreja', gap='Áreas com a maior lacuna de presença de igrejas', abt='cerca de {n} pessoas', pr='Orem pelas pessoas destas áreas, pelas igrejas mais próximas e por quem prepara um novo trabalho entre elas.', note='Números de churchmaps.org, um diretório com fontes, não um censo. Muitas congregações não estão listadas.', print='Imprimir', close='Fechar'),
 'it': dict(use='Usa questa mappa:', pray='Scheda di preghiera', data='Dati e cifre chiave', fix='Segnala una chiesa mancante', title='Pregare per {city}', far='Zone dove più persone vivono lontano da una chiesa', gap='Zone con il maggiore divario di presenza di chiese', abt='circa {n} persone', pr='Pregate per gli abitanti di queste zone, per le chiese più vicine e per chi prepara una nuova opera fra loro.', note='Cifre da churchmaps.org, un elenco con fonti, non un censimento. Molte comunità non sono elencate.', print='Stampa', close='Chiudi'),
 'nl': dict(use='Gebruik deze kaart:', pray='Gebedsblad', data='Gegevens en kerncijfers', fix='Ontbrekende kerk melden', title='Bidden voor {city}', far='Gebieden waar de meeste mensen ver van een kerk wonen', gap='Gebieden met de grootste kloof in kerkelijke aanwezigheid', abt='ongeveer {n} mensen', pr='Bid voor de mensen in deze gebieden, voor de kerken die het dichtst bij hen staan en voor wie nieuw werk onder hen voorbereidt.', note='Cijfers van churchmaps.org, een lijst met bronnen, geen telling. Veel gemeenten staan er niet op.', print='Afdrukken', close='Sluiten'),
 'de': dict(use='Diese Karte nutzen:', pray='Gebetsblatt', data='Daten und Kennzahlen', fix='Fehlende Kirche melden', title='Gebet für {city}', far='Gebiete, in denen die meisten Menschen weit von einer Kirche entfernt wohnen', gap='Gebiete mit der größten Lücke an kirchlicher Präsenz', abt='etwa {n} Menschen', pr='Beten Sie für die Menschen in diesen Gebieten, für die nächstgelegenen Kirchen und für alle, die dort neue Arbeit vorbereiten.', note='Zahlen von churchmaps.org, ein Verzeichnis mit Quellen, keine Zählung. Viele Gemeinden sind nicht erfasst.', print='Drucken', close='Schließen'),
 'sw': dict(use='Tumia ramani hii:', pray='Karatasi ya maombi', data='Data na takwimu kuu', fix='Ripoti kanisa lililokosekana', title='Kuombea {city}', far='Maeneo ambako watu wengi zaidi wanaishi mbali na kanisa', gap='Maeneo yenye pengo kubwa zaidi la uwepo wa kanisa', abt='takriban watu {n}', pr='Ombea watu wa maeneo haya, makanisa yaliyo karibu nao, na wale wanaopanga kazi mpya miongoni mwao.', note='Takwimu kutoka churchmaps.org, orodha yenye vyanzo, si sensa. Makusanyiko mengi hayajaorodheshwa.', print='Chapisha', close='Funga'),
 'ar': dict(use='استخدم هذه الخريطة:', pray='ورقة صلاة', data='البيانات والأرقام الرئيسية', fix='أبلغ عن كنيسة غير مدرجة', title='الصلاة من أجل {city}', far='المناطق التي يعيش فيها أكبر عدد من الناس بعيدًا عن كنيسة', gap='المناطق ذات الفجوة الأكبر في حضور الكنيسة', abt='نحو {n} شخص', pr='صلّوا من أجل سكان هذه المناطق، ومن أجل الكنائس الأقرب إليهم، ومن أجل من يخططون لخدمة جديدة بينهم.', note='الأرقام من churchmaps.org، وهو دليل موثق المصادر وليس تعدادًا. كثير من الجماعات غير مدرجة.', print='طباعة', close='إغلاق'),
 'he': dict(use='שימוש במפה:', pray='דף תפילה', data='נתונים ועובדות עיקריות', fix='דיווח על כנסייה חסרה', title='תפילה למען {city}', far='אזורים שבהם הכי הרבה אנשים גרים רחוק מכנסייה', gap='אזורים עם הפער הגדול ביותר בנוכחות כנסייה', abt='כ־{n} אנשים', pr='התפללו למען תושבי האזורים האלה, למען הכנסיות הקרובות אליהם ולמען מי שמתכננים פעילות חדשה ביניהם.', note='הנתונים מ־churchmaps.org, מדריך עם מקורות ולא מפקד. קהילות רבות אינן ברשימה.', print='הדפסה', close='סגירה'),
 'am': dict(use='ይህን ካርታ ይጠቀሙ፦', pray='የጸሎት ገጽ', data='መረጃ እና ዋና ቁጥሮች', fix='ያልተዘረዘረ ቤተ ክርስቲያን ያሳውቁ', title='ለ{city} መጸለይ', far='ብዙ ሰዎች ከቤተ ክርስቲያን ርቀው የሚኖሩባቸው አካባቢዎች', gap='ትልቁ የቤተ ክርስቲያን መገኘት ክፍተት ያለባቸው አካባቢዎች', abt='ወደ {n} ሰዎች', pr='ለእነዚህ አካባቢዎች ሰዎች፣ ለአቅራቢያቸው ላሉ አብያተ ክርስቲያናት እና በመካከላቸው አዲስ ሥራ ለሚያቅዱ ጸልዩ።', note='ቁጥሮቹ ከchurchmaps.org ናቸው፤ ምንጭ ያለው ዝርዝር እንጂ ቆጠራ አይደለም። ብዙ ጉባኤዎች አልተዘረዘሩም።', print='አትም', close='ዝጋ'),
 'th': dict(use='ใช้แผนที่นี้:', pray='แผ่นอธิษฐาน', data='ข้อมูลและตัวเลขสำคัญ', fix='แจ้งคริสตจักรที่ขาดไป', title='อธิษฐานเพื่อ{city}', far='พื้นที่ที่มีคนอยู่ไกลจากคริสตจักรมากที่สุด', gap='พื้นที่ที่มีช่องว่างการมีอยู่ของคริสตจักรมากที่สุด', abt='ประมาณ {n} คน', pr='อธิษฐานเผื่อผู้คนในพื้นที่เหล่านี้ คริสตจักรที่อยู่ใกล้พวกเขา และผู้ที่กำลังวางแผนงานใหม่ในหมู่พวกเขา', note='ตัวเลขจาก churchmaps.org ซึ่งเป็นรายชื่อที่มีแหล่งอ้างอิง ไม่ใช่การสำรวจสำมะโน คริสตจักรจำนวนมากยังไม่อยู่ในรายการ', print='พิมพ์', close='ปิด'),
 'zh-Hant': dict(use='使用本地圖：', pray='禱告單', data='數據及要點', fix='通報遺漏的教會', title='為{city}禱告', far='最多居民遠離教會的地區', gap='教會存在差距最大的地區', abt='約 {n} 人', pr='為這些地區的居民、鄰近的教會，以及預備在他們當中展開新工作的人禱告。', note='數字來自 churchmaps.org，是有來源的名錄而非普查，許多教會未被收錄。', print='列印', close='關閉'),
 'ru': dict(use='Как использовать карту:', pray='Молитвенный листок', data='Данные и ключевые цифры', fix='Сообщить о пропущенной церкви', title='Молитва о городе {city}', far='Районы, где больше всего людей живут далеко от церкви', gap='Районы с наибольшим разрывом в присутствии церкви', abt='около {n} человек', pr='Молитесь о жителях этих районов, о ближайших к ним церквях и о тех, кто готовит среди них новое служение.', note='Цифры с churchmaps.org — справочник с источниками, а не перепись. Многие общины не учтены.', print='Печать', close='Закрыть'),
 'uk': dict(use='Як користуватися мапою:', pray='Молитовний листок', data='Дані та ключові цифри', fix='Повідомити про пропущену церкву', title='Молитва за місто {city}', far='Райони, де найбільше людей живуть далеко від церкви', gap='Райони з найбільшим розривом у присутності церкви', abt='близько {n} осіб', pr='Моліться за мешканців цих районів, за найближчі до них церкви і за тих, хто готує серед них нове служіння.', note='Цифри з churchmaps.org — довідник із джерелами, а не перепис. Багато громад не внесено.', print='Друк', close='Закрити'),
 'el': dict(use='Χρήση του χάρτη:', pray='Φύλλο προσευχής', data='Δεδομένα και βασικά στοιχεία', fix='Αναφορά εκκλησίας που λείπει', title='Προσευχή για {city}', far='Περιοχές όπου οι περισσότεροι ζουν μακριά από εκκλησία', gap='Περιοχές με το μεγαλύτερο κενό εκκλησιαστικής παρουσίας', abt='περίπου {n} άνθρωποι', pr='Προσευχηθείτε για τους κατοίκους αυτών των περιοχών, για τις πιο κοντινές εκκλησίες και για όσους ετοιμάζουν νέο έργο ανάμεσά τους.', note='Στοιχεία από το churchmaps.org, κατάλογος με πηγές, όχι απογραφή. Πολλές κοινότητες δεν είναι καταγεγραμμένες.', print='Εκτύπωση', close='Κλείσιμο'),
 'ro': dict(use='Folosește harta:', pray='Foaie de rugăciune', data='Date și cifre-cheie', fix='Semnalează o biserică lipsă', title='Rugăciune pentru {city}', far='Zone unde cei mai mulți oameni locuiesc departe de o biserică', gap='Zone cu cel mai mare decalaj de prezență a bisericii', abt='aproximativ {n} oameni', pr='Rugați-vă pentru oamenii din aceste zone, pentru bisericile cele mai apropiate și pentru cei care pregătesc o lucrare nouă printre ei.', note='Cifre de pe churchmaps.org, un registru cu surse, nu un recensământ. Multe comunități nu sunt listate.', print='Tipărește', close='Închide'),
 'hu': dict(use='A térkép használata:', pray='Imalap', data='Adatok és fő számok', fix='Hiányzó templom jelzése', title='Imádság ezért a városért: {city}', far='Területek, ahol a legtöbben laknak messze a templomtól', gap='Területek, ahol a legnagyobb a gyülekezeti jelenlét hiánya', abt='mintegy {n} ember', pr='Imádkozzatok e területek lakóiért, a hozzájuk legközelebbi gyülekezetekért, és azokért, akik új szolgálatot készítenek elő köztük.', note='Az adatok a churchmaps.org oldalról származnak: forrásokkal ellátott jegyzék, nem népszámlálás. Sok gyülekezet nem szerepel.', print='Nyomtatás', close='Bezárás'),
 'da': dict(use='Brug kortet:', pray='Bedeark', data='Data og nøgletal', fix='Meld en manglende kirke', title='Bøn for {city}', far='Områder hvor flest bor langt fra en kirke', gap='Områder med det største hul i kirkens tilstedeværelse', abt='omkring {n} mennesker', pr='Bed for menneskene i disse områder, for kirkerne nærmest dem og for dem, der forbereder nyt arbejde blandt dem.', note='Tal fra churchmaps.org, en kildebaseret oversigt, ikke en optælling. Mange menigheder er ikke med.', print='Udskriv', close='Luk'),
 'nb': dict(use='Bruk kartet:', pray='Bønneark', data='Data og nøkkeltall', fix='Meld fra om en kirke som mangler', title='Bønn for {city}', far='Områder der flest bor langt fra en kirke', gap='Områder med størst gap i kirkelig tilstedeværelse', abt='rundt {n} mennesker', pr='Be for menneskene i disse områdene, for kirkene nærmest dem og for dem som forbereder nytt arbeid blant dem.', note='Tall fra churchmaps.org, en kildebasert oversikt, ikke en telling. Mange menigheter er ikke med.', print='Skriv ut', close='Lukk'),
 'sv': dict(use='Använd kartan:', pray='Böneblad', data='Data och nyckeltal', fix='Anmäl en kyrka som saknas', title='Bön för {city}', far='Områden där flest bor långt från en kyrka', gap='Områden med störst lucka i kyrklig närvaro', abt='omkring {n} människor', pr='Be för människorna i dessa områden, för kyrkorna närmast dem och för dem som förbereder nytt arbete bland dem.', note='Siffror från churchmaps.org, en förteckning med källor, inte en räkning. Många församlingar saknas.', print='Skriv ut', close='Stäng'),
 'fi': dict(use='Käytä karttaa:', pray='Rukouslehti', data='Tiedot ja tunnusluvut', fix='Ilmoita puuttuvasta kirkosta', title='Rukous: {city}', far='Alueet, joilla eniten ihmisiä asuu kaukana kirkosta', gap='Alueet, joilla kirkon läsnäolon vaje on suurin', abt='noin {n} ihmistä', pr='Rukoilkaa näiden alueiden asukkaiden, heitä lähimpien seurakuntien ja heidän keskuuteensa uutta työtä valmistelevien puolesta.', note='Luvut churchmaps.org-sivustolta: lähteistetty luettelo, ei laskenta. Monia seurakuntia puuttuu.', print='Tulosta', close='Sulje'),
 'cs': dict(use='Jak mapu použít:', pray='Modlitební list', data='Data a klíčová čísla', fix='Nahlásit chybějící kostel', title='Modlitba za město {city}', far='Oblasti, kde nejvíce lidí bydlí daleko od kostela', gap='Oblasti s největší mezerou v přítomnosti církve', abt='asi {n} lidí', pr='Modlete se za obyvatele těchto oblastí, za nejbližší sbory a za ty, kdo mezi nimi připravují novou práci.', note='Čísla z churchmaps.org, seznam se zdroji, ne sčítání. Mnoho sborů chybí.', print='Tisk', close='Zavřít'),
 'pl': dict(use='Jak korzystać z mapy:', pray='Karta modlitwy', data='Dane i kluczowe liczby', fix='Zgłoś brakujący kościół', title='Modlitwa za {city}', far='Obszary, gdzie najwięcej ludzi mieszka daleko od kościoła', gap='Obszary z największą luką w obecności Kościoła', abt='około {n} osób', pr='Módlcie się za mieszkańców tych obszarów, za najbliższe im kościoły i za tych, którzy przygotowują wśród nich nową pracę.', note='Liczby z churchmaps.org, wykaz ze źródłami, a nie spis. Wielu wspólnot brakuje.', print='Drukuj', close='Zamknij'),
 'id': dict(use='Gunakan peta ini:', pray='Lembar doa', data='Data dan angka utama', fix='Laporkan gereja yang belum tercatat', title='Berdoa untuk {city}', far='Wilayah tempat paling banyak orang tinggal jauh dari gereja', gap='Wilayah dengan kesenjangan kehadiran gereja terbesar', abt='sekitar {n} orang', pr='Doakan warga di wilayah-wilayah ini, gereja-gereja terdekat, dan mereka yang merencanakan pelayanan baru di tengah mereka.', note='Angka dari churchmaps.org, daftar bersumber, bukan sensus. Banyak jemaat belum tercatat.', print='Cetak', close='Tutup'),
}
for _k, _v in U.items():
    T[_k].update(_v)

# Prayer sheet: residents on the gap list, one line on how each list is ranked, and the date of the
# figures (added 24 Dec 2026 after the church-leader content review: the index list put small areas
# first with no numbers, and a printed sheet had no date).
U2 = {
 'en': dict(res='{n} residents', farx='Ranked by the number of people with no church on this map within a 15-minute walk.', gapx='Ranked by the Church Presence Gap Index, which also weighs need and growth, so some of these areas have few residents.', asof='Figures as of {d}.'),
 'fr': dict(res='{n} habitants', farx='Classés selon le nombre de personnes sans église de cette carte à 15 minutes à pied.', gapx='Classés selon l’indice d’écart de présence d’Église, qui tient aussi compte des besoins et de la croissance : certains de ces secteurs comptent peu d’habitants.', asof='Chiffres au {d}.'),
 'es': dict(res='{n} habitantes', farx='Ordenadas por el número de personas sin ninguna iglesia de este mapa a 15 minutos a pie.', gapx='Ordenadas por el índice de brecha de presencia de iglesias, que también pondera la necesidad y el crecimiento, por lo que algunas de estas zonas tienen pocos habitantes.', asof='Cifras a {d}.'),
 'pt': dict(res='{n} residentes', farx='Ordenadas pelo número de pessoas sem nenhuma igreja deste mapa a 15 minutos a pé.', gapx='Ordenadas pelo índice de lacuna de presença de igrejas, que também pondera necessidade e crescimento, por isso algumas destas áreas têm poucos residentes.', asof='Números de {d}.'),
 'it': dict(res='{n} residenti', farx='In ordine di numero di persone senza alcuna chiesa di questa mappa entro 15 minuti a piedi.', gapx='In ordine di indice di divario di presenza di chiese, che considera anche bisogno e crescita: alcune di queste zone hanno pochi residenti.', asof='Dati al {d}.'),
 'nl': dict(res='{n} inwoners', farx='Gerangschikt naar het aantal mensen zonder kerk van deze kaart binnen 15 minuten lopen.', gapx='Gerangschikt naar de index voor kerkelijke aanwezigheid, die ook nood en groei meeweegt; sommige van deze gebieden hebben weinig inwoners.', asof='Cijfers per {d}.'),
 'de': dict(res='{n} Einwohner', farx='Geordnet nach der Zahl der Menschen ohne Kirche dieser Karte in 15 Gehminuten.', gapx='Geordnet nach dem Index der kirchlichen Präsenz, der auch Bedarf und Wachstum gewichtet; manche dieser Gebiete haben wenige Einwohner.', asof='Stand der Zahlen: {d}.'),
 'sw': dict(res='wakazi {n}', farx='Yamepangwa kwa idadi ya watu wasio na kanisa la ramani hii ndani ya mwendo wa dakika 15.', gapx='Yamepangwa kwa kipimo cha pengo la uwepo wa kanisa, kinachopima pia mahitaji na ukuaji, kwa hiyo baadhi ya maeneo haya yana wakazi wachache.', asof='Takwimu za tarehe {d}.'),
 'ar': dict(res='{n} نسمة', farx='مرتبة حسب عدد الأشخاص الذين لا توجد كنيسة على هذه الخريطة على مسافة 15 دقيقة سيرًا منهم.', gapx='مرتبة حسب مؤشر فجوة حضور الكنيسة، الذي يأخذ في الحسبان أيضًا الحاجة والنمو، لذا فبعض هذه المناطق قليل السكان.', asof='الأرقام حتى {d}.'),
 'he': dict(res='{n} תושבים', farx='מסודרים לפי מספר האנשים שאין להם כנסייה מהמפה במרחק הליכה של 15 דקות.', gapx='מסודרים לפי מדד הפער בנוכחות כנסייה, ששוקל גם צורך וגידול, ולכן בחלק מהאזורים האלה מעט תושבים.', asof='הנתונים נכונים ל־{d}.'),
 'am': dict(res='{n} ነዋሪዎች', farx='በ15 ደቂቃ የእግር መንገድ ውስጥ በዚህ ካርታ ላይ ያለ ቤተ ክርስቲያን በሌላቸው ሰዎች ቁጥር የተደረደሩ።', gapx='ፍላጎትንና እድገትንም በሚያካትተው የቤተ ክርስቲያን መገኘት ክፍተት መለኪያ የተደረደሩ፤ ስለዚህ ከእነዚህ አካባቢዎች አንዳንዶቹ ጥቂት ነዋሪዎች አሏቸው።', asof='ቁጥሮቹ እስከ {d} ድረስ ናቸው።'),
 'th': dict(res='ผู้อยู่อาศัย {n} คน', farx='เรียงตามจำนวนคนที่ไม่มีคริสตจักรบนแผนที่นี้ภายในระยะเดิน 15 นาที', gapx='เรียงตามดัชนีช่องว่างการมีอยู่ของคริสตจักร ซึ่งคำนึงถึงความต้องการและการเติบโตด้วย บางพื้นที่จึงมีผู้อยู่อาศัยไม่มาก', asof='ตัวเลข ณ วันที่ {d}'),
 'zh-Hant': dict(res='居民 {n} 人', farx='按步行 15 分鐘內沒有本地圖所載教會的人數排列。', gapx='按教會存在差距指數排列；該指數同時計及需要和增長，因此部分地區居民不多。', asof='數字截至 {d}。'),
 'ru': dict(res='{n} жителей', farx='По числу людей, у которых нет церкви с этой карты в 15 минутах ходьбы.', gapx='По индексу разрыва в присутствии церкви, который учитывает также нужды и рост, поэтому в некоторых из этих районов мало жителей.', asof='Данные на {d}.'),
 'uk': dict(res='{n} мешканців', farx='За кількістю людей, які не мають церкви з цієї мапи в межах 15 хвилин пішки.', gapx='За індексом розриву в присутності церкви, що враховує також потреби та зростання, тож у деяких із цих районів мало мешканців.', asof='Дані станом на {d}.'),
 'el': dict(res='{n} κάτοικοι', farx='Κατά αριθμό ανθρώπων χωρίς εκκλησία αυτού του χάρτη σε 15 λεπτά με τα πόδια.', gapx='Κατά τον δείκτη κενού εκκλησιαστικής παρουσίας, που σταθμίζει και ανάγκη και αύξηση, γι’ αυτό ορισμένες από αυτές τις περιοχές έχουν λίγους κατοίκους.', asof='Στοιχεία έως {d}.'),
 'ro': dict(res='{n} locuitori', farx='Ordonate după numărul de oameni fără nicio biserică de pe această hartă la 15 minute de mers pe jos.', gapx='Ordonate după indicele decalajului de prezență a bisericii, care ține seama și de nevoi și de creștere, așa că unele dintre aceste zone au puțini locuitori.', asof='Cifre la {d}.'),
 'hu': dict(res='{n} lakos', farx='Azoknak a száma szerint, akiknek nincs a térképen szereplő temploma 15 perces sétán belül.', gapx='A gyülekezeti jelenlét hiányát mérő index szerint, amely a szükségletet és a növekedést is figyelembe veszi, ezért e területek egy részén kevesen laknak.', asof='Az adatok állapota: {d}.'),
 'da': dict(res='{n} indbyggere', farx='Ordnet efter antallet af mennesker uden en kirke fra dette kort inden for 15 minutters gang.', gapx='Ordnet efter indekset for kirkens tilstedeværelse, som også vægter behov og vækst, så nogle af disse områder har få indbyggere.', asof='Tal pr. {d}.'),
 'nb': dict(res='{n} innbyggere', farx='Ordnet etter antall mennesker uten en kirke fra dette kartet innen 15 minutters gange.', gapx='Ordnet etter indeksen for kirkelig tilstedeværelse, som også vekter behov og vekst, så noen av disse områdene har få innbyggere.', asof='Tall per {d}.'),
 'sv': dict(res='{n} invånare', farx='Ordnade efter antalet människor utan en kyrka från den här kartan inom 15 minuters promenad.', gapx='Ordnade efter indexet för kyrklig närvaro, som också väger in behov och tillväxt, så några av dessa områden har få invånare.', asof='Siffror per {d}.'),
 'fi': dict(res='{n} asukasta', farx='Järjestetty niiden ihmisten määrän mukaan, joilla ei ole tämän kartan kirkkoa 15 minuutin kävelymatkan päässä.', gapx='Järjestetty kirkon läsnäolon vajetta kuvaavan indeksin mukaan, joka painottaa myös tarvetta ja kasvua, joten osalla näistä alueista on vähän asukkaita.', asof='Luvut {d}.'),
 'cs': dict(res='{n} obyvatel', farx='Seřazeno podle počtu lidí bez kostela z této mapy do 15 minut chůze.', gapx='Seřazeno podle indexu mezery v přítomnosti církve, který zohledňuje i potřebu a růst, takže některé z těchto oblastí mají málo obyvatel.', asof='Údaje k {d}.'),
 'pl': dict(res='{n} mieszkańców', farx='Według liczby osób bez kościoła z tej mapy w odległości 15 minut pieszo.', gapx='Według wskaźnika luki w obecności Kościoła, który uwzględnia też potrzeby i wzrost, więc niektóre z tych obszarów mają niewielu mieszkańców.', asof='Dane na {d}.'),
 'id': dict(res='{n} warga', farx='Diurutkan menurut jumlah orang yang tidak memiliki gereja di peta ini dalam jarak 15 menit berjalan kaki.', gapx='Diurutkan menurut indeks kesenjangan kehadiran gereja, yang juga menimbang kebutuhan dan pertumbuhan, sehingga sebagian wilayah ini berpenduduk sedikit.', asof='Angka per {d}.'),
}
for _k, _v in U2.items():
    T[_k].update(_v)

CSS = """<style id="missionfix">
.mf-sum{margin:0;padding:8px 18px;font-size:14px;line-height:1.4;font-weight:600;background:var(--panel,#fff);border-bottom:1px solid var(--line,#e2e2ea)}
.mf-line{margin:6px 0 10px;font-size:14px;line-height:1.4}
.mf-line small{display:block;color:var(--muted,#555);font-size:13px}
.mf-areas{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:6px 0 2px;font-size:13px}
.mf-areas[hidden]{display:none}
.mf-areas b{font-weight:700}

.mf-use{display:block;margin-top:3px;font-weight:500;font-size:13px}
.mf-use a,.mf-use button{color:var(--accent,#2a2a8a);font:inherit;font-weight:600;background:none;border:0;padding:4px 0;min-height:28px;cursor:pointer;text-decoration:underline}
.mf-use i{font-style:normal;color:var(--muted,#666);padding:0 6px}
#mf-sheet{max-width:min(720px,94vw);max-height:90vh;border:1px solid var(--line,#ccc);border-radius:14px;padding:22px 26px;font-size:15px;line-height:1.45;color:#17192a;background:#fff}
#mf-sheet::backdrop{background:rgba(20,20,40,.45)}
#mf-sheet h2{margin:0 0 8px;font-size:22px}#mf-sheet h3{margin:16px 0 6px;font-size:16px}
#mf-sheet ol{margin:0;padding-left:22px}#mf-sheet li{margin:2px 0}
#mf-sheet .mf-how{margin:0 0 6px;font-size:13px;color:#444}
#mf-sheet .mf-pr{font-weight:600;margin-top:16px}#mf-sheet .mf-note{font-size:12px;color:#555}
#mf-sheet .mf-btns{display:flex;gap:8px;justify-content:flex-end;margin-top:14px}
#mf-sheet .mf-btns button{border:1px solid #bbb;background:#fff;border-radius:10px;padding:8px 14px;font:inherit;font-weight:600;cursor:pointer;min-height:40px}
@media print{body.mf-printing>*:not(#mf-sheet){display:none!important}body.mf-printing #mf-sheet{position:static;display:block;border:0;max-width:none;max-height:none;padding:0}#mf-sheet .mf-btns{display:none}}
@media (max-width:860px){.mf-sum{font-size:13px;font-weight:500;padding:6px 12px;line-height:1.35}}
.mf-areas button{border:1px solid var(--line,#ccc);background:var(--panel,#fff);border-radius:999px;padding:6px 10px;min-height:32px;font:inherit;cursor:pointer;color:var(--accent,#2a2a8a)}
</style>"""

JS = r"""<script id="missionfix-js">
(function(){
 if(typeof D==='undefined'||!D.nta||!D.nta.features||typeof openNta!=='function')return;
 var T=__T__,PUB=__PUB__,CITY=__CITY__,FACTS=__FACTS__,FORM=__FORM__,lang=document.documentElement.lang||'en',t=T[lang]||T[lang.split('-')[0]]||T.en;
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
 // 4. "Use this map": prayer sheet, data, correction (no prayer sheet or correction link on public-buildings maps)
 var sumEl=document.querySelector('.mf-sum');
 if(sumEl&&!sumEl.querySelector('.mf-use')){var ur=document.createElement('span');ur.className='mf-use';ur.appendChild(document.createTextNode(t.use+' '));
  var parts=[];
  if(!PUB){var pb=document.createElement('button');pb.type='button';pb.textContent=t.pray;pb.onclick=sheet;parts.push(pb)}
  if(FACTS){var fa=document.createElement('a');fa.href=FACTS;fa.textContent=t.data;parts.push(fa)}
  if(!PUB&&FORM){var fo=document.createElement('a');fo.href=FORM;fo.target='_blank';fo.rel='noopener';fo.textContent=t.fix;parts.push(fo)}
  parts.forEach(function(e,i){if(i){var d=document.createElement('i');d.textContent='·';d.setAttribute('aria-hidden','true');ur.appendChild(d)}ur.appendChild(e)});
  if(parts.length)sumEl.appendChild(ur)}
 function sheet(){var dg=document.getElementById('mf-sheet');if(dg)dg.remove();
  dg=document.createElement('dialog');dg.id='mf-sheet';dg.setAttribute('aria-labelledby','mf-sh');
  var add=function(tag,txt,cls){var e=document.createElement(tag);if(txt!=null)e.textContent=txt;if(cls)e.className=cls;dg.appendChild(e);return e};
  add('h2',f(t.title,{city:CITY})).id='mf-sh';
  add('p',f(t.sum,{pop:big(pop),n:big(bey),p:pct(bey/pop)}));
  add('h3',t.far);add('p',t.farx,'mf-how');var ol=add('ol');
  R.slice(0,10).forEach(function(p){var li=document.createElement('li');li.textContent=p.n+(p.b?' ('+p.b+')':'')+': '+f(t.abt,{n:nf.format(rnd(p.__mfb))});ol.appendChild(li)});
  var G=A.filter(function(p){return p.cc==='l'&&p.gr}).sort(function(a,b){return a.gr[0]-b.gr[0]}).slice(0,10);
  if(G.length){add('h3',t.gap);add('p',t.gapx,'mf-how');var og=add('ol');G.forEach(function(p){var li=document.createElement('li'),r=p.m&&p.m.pop&&p.m.pop[0];li.textContent=p.n+(p.b?' ('+p.b+')':'')+(r!=null?': '+f(t.res,{n:nf.format(rnd(r))}):'');og.appendChild(li)})}
  add('p',t.pr,'mf-pr');
  var dt=(document.querySelector('meta[name="date"],meta[property="article:modified_time"]')||{}).content||'';
  if(!dt){var jm=document.documentElement.innerHTML.match(/"dateModified"\s*:\s*"(\d{4}-\d{2}-\d{2})/);if(jm)dt=jm[1]}
  var ds='';if(/^\d{4}-\d{2}-\d{2}/.test(dt)){try{ds=new Intl.DateTimeFormat(lang==='en'?'en-GB':lang,{dateStyle:'long',timeZone:'UTC'}).format(new Date(dt.slice(0,10)+'T12:00:00Z'))}catch(e){ds=dt.slice(0,10)}}
  add('p',t.note+(ds?' '+f(t.asof,{d:ds}):'')+' '+location.origin+location.pathname,'mf-note');
  var bx=add('div',null,'mf-btns'),b1=document.createElement('button'),b2=document.createElement('button');
  b1.type=b2.type='button';b1.textContent=t.print;b2.textContent=t.close;bx.appendChild(b1);bx.appendChild(b2);
  b1.onclick=function(){document.body.classList.add('mf-printing');window.print();setTimeout(function(){document.body.classList.remove('mf-printing')},500)};
  b2.onclick=function(){dg.close()};dg.addEventListener('close',function(){document.body.classList.remove('mf-printing');dg.remove()});
  document.body.appendChild(dg);if(dg.showModal)dg.showModal();else dg.setAttribute('open','');
  try{if(typeof gtag==='function')gtag('event','prayer_sheet',{})}catch(e){}}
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


def city_name(path):
    """English city name from the home-page card (data-name), else the page title before ':'."""
    slug = os.path.relpath(os.path.abspath(path), ROOT).split(os.sep)[0]
    home = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = re.search(r'href="/%s/" id="c-%s" data-name="([^"]+)"' % (re.escape(slug), re.escape(slug)), home)
    if m:
        return html.unescape(m.group(1))
    t = re.search(r'<title>([^<:|]+)', open(path, encoding='utf-8').read())
    return t.group(1).strip() if t else slug


def fix(path):
    s = open(path, encoding='utf-8').read()
    m = re.search(r"\bbeyond\s*:\s*\[\s*[\"']([^\"']*)", s)
    if 'function openNta(' not in s or not m or '15' not in m.group(1):
        print('skip (no walking-access template):', path); return False
    s = re.sub(r'<style id="missionfix">.*?</style>\s*', '', s, flags=re.S)
    s = re.sub(r'<script id="missionfix-js">.*?</script>\s*', '', s, flags=re.S)
    rel = os.path.relpath(os.path.dirname(os.path.abspath(path)), ROOT).replace(os.sep, '/')
    facts = '/' + rel + '/facts/' if os.path.exists(os.path.join(ROOT, rel, 'facts', 'index.html')) else ''
    fm = re.search(r"(https://docs\.google\.com/forms/d/e/[\w-]+/viewform\?usp=pp_url&entry\.\d+=)'\+encodeURIComponent\('([^']*)'\)", s)
    form = fm.group(1) + urllib.parse.quote(fm.group(2)) if fm else ''
    js = (JS.replace('__T__', json.dumps(T, ensure_ascii=False))
            .replace('__PUB__', 'true' if coverage(path) == 'public' else 'false')
            .replace('__CITY__', json.dumps(city_name(path), ensure_ascii=False))
            .replace('__FACTS__', json.dumps(facts)).replace('__FORM__', json.dumps(form)))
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
