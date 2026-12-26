# Build jakarta/index.html (English) and jakarta/id/index.html (Bahasa Indonesia) from the Sydney page
# (same layout and app as London/Singapore/Sydney), with Jakarta text, data and layers. Data in jakarta/d.js, shared.
import json,sys,re,os,csv
sys.path.insert(0,'/mnt/project-files/jakarta-church-map/build')
R='/home/user/freddylaw17.github.io/'
B='/mnt/project-files/jakarta-church-map/build/'
src=open(R+'sydney/index.html').read()
D=json.load(open('/tmp/jkt/work/D.json'))
N=len(D['cong']);ND=sum(1 for c in D['cong'] if c['ti']=='d');NS=N-ND
NA=sum(1 for f in D['nta']['features'] if f['properties']['res']);NALL=len(D['nta']['features']);NB=len(D['boro']);NG=D['gap']['n']
# privacy: a church listed at a flat in a residential block (rusun or apartment, not a shared hall, lobby or ground floor) has its address withheld
RES_BLK=re.compile(r'(RUSUN|APARTEMEN|APARTMEN|APARTMENT|\bAPT\b|RESIDEN|TOWER)',re.I)
COMMON=re.compile(r'(DASAR|BASEMENT|LT\.? ?1\b|LANTAI 1\b|SERBA ?GUNA|AULA|BALAI|LOBBY|FASOS|FASUM|RUKO|OFFICE|GEDUNG|MALL|KAV|GYM|INTILAND|PAKUWON)',re.I)
WITHHELD='Withheld: a flat in a residential block'
nw=0
for c in D['cong']:
    if c['a'] and RES_BLK.search(c['a']) and not COMMON.search(c['a']):
        c['a']=WITHHELD;nw+=1
print('addresses withheld',nw)
NUNK=sum(1 for c in D['cong'] if c['t']=='Independent or not stated')
NI=f'{N:,}'.replace(',','.');NDI=f'{ND:,}'.replace(',','.')
POP=sum(f['properties']['m']['pop'][0] or 0 for f in D['nta']['features'])
VER='1.0';DATE='22 December 2026';DATE_ID='22 Desember 2026';ISO='2026-12-22'
def rep(s,old,new,cnt=1):
    n=s.count(old)
    if n!=cnt: sys.exit('match %d (want %d): %s'%(n,cnt,old[:120]))
    return s.replace(old,new)
def cut(s,a,b,new,inc_b=True):
    x=s.index(a);y=s.index(b,x)+(len(b) if inc_b else 0)
    return s[:x]+new+s[y:]
b0=src.index('<body');b1=src.index('<script>/* @preserve')
BODY=src[b0:b1]
i=src.index('\nconst D=');j=src.index(';\n',i);k=src.index('</script>',j)
APP=src[j+2:k]
li=src.index('<script>/* @preserve');lj=src.index('</script>',li)+9
LEAF=src[li:lj]
STYLE=src[src.index('<style'):b0]
TXT=json.load(open(B+'text_id.json')) if os.path.exists(B+'text_id.json') else {}

def build(lang):
    ID=lang=='id'
    globals()['NF']=(lambda x:f'{x:,}'.replace(',','.')) if ID else (lambda x:f'{x:,}')
    T=lambda en,idn: idn if ID else en
    body=BODY;a=APP
    # ---------------- body
    body=cut(body,'<noscript>','</noscript>','<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>'+T('Jakarta Churches and Jakarta Data','Gereja dan Data Jakarta')+'</h1><p>'+T(
        f"A free, open map of {N:,} churches with a public source across DKI Jakarta's {NB} kecamatan and {NALL} kelurahan: {ND:,} on Jakarta government lists of houses of worship and {NS} from OpenStreetMap only. Each church shows its synod or network where its name or the list tells it. Area colours show registered residents and their religion, slum neighbourhoods, schooling, growth, walking access to churches and a Church Presence Gap Index.",
        f"Peta terbuka dan gratis berisi {NI} gereja yang bersumber publik di {NB} kecamatan dan {NALL} kelurahan DKI Jakarta: {NDI} dari daftar rumah ibadah Pemerintah Provinsi DKI Jakarta dan {NS} hanya dari OpenStreetMap. Setiap gereja menunjukkan sinode atau jaringannya bila nama atau daftar menyebutkannya. Warna wilayah menunjukkan penduduk terdaftar dan agamanya, RW kumuh, pendidikan, pertumbuhan, jarak jalan kaki ke gereja dan Indeks Kesenjangan Kehadiran Gereja.")+'</p><p>'+T('It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.','Ini daftar bersumber dengan kekurangan yang dinyatakan, bukan sensus. Peta interaktif memerlukan JavaScript.')+'</p><p>'+T('Also: <a href="/jakarta/id/" lang="id">Bahasa Indonesia</a> · <a href="/london/">London church map</a> · <a href="/singapore/">Singapore church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.','Juga: <a href="/jakarta/" lang="en">English</a> · <a href="/london/" lang="en">Peta gereja London</a> · <a href="/singapore/" lang="en">Peta gereja Singapura</a> · <a href="/" lang="en">ChurchMaps</a>. Dibuat oleh Freddy Law.')+'</p></div></noscript>')
    body=re.sub(r'<h1 class="title">Sydney Churches and <em>Sydney Data</em>\s*<span class="pv">Version [0-9.]+</span>',T(f'<h1 class="title">Jakarta Churches and <em>Jakarta Data</em> <span class="pv">Version {VER}</span>',f'<h1 class="title">Gereja dan <em>Data Jakarta</em> <span class="pv">Versi {VER}</span>'),body)
    body=rep(body,'· a sourced directory with stated gaps · 22 December 2026',T('· a sourced directory with stated gaps · '+DATE,'· daftar bersumber dengan kekurangan yang dinyatakan · '+DATE_ID))
    body=rep(body,'<button type="button" class="uxcopy" id="uxcopy">Copy link</button>',T(
        '<a class="uxcopy" id="uxlang" href="id/" lang="id" hreflang="id" title="Lihat dalam Bahasa Indonesia" aria-label="Lihat dalam Bahasa Indonesia" style="text-decoration:none">🌐 Bahasa Indonesia</a> <button type="button" class="uxcopy" id="uxcopy">Copy link</button>',
        '<a class="uxcopy" id="uxlang" href="../" lang="en" hreflang="en" title="View in English" aria-label="View in English" style="text-decoration:none">🌐 English</a> <button type="button" class="uxcopy" id="uxcopy">Salin tautan</button>'))
    body=cut(body,'<div class="notice" role="note">','</div>','<div class="notice" role="note">'+T(
        '<b>A sourced directory, not a census.</b> <span id="ntot"></span> churches are shown: <span id="nd"></span> on Jakarta government lists of houses of worship and <span id="ns"></span> from OpenStreetMap only. Many congregations meet in shop-houses (ruko), offices, malls and hotels and are on no list. Few dots in an area means "not collected", not "no church".',
        '<b>Daftar bersumber, bukan sensus.</b> <span id="ntot"></span> gereja ditampilkan: <span id="nd"></span> dari daftar rumah ibadah Pemprov DKI Jakarta dan <span id="ns"></span> hanya dari OpenStreetMap. Banyak jemaat beribadah di ruko, kantor, mal dan hotel dan tidak tercatat di daftar mana pun. Sedikit titik di suatu wilayah berarti "belum terkumpul", bukan "tidak ada gereja".')+'</div>')
    body=rep(body,'<option value="d">ACNC Charity Register</option><option value="s">OpenStreetMap only</option>',T('<option value="d">Jakarta government lists</option><option value="s">OpenStreetMap only</option>','<option value="d">Daftar Pemprov DKI</option><option value="s">Hanya OpenStreetMap</option>'))
    # denomination (synod) filter next to Family
    body=rep(body,'<div class="fgrid">\n          <div><label class="lbl" for="fb">Council</label>','<div><label class="lbl" for="fs">'+T('Synod or network','Sinode atau jaringan')+'</label><select id="fs"></select></div>\n        <div class="fgrid">\n          <div><label class="lbl" for="fb">Kecamatan</label>')
    body=cut(body,'<select id="fp">','</select>','<select id="fp"><option value="">'+T('Any','Semua')+'</option><option value="building">'+T('At the church building (OpenStreetMap)','Di gedung gereja (OpenStreetMap)')+'</option><option value="gps">'+T('At the point in the government list','Di titik koordinat daftar pemerintah')+'</option><option value="map">'+T('At a mapped point (base map or OpenStreetMap)','Di titik peta (peta dasar atau OpenStreetMap)')+'</option><option value="street">'+T('On its street (address in the list)','Di jalannya (alamat dalam daftar)')+'</option><option value="area">'+T('Kelurahan centre (approximate)','Tengah kelurahan (perkiraan)')+'</option></select>')
    body=rep(body,'<option value="b">Sort: council</option><option value="nt">Sort: local area</option>',T('<option value="b">Sort: kecamatan</option><option value="nt">Sort: kelurahan</option>','<option value="b">Urut: kecamatan</option><option value="nt">Urut: kelurahan</option>'))
    body=cut(body,'<span class="listkey">','</span>','<span class="listkey">'+T('On each row: the church, its synod or network, its kelurahan, and the evidence for it (a Jakarta government list, or OpenStreetMap only). There is no ranking: attendance is not published.','Di setiap baris: gereja, sinode atau jaringannya, kelurahannya, dan buktinya (daftar Pemprov DKI, atau hanya OpenStreetMap). Tidak ada peringkat: jumlah jemaat tidak dipublikasikan.')+'</span>')
    body=rep(body,'<h2>Sydney data: colour the local areas</h2>',T('<h2>Jakarta data: colour the kelurahan</h2>','<h2>Data Jakarta: warnai kelurahan</h2>'))
    body=re.sub(r'<label class="lbl" for="wm">Colour the \d+ local areas by</label>',T(f'<label class="lbl" for="wm">Colour the {NA} kelurahan by</label>',f'<label class="lbl" for="wm">Warnai {NA} kelurahan menurut</label>'),body)
    body=rep(body,'<div class="hint">Outlines the local areas in the highest quarter on both measures, and shows how closely the two go together.</div>',T('<div class="hint">Outlines the kelurahan in the highest quarter on both measures, and shows how closely the two go together.</div>','<div class="hint">Menandai kelurahan di seperempat tertinggi pada kedua ukuran, dan menunjukkan seberapa erat keduanya berkaitan.</div>'))
    body=cut(body,'<option value="nta">','</option><option value="bor">',T(f'<option value="nta">{NALL} kelurahan</option><option value="bor">',f'<option value="nta">{NALL} kelurahan</option><option value="bor">'))
    body=re.sub(r'<option value="bor">\d+ councils \(residents-weighted\)</option>',T(f'<option value="bor">{NB} kecamatan (weighted by residents)</option>',f'<option value="bor">{NB} kecamatan (dibobot jumlah penduduk)</option>'),body)
    i=body.index('<label class="chk"><input type="checkbox" id="wcc">');j=body.index('</div>',body.index('<div class="hint">',i))+6
    body=body[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>'+T('Outline the <span id="ncc"></span> kelurahan that stay in the top fifth of the Gap Index under almost every weighting','Tandai <span id="ncc"></span> kelurahan yang tetap di seperlima teratas Indeks Kesenjangan pada hampir semua pembobotan')+'</span></label><div class="hint">'+T('Point at an area to see its name. Tap it for its numbers. The Jakarta Church Presence Gap Index keeps the London map\u2019s four equal parts but changes two of them for Jakarta: Christian residents per church within a 15-minute walk, residents with no listed church within that walk, need (slum neighbourhoods and low schooling) and growth. The share of residents who are not Christian is not counted. <a href="#" data-go="about">How the data is built</a>','Arahkan ke wilayah untuk melihat namanya. Ketuk untuk angkanya. Indeks Kesenjangan Kehadiran Gereja Jakarta memakai empat bagian setara seperti peta London, tetapi dua bagiannya diubah untuk Jakarta: jumlah penduduk Kristen per gereja dalam 15 menit jalan kaki, penduduk tanpa gereja di peta ini dalam jarak itu, kebutuhan (RW kumuh dan pendidikan rendah) dan pertumbuhan. Persentase penduduk yang bukan Kristen tidak dihitung. <a href="#" data-go="about">Cara data disusun</a>')+'</div>'+body[j:]
    i=body.index('<div class="pane" id="pane-x" hidden>');j=body.index('</aside>',i)
    body=body[:i]+'''<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">
      <h2>'''+T('Map layers','Lapisan peta')+'''</h2>
      <div class="fld"><label class="lbl" for="xbase">'''+T('Base map','Peta dasar')+'''</label><select id="xbase"><option value="plain">'''+T('Plain','Polos')+'''</option><option value="sat">'''+T('Satellite photo','Foto satelit')+'''</option></select><div class="hint">'''+T('Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Area colours turn half see-through.','Satelit: Esri World Imagery (Maxar, Earthstar Geographics). Warna wilayah menjadi setengah transparan.')+'''</div></div>
      <label class="chk"><input type="checkbox" id="xbor" checked> '''+T('Kecamatan outlines','Batas kecamatan')+'''</label>
      <label class="chk"><input type="checkbox" id="xlab" checked> '''+T('Kecamatan names (when zoomed in)','Nama kecamatan (saat diperbesar)')+'''</label>
      <label class="chk"><input type="checkbox" id="xnp"> '''+T('Fade areas with few residents','Samarkan wilayah dengan sedikit penduduk')+'''</label>
      <h2 style="margin-top:16px">'''+T('Rail','Kereta')+'''</h2>
      <label class="chk"><input type="checkbox" id="xsub"> '''+T('Commuter Line, MRT and LRT lines','Jalur KRL Commuter Line, MRT dan LRT')+'''</label>
      <div class="fld"><label class="lbl" for="xst">'''+T('Stations','Stasiun')+'''</label><select id="xst"><option value="none">'''+T('Hide stations','Sembunyikan stasiun')+'''</option><option value="all">'''+T('All stations','Semua stasiun')+'''</option><option value="ada">'''+T('MRT stations only','Hanya stasiun MRT')+'''</option></select></div>
      <div hidden><select id="xnh"><option value="">Hide</option><option value="b">None</option></select></div>
      <h2 style="margin-top:16px">'''+T('Christian schools and theological colleges','Sekolah Kristen dan sekolah tinggi teologi')+'''</h2>
      <div class="fld"><label class="lbl" for="xsc">'''+T('Schools','Sekolah')+'''</label><select id="xsc"><option value="">'''+T('Hide schools','Sembunyikan sekolah')+'''</option><option value="c">'''+T('All','Semua')+'''</option><option value="k">'''+T('Catholic schools','Sekolah Katolik')+'''</option><option value="e">BPK Penabur</option><option value="o">'''+T('Other Christian schools','Sekolah Kristen lainnya')+'''</option><option value="y">'''+T('Theological colleges and seminaries','Sekolah tinggi teologi dan seminari')+'''</option></select></div>
      <div class="hint">'''+T('Point at a station or school for its name. Sources: OpenStreetMap rail lines, stations and schools. A school counts as Christian when OpenStreetMap tags it so or its name or operator says so, so some are missing.','Arahkan ke stasiun atau sekolah untuk melihat namanya. Sumber: jalur, stasiun dan sekolah di OpenStreetMap. Sekolah dihitung Kristen bila OpenStreetMap menandainya demikian atau nama atau pengelolanya menyebutkannya, jadi sebagian belum tercatat.')+'''</div>
    </div></div>
  '''+body[j:]
    body=rep(body,'aria-label="Map of Greater Sydney local areas and churches"',T('aria-label="Map of Jakarta kelurahan and churches"','aria-label="Peta kelurahan dan gereja di Jakarta"'))
    body=rep(body,'aria-label="Details of the selected church or local area"',T('aria-label="Details of the selected church or kelurahan"','aria-label="Rincian gereja atau kelurahan yang dipilih"'))
    body=body.replace('<a href="/sydney/">','<a href="/jakarta/">')
    left=[m.start() for m in re.finditer('Sydney|ACNC|local area|[Cc]ouncil|Census|SEIFA',body)]
    assert not left,[body[x-80:x+40] for x in left]
    # ---------------- app
    x=a.index('const MEAS={');y=a.index('const PCT=')
    P=lambda en,idn:json.dumps(T(en,idn),ensure_ascii=False)
    REL=T('Religion (population register, 2025)','Agama (data kependudukan, 2025)')
    MEAS='const MEAS={none:['+P('No colour (plain map)','Tanpa warna (peta polos)')+'],\n'+',\n'.join(
      f" {k}:[{P(*l)},{json.dumps(u)},{P(*d)},{(json.dumps(g,ensure_ascii=False) if isinstance(g,str) else P(*g))}]" for k,l,u,d,g in [
      ('gap',('Church Presence Gap Index (0–100)','Indeks Kesenjangan Kehadiran Gereja (0–100)'),'',(f'Four parts, each ranked 0–100 across the {NG} kelurahan on the mainland, then averaged: Christian residents per church within a 15-minute walk, residents with no listed church within that walk, need (slum RWs and low schooling) and growth 2024–2025. Higher = a larger gap. Tap an area for its rank range',f'Empat bagian, masing-masing diperingkat 0–100 di antara {NG} kelurahan daratan, lalu dirata-rata: penduduk Kristen per gereja dalam 15 menit jalan kaki, penduduk tanpa gereja di peta ini dalam jarak itu, kebutuhan (RW kumuh dan pendidikan rendah) dan pertumbuhan 2024–2025. Makin tinggi = makin besar kesenjangan. Ketuk wilayah untuk rentang peringkatnya'),('Church Presence Gap Index','Indeks Kesenjangan Kehadiran Gereja')),
      ('cppc',('Christian residents per church within a 15-minute walk','Penduduk Kristen per gereja dalam 15 menit jalan kaki'),'',('Two-step floating catchment on the OpenStreetMap path network, 1,200 m, from where people live; Christian residents = Protestant + Catholic on the population register. Churches placed at a kelurahan centre are included','Two-step floating catchment pada jaringan jalan OpenStreetMap, 1.200 m, dari tempat tinggal penduduk; penduduk Kristen = Kristen + Katolik dalam data kependudukan. Gereja yang ditempatkan di tengah kelurahan ikut dihitung'),('Churches and access','Gereja dan akses')),
      ('ppc',('All residents per church within a 15-minute walk','Seluruh penduduk per gereja dalam 15 menit jalan kaki'),'',('Same method, counting every registered resident','Metode yang sama, menghitung seluruh penduduk terdaftar'),('Churches and access','Gereja dan akses')),
      ('beyond',('Residents with no listed church within a 15-minute walk, %','Penduduk tanpa gereja di peta ini dalam 15 menit jalan kaki, %'),'%',('1,200 m on the OpenStreetMap path network from where people live (building floor area, scaled to the register count), to churches on this map','1.200 m pada jaringan jalan OpenStreetMap dari tempat tinggal (luas lantai bangunan, disesuaikan dengan jumlah penduduk terdaftar) ke gereja di peta ini'),('Churches and access','Gereja dan akses')),
      ('ch',('Churches on this map per 10,000 residents','Gereja di peta ini per 10.000 penduduk'),'',('Churches placed in the kelurahan, residents on the 2025 register. The list is incomplete: read it with the walk measures','Gereja yang ditempatkan di kelurahan, penduduk terdaftar 2025. Daftar belum lengkap: baca bersama ukuran jalan kaki'),('Churches and access','Gereja dan akses')),
      ('chr',('Christian (Protestant + Catholic), %','Kristen dan Katolik, %'),'%',('Religion recorded on the population register (Dukcapil), 2025','Agama yang tercatat dalam data kependudukan (Dukcapil), 2025'),REL),
      ('prot',('Protestant (Kristen), %','Kristen (Protestan), %'),'%',('Population register, 2025','Data kependudukan, 2025'),REL),
      ('cath',('Catholic, %','Katolik, %'),'%',('Population register, 2025','Data kependudukan, 2025'),REL),
      ('isl',('Muslim, %','Islam, %'),'%',('Population register, 2025. Shown for friendship and good neighbourliness, not as a measure of need','Data kependudukan, 2025. Ditampilkan untuk persahabatan dan kerukunan, bukan ukuran kebutuhan'),T('Interfaith context: friendship and good neighbourliness','Konteks lintas iman: persahabatan dan kerukunan')),
      ('bud',('Buddhist, %','Buddha, %'),'%',('Population register, 2025. Shown for friendship and good neighbourliness, not as a measure of need','Data kependudukan, 2025. Ditampilkan untuk persahabatan dan kerukunan, bukan ukuran kebutuhan'),T('Interfaith context: friendship and good neighbourliness','Konteks lintas iman: persahabatan dan kerukunan')),
      ('hin',('Hindu, %','Hindu, %'),'%',('Population register, 2025. Shown for friendship and good neighbourliness, not as a measure of need','Data kependudukan, 2025. Ditampilkan untuk persahabatan dan kerukunan, bukan ukuran kebutuhan'),T('Interfaith context: friendship and good neighbourliness','Konteks lintas iman: persahabatan dan kerukunan')),
      ('khc',('Confucian (Khonghucu), %','Khonghucu, %'),'%',('Population register, 2025. Shown for friendship and good neighbourliness, not as a measure of need','Data kependudukan, 2025. Ditampilkan untuk persahabatan dan kerukunan, bukan ukuran kebutuhan'),T('Interfaith context: friendship and good neighbourliness','Konteks lintas iman: persahabatan dan kerukunan')),
      ('pop',('Registered residents (2025)','Penduduk terdaftar (2025)'),'',('Population register (Dukcapil) via Satu Data Jakarta, 2025. People living in Jakarta without a Jakarta identity card are not counted','Data kependudukan (Dukcapil) melalui Satu Data Jakarta, 2025. Warga yang tinggal di Jakarta tanpa KTP DKI tidak terhitung'),('People','Penduduk')),
      ('dens',('Residents per km²','Penduduk per km²'),'',('Registered residents 2025 and the kelurahan area on the Jakarta Satu boundary map','Penduduk terdaftar 2025 dan luas kelurahan pada peta batas Jakarta Satu'),('People','Penduduk')),
      ('sexr',('Men per 100 women','Laki-laki per 100 perempuan'),'',('Population register, 2025','Data kependudukan, 2025'),('People','Penduduk')),
      ('chg',('Registered residents, change 2024–2025','Perubahan penduduk terdaftar 2024–2025'),'%',('Population register 2024 and 2025. Register clean-ups also move this figure','Data kependudukan 2024 dan 2025. Pembersihan data juga memengaruhi angka ini'),('People','Penduduk')),
      ('kum',('Slum RWs, % of all RWs','RW kumuh, % dari seluruh RW'),'%',('Slum neighbourhoods (RW kumuh) by severity, Jakarta housing office 2023, over the RWs on the Jakarta Satu boundary map','RW kumuh menurut tingkat, Dinas Perumahan Rakyat dan Kawasan Permukiman 2023, dibagi jumlah RW pada peta batas Jakarta Satu'),('Need','Kebutuhan')),
      ('kumb',('Severe or moderate slum RWs (number)','RW kumuh berat atau sedang (jumlah)'),'',('Jakarta housing office 2023','Dinas Perumahan Rakyat dan Kawasan Permukiman 2023'),('Need','Kebutuhan')),
      ('elow',('Primary school or less, % of residents','Tamat SD ke bawah, % penduduk'),'%',('Population register by schooling, 2019 (includes children not yet at school)','Data kependudukan menurut pendidikan, 2019 (termasuk anak yang belum sekolah)'),('Need','Kebutuhan')),
      ('ehigh',('Diploma or degree, % of residents','Diploma atau sarjana, % penduduk'),'%',('Population register by schooling, 2019','Data kependudukan menurut pendidikan, 2019'),('Need','Kebutuhan'))])+'};\n'
    a=a[:x]+MEAS+a[y:]
    a=cut(a,"const fmt=(k,v)=>","v.toFixed(1);","const fmt=(k,v)=>v==null?((k=='ppc'||k=='cppc')?"+P('no listed church within a 15-minute walk','tidak ada gereja dalam 15 menit jalan kaki')+":"+P('no figure','tidak ada angka')+"):(k=='pop'||k=='dens'||k=='kumb')?Math.round(v).toLocaleString():(k=='ppc'||k=='cppc')?(v>=50000?"+P('50,000 or more','50.000 atau lebih')+":Math.round(v).toLocaleString()):k=='chg'?(v>0?'+':'')+v.toFixed(1)+'%':PCT.has(k)?v.toFixed(1)+'%':v.toFixed(1);")
    a=cut(a,'const PCT=new Set([','])',"const PCT=new Set(['beyond','chr','prot','cath','isl','bud','hin','khc','chg','kum','elow','ehigh'])")
    a=rep(a,"/* ---------- council figures (residents-weighted mean of local-area values) */","/* ---------- kecamatan figures (residents-weighted mean of kelurahan values) */")
    a=rep(a,"const SGB=[[-34.15,150.45],[-33.25,151.36]];","const SGB=[[-6.375,106.68],[-6.08,106.98]];")
    a=rep(a,"minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[-34.9,149.4],[-32.4,152.2]]","minZoom:9,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[-6.9,106.2],[-5.1,107.4]]")
    a=rep(a,"'Data: Australian Bureau of Statistics (CC BY 4.0), ACNC Charity Register (CC BY 3.0 AU), G-NAF © Geoscape Australia, © OpenStreetMap contributors (ODbL)'","'"+T('Data: Satu Data Jakarta and Jakarta Satu (Pemprov DKI Jakarta), © OpenStreetMap contributors (ODbL)','Data: Satu Data Jakarta dan Jakarta Satu (Pemprov DKI Jakarta), © kontributor OpenStreetMap (ODbL)')+"'")
    a=cut(a,"const PLACED={","};","const PLACED="+json.dumps({
      'building':T('at the church building, as mapped on OpenStreetMap.','di gedung gereja, sesuai peta OpenStreetMap.'),
      'gps':T('at the point given in the Jakarta government list of houses of worship (2024–25 survey).','di titik koordinat daftar rumah ibadah Pemprov DKI (survei 2024–25).'),
      'map':T('at a point on the Jakarta 1:1,000 base map or OpenStreetMap.','di titik pada peta dasar Jakarta 1:1.000 atau OpenStreetMap.'),
      'street':T('on its street, from the address in the government list (middle of the street within its kelurahan), so it may be a few hundred metres off.','di jalannya, dari alamat dalam daftar pemerintah (tengah ruas jalan di kelurahannya), jadi bisa meleset beberapa ratus meter.'),
      'area':T('at the middle of its kelurahan, because its street could not be found on the map. Its walking distances are approximate.','di tengah kelurahannya, karena jalannya tidak ditemukan di peta. Jarak jalan kakinya merupakan perkiraan.'),
      'none':T('not placed on the map.','tidak ditempatkan di peta.')},ensure_ascii=False)+";")
    a=rep(a,"const SCG=['Catholic','Anglican','Other Christian','Theological college'],SCC=['#b23a3a','#7d3c98','#2f6fb0','#17192a'],SCK=['k','e','o','y'];",
          "const SCG="+json.dumps([T('Catholic','Katolik'),'BPK Penabur',T('Other Christian','Kristen lainnya'),T('Theological college','Sekolah tinggi teologi')])+",SCC=['#b23a3a','#0f7c86','#2f6fb0','#17192a'],SCK=['k','e','o','y'];")
    a=rep(a,"(sem?'Theological or Bible college; a registered charity':esc(SCG[s[3]])+' school, from OpenStreetMap and its name')","(sem?"+P('Theological college or seminary, from OpenStreetMap','Sekolah tinggi teologi atau seminari, dari OpenStreetMap')+":esc(SCG[s[3]])+"+P(' school, from OpenStreetMap and its name',' — sekolah, dari OpenStreetMap dan namanya')+")")
    a=rep(a,"g.fillText('Sydney Churches and Sydney Data',x0+10,y0+20)","g.fillText("+P('Jakarta Churches and Jakarta Data','Gereja dan Data Jakarta')+",x0+10,y0+20)")
    a=rep(a,"(S.unit=='bor'?'Councils: ':'Local areas: ')","(S.unit=='bor'?'Kecamatan: ':'Kelurahan: ')")
    a=rep(a,"'churchmaps.org/sydney · data '","'churchmaps.org/jakarta · data '")
    a=rep(a,"a.download='sydney_church_map.png'","a.download='jakarta_church_map.png'")
    a=rep(a,"['#fb','Council']","['#fb','Kecamatan'],['#fs',"+P('Synod','Sinode')+"]")
    a=rep(a,"'<span><i style=\"background:#fff;border-color:#17192a\"></i>station or stop</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>"+T('station','stasiun')+"</span>'")
    a=rep(a,"(i==3?';transform:rotate(45deg)':'')+'\"></i>'+(i==3?'theological or Bible college':n+' school')","(i==3?';transform:rotate(45deg)':'')+'\"></i>'+(i==3?"+P('theological college','sekolah tinggi teologi')+":n+"+P(' school',' (sekolah)')+")")
    a=rep(a,"(S.unit!='nta'?' (local areas only)':'')","(S.unit!='nta'?"+P(' (kelurahan only)',' (hanya kelurahan)')+":'')")
    a=rep(a,"+' local areas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' councils</button>","+' kelurahan</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' kecamatan</button>")
    a=rep(a,"(S.unit=='nta'?'Eight equal groups of local areas.':'Council figures are residents-weighted means of their local areas.')","(S.unit=='nta'?"+P('Eight equal groups of kelurahan.','Delapan kelompok kelurahan yang sama besar.')+":"+P('Kecamatan figures are residents-weighted means of their kelurahan.','Angka kecamatan adalah rata-rata kelurahannya yang dibobot jumlah penduduk.')+")")
    a=rep(a,"'. Dark outline: the '+Q2.hi.size+' local areas in the highest quarter on both. Across '+Q2.P.length+' local areas the two '",P('. Dark outline: the ','. Garis gelap: ')+"+Q2.hi.size+"+P(' kelurahan in the highest quarter on both. Across ',' kelurahan di seperempat tertinggi pada keduanya. Di antara ')+"+Q2.P.length+"+P(' kelurahan the two ',' kelurahan keduanya ')+"")
    a=rep(a,"aria-label=\"Each dot is a local area: first measure","aria-label=\"Each dot is a kelurahan: first measure")
    a=rep(a,"'<div class=\"hint\" style=\"color:var(--ink)\"><b>Dark outline:</b> local areas in the top fifth","'<div class=\"hint\" style=\"color:var(--ink)\"><b>Dark outline:</b> kelurahan in the top fifth")
    a=rep(a,"(ks||['chr','disd','soc','beyond','ppc'])","(ks||['chr','kum','elow','beyond','cppc'])")
    # church card
    x=a.index("'<dl><dt>Register</dt>");y=a.index("'<div class=\"acts\"><a href=\"https://docs.google.com/forms",x)
    TB=json.dumps({'name':T('read from the church\u2019s name','dibaca dari nama gereja'),'tag':T('from OpenStreetMap\u2019s denomination tag','dari tanda denominasi di OpenStreetMap'),'list':T('from its place in the 2023 government list, which church bodies filled in as blocks: the entries around it are of this synod','dari posisinya dalam daftar pemerintah 2023, yang diisi per kelompok oleh lembaga gereja: entri di sekitarnya berasal dari sinode ini'),'none':T('the name does not say','nama gereja tidak menyebutkannya')},ensure_ascii=False)
    CARD="""'<dl><dt>"""+T('Synod or network','Sinode atau jaringan')+"""</dt><dd>'+esc(c.t)+'<br><small>'+("""+TB+""")[c.tb]+'</small></dd><dt>"""+T('Listed in','Tercatat di')+"""</dt><dd>'+esc(c.dn)+'</dd><dt>"""+T('Address','Alamat')+"""</dt><dd>'+esc(c.a||"""+P('not given in the records','tidak tercantum dalam catatan')+""")+'</dd><dt>"""+T('Area','Wilayah')+"""</dt><dd>'+(c.nt?'"""+T('Kelurahan ','Kelurahan ')+"""'+esc(c.nt)+', """+T('Kecamatan ','Kecamatan ')+"""'+esc(c.b):"""+P('not placed','tidak ditempatkan')+""")+'</dd>'+(c.L.length?'<dt>"""+T('Community','Komunitas')+"""</dt><dd>'+esc(c.L.join(', '))+'<br><small>"""+T('Read from the church\u2019s name or synod. It shows which community a church names itself for, not the language of every service.','Dibaca dari nama atau sinode gereja. Ini menunjukkan komunitas yang disebut dalam nama gereja, bukan bahasa setiap ibadah.')+"""</small></dd>':'')+
  '<dt>"""+T('Placed','Penempatan')+"""</dt><dd>'+(PLACED[c.p]||'')+'</dd><dt>"""+T('Evidence','Bukti')+"""</dt><dd>'+(c.ti=='d'?"""+P('on a Jakarta government list of houses of worship or base map','tercatat di daftar rumah ibadah atau peta dasar Pemprov DKI')+"""+(c.ev?"""+P(', also mapped on OpenStreetMap',', juga ada di OpenStreetMap')+""":"""+P(', not mapped on OpenStreetMap',', belum ada di OpenStreetMap')+""")+"""+P('; not checked on the street','; belum dicek di lapangan')+""":"""+P('on no government list under this name. Shown because OpenStreetMap maps it as a Christian place of worship. It may meet under another name, or have moved or closed','tidak tercatat di daftar pemerintah dengan nama ini. Ditampilkan karena OpenStreetMap memetakannya sebagai tempat ibadah Kristen. Mungkin terdaftar dengan nama lain, atau sudah pindah atau tutup')+""")+'</dd></dl>'+
  """
    a=a[:x]+CARD+a[y:]
    a=rep(a,"encodeURIComponent('Sydney')","encodeURIComponent('Jakarta')")
    a=rep(a,"'<h3>Its local area: '","'<h3>"+T('Its kelurahan: ','Kelurahannya: ')+"'")
    a=cut(a,"'<div class=\"ednote\">Attendance is not published","</div>';","'<div class=\"ednote\">"+T('Attendance is not published and this map does not estimate it.','Jumlah jemaat tidak dipublikasikan dan peta ini tidak memperkirakannya.')+"</div>';")
    a=rep(a,"' in the middle Sydney local area'",P(' in the middle Jakarta kelurahan',' di kelurahan tengah Jakarta'))
    a=rep(a,"<div class=\"tag\">Local area (ABS SA2) · '+esc(n.b)+' council · '+esc(n.r)+'</div>","<div class=\"tag\">Kelurahan · Kecamatan '+esc(n.b)+' · '+esc(n.r)+'</div>")
    a=rep(a,"ntaRows(n,['chg','chr','cath','ang','orth','prot','norel','isl','hin','bud','u15','o65','os','olang','disd','soc','inc','flat','rent'])","ntaRows(n,['chg','dens','chr','prot','cath','isl','bud','hin','khc','kum','kumb','elow','ehigh','sexr'])")
    a=rep(a,"'<div class=\"acts\"><button id=\"zoomnta\">Zoom to this area</button></div>'","'<div class=\"acts\"><button id=\"zoomnta\">"+T('Zoom to this kelurahan','Perbesar ke kelurahan ini')+"</button></div>'")
    a=rep(a,"+' on the ACNC register, '+","+"+P(' on government lists, ',' di daftar pemerintah, ')+"+")
    a=cut(a,"'<div class=\"ednote\">Religion, language, housing and income figures","</div>'","'<div class=\"ednote\">"+T('Residents and religion: population register (Dukcapil) 2025, people with a Jakarta identity card. Slum RWs: 2023. Schooling: 2019.','Penduduk dan agama: data kependudukan (Dukcapil) 2025, warga ber-KTP DKI. RW kumuh: 2023. Pendidikan: 2019.')+"</div>'")
    a=rep(a,"'<p>Fewer than 1,000 residents in June 2025: national park, industrial, airport, business or institutional land. Not ranked.</p>'",P('<p>Fewer than 1,000 registered residents. Not ranked.</p>','<p>Kurang dari 1.000 penduduk terdaftar. Tidak diperingkat.</p>'))
    a=rep(a,"'<p class=\"hint\">Not ranked: no disadvantage score published for this area.</p>'",P('<p class="hint">Not ranked: the Thousand Islands (Kepulauan Seribu) are left out of the index, because walking access there is set by the island, not the street.</p>','<p class="hint">Tidak diperingkat: Kepulauan Seribu tidak dimasukkan dalam indeks, karena akses jalan kaki di sana ditentukan oleh pulau, bukan jalan.</p>'))
    a=rep(a,"<dt>Parts (0–100)</dt><dd>not Christian '+gr[3][0]+' · need '+gr[3][1]+' · residents per church '+gr[3][2]+' · growth '+gr[3][3]+'</dd>","<dt>"+T('Parts (0–100)','Bagian (0–100)')+"</dt><dd>"+T('Christians per church ','Kristen per gereja ')+"'+gr[3][0]+' · "+T('no church in walk ','tanpa gereja di peta ini terjangkau ')+"'+gr[3][1]+' · "+T('need ','kebutuhan ')+"'+gr[3][2]+' · "+T('growth ','pertumbuhan ')+"'+gr[3][3]+'</dd>")
    a=rep(a,"const cols=[['n','Church'],['g','Family'],['t','Tradition'],['b','Council'],['nt','Local area'],['a','Address'],['est','Established'],['ti','Evidence'],['p','Placed']];","const cols="+json.dumps([['n',T('Church','Gereja')],['t',T('Synod or network','Sinode atau jaringan')],['g',T('Family','Kelompok')],['b','Kecamatan'],['nt','Kelurahan'],['a',T('Address','Alamat')],['ti',T('Evidence','Bukti')],['p',T('Placed','Penempatan')]],ensure_ascii=False)+";")
    a=rep(a,"k=='ti'?(c.ti=='d'?'ACNC register':'OpenStreetMap only'):c[k]||''","k=='ti'?(c.ti=='d'?"+P('government list','daftar pemerintah')+":"+P('OpenStreetMap only','hanya OpenStreetMap')+"):c[k]||''")
    a=rep(a,"const h=['name','family','register','tradition','address','postcode','council','local_area','languages','established','placed','evidence','website','latitude','longitude'];","const h=['name','synod_or_network','family','listed_in','address','kecamatan','kelurahan','community','placed','evidence','website','latitude','longitude'];")
    a=rep(a,"[c.n,c.fm,c.dn,c.t,c.a,c.z,c.b,c.nt,c.L.join('; '),c.est||'',c.p,c.ti=='d'?'ACNC register':'OpenStreetMap only',c.w,c.la,c.lo]","[c.n,c.t,c.fm,c.dn,c.a,c.b,c.nt,c.L.join('; '),c.p,c.ti=='d'?'government list':'OpenStreetMap only',c.w,c.la,c.lo]")
    a=rep(a,"a.download='sydney_churches.csv'","a.download='jakarta_churches.csv'")
    a=rep(a,"$('#xst').options[2].textContent='Metro stations only ('+LY.st.filter(s=>s[4]).length+')';","$('#xst').options[2].textContent="+P('MRT stations only (','Hanya stasiun MRT (')+"+LY.st.filter(s=>s[4]).length+')';")
    a=cut(a,"{const o=$('#xsc').options,c=i=>LY.sch.filter(s=>s[3]==i).length;","}$('#ncc')","{const o=$('#xsc').options,c=i=>LY.sch.filter(s=>s[3]==i).length;o[1].textContent="+P('All ','Semua ')+"+LY.sch.length+"+P(' schools and colleges',' sekolah dan perguruan tinggi')+";o[2].textContent="+P('Catholic schools (','Sekolah Katolik (')+"+c(0)+')';o[3].textContent='BPK Penabur ('+c(1)+')';o[4].textContent="+P('Other Christian schools (','Sekolah Kristen lainnya (')+"+c(2)+')';o[5].textContent="+P('Theological colleges and seminaries (','Sekolah tinggi teologi dan seminari (')+"+c(3)+')'}$('#ncc')")
    a=rep(a,"'About this list: '+D.cong.length.toLocaleString()+' Sydney churches with a source'",P('About this list: ','Tentang daftar ini: ')+"+D.cong.length.toLocaleString()+"+P(' Jakarta churches with a source',' gereja di Jakarta yang bersumber'))
    # synod filter: options, state, URL, search
    a=rep(a,"$('#fb').innerHTML='<option value=\"\">Any</option>'+BORO.map(b=>'<option>'+b+'</option>').join('');",
          "$('#fb').innerHTML='<option value=\"\">Any</option>'+BORO.map(b=>'<option>'+b+'</option>').join('');\nconst allS={};D.cong.forEach(c=>allS[c.t]=(allS[c.t]||0)+1);$('#fs').innerHTML='<option value=\"\">'+"+P('All synods and networks','Semua sinode dan jaringan')+"+'</option>'+Object.entries(allS).sort((a,b)=>b[1]-a[1]).map(([l,n])=>'<option value=\"'+esc(l)+'\">'+esc(l)+' ('+n+')</option>').join('');")
    a=rep(a,"function pass(c){if(S.den&&c.g!=S.den)return false;","function pass(c){if(S.den&&c.g!=S.den)return false;if(S.syn&&c.t!=S.syn)return false;")
    a=rep(a,"(c.n+' '+(c.nl||'')+' '+c.a+' '+c.nt+' '+c.b+' '+c.z+' '+c.dn+' '+c.fm+' '+c.L.join(' '))","(c.n+' '+(c.nl||'')+' '+c.a+' '+c.nt+' '+c.b+' '+c.t+' '+c.dn+' '+c.fm+' '+c.L.join(' '))")
    a=rep(a,"const anyFilter=()=>!!(S.den||S.tier||S.bor||S.lang||S.prec||S.q);","const anyFilter=()=>!!(S.den||S.syn||S.tier||S.bor||S.lang||S.prec||S.q);")
    a=rep(a,"S.lang=p.get('l')||'';S.q=p.get('q')||'';","S.lang=p.get('l')||'';S.syn=p.get('s')||'';S.q=p.get('q')||'';")
    a=rep(a,"$('#fl').value=S.lang;$('#q').value=S.q;","$('#fl').value=S.lang;$('#fs').value=S.syn;$('#q').value=S.q;")
    a=rep(a,"bind('#fl','lang',render);","bind('#fl','lang',render);bind('#fs','syn',render);")
    a=rep(a,"if(S.lang)p.set('l',S.lang);","if(S.lang)p.set('l',S.lang);if(S.syn)p.set('s',S.syn);")
    # language switch keeps filters, selected church and map view
    a=rep(a,"if(['find','table','about'].includes(p.get('v')))setView(p.get('v'))})();","if(['find','table','about'].includes(p.get('v')))setView(p.get('v'));{const mv=(p.get('mv')||'').split(',').map(Number);if(mv.length==3&&mv.every(isFinite)){map.setView([mv[0],mv[1]],mv[2]);p.delete('mv');history.replaceState(null,'','#'+p)}}})();\n$('#uxlang').onclick=e=>{e.preventDefault();const p=new URLSearchParams(location.hash.slice(1));const c=map.getCenter();p.set('mv',c.lat.toFixed(5)+','+c.lng.toFixed(5)+','+map.getZoom());location.href=$('#uxlang').getAttribute('href')+'#'+p};")
    a=rep(a,"(c.ti=='d'?'register':'OpenStreetMap')","(c.ti=='d'?"+P('gov. list','daftar pemda')+":'OpenStreetMap')")
    a=rep(a,"'<dl><dt>Residents, June 2025</dt>","'<dl><dt>"+T('Registered residents, 2025','Penduduk terdaftar, 2025')+"</dt>")
    a=rep(a,"<dt>Residents per church within a 15-minute walk</dt><dd>'+fmt('ppc',n.m.ppc[0])+'</dd>","<dt>"+T('Christian residents per church within a 15-minute walk','Penduduk Kristen per gereja dalam 15 menit jalan kaki')+"</dt><dd>'+fmt('cppc',n.m.cppc[0])+'</dd><dt>"+T('All residents per church within a 15-minute walk','Seluruh penduduk per gereja dalam 15 menit jalan kaki')+"</dt><dd>'+fmt('ppc',n.m.ppc[0])+'</dd>")
    a=rep(a,"many churches meet in schools, halls and offices.",T("many churches meet in shop-houses (ruko), offices and homes that no list shows.","banyak gereja beribadah di ruko, kantor dan rumah yang tidak tercatat di daftar mana pun."))
    a=rep(a,"S.lang=p.get('l')||'';S.syn=p.get('s')||'';","S.lang=p.get('l')||'';S.syn=p.get('s')||'';{const fx=(v,M,has)=>{if(!v||has(v))return v;const r=Object.entries(M).find(([e,i])=>e==v||i==v);return r?(has(r[0])?r[0]:has(r[1])?r[1]:''):''};S.syn=fx(S.syn,SYNMAP,v=>D.cong.some(c=>c.t==v));S.lang=fx(S.lang,LMAP,v=>D.cong.some(c=>c.L.includes(v)))}")
    a=open(B+'maps.js').read()+(open(B+'id_data.js').read() if ID else '')+a
    a=rep(a,":k=='ti'?(c.ti=='d'?",":k=='p'?({building:'"+T('building','gedung')+"',gps:'"+T('list point','titik daftar')+"',map:'"+T('map point','titik peta')+"',street:'"+T('street','jalan')+"',area:'"+T('kelurahan centre','tengah kelurahan')+"',none:'"+T('not placed','tidak ditempatkan')+"'})[c.p]:k=='ti'?(c.ti=='d'?")
    # findings + about (both languages)
    x=a.index('function findings(');z=a.index('\n\n/* ---------- views',x)
    a=a[:x]+open(B+('site_text_id.js' if ID else 'site_text.js')).read()+a[z:]
    if not ID:
        a=a.replace('local areas','kelurahan').replace('local area','kelurahan')
    left=[(m.group(0),a[max(0,m.start()-80):m.start()+40]) for m in re.finditer('Sydney|ACNC|SEIFA|A\\$|Census|council',a)]
    for l in left: print('LEFT',lang,l)
    assert not left
    return body,a

def page(lang,body,a):
    ID=lang=='id'
    url='https://churchmaps.org/jakarta/'+('id/' if ID else '')
    desc=(f"Peta gratis {NI} gereja di DKI Jakarta, untuk gereja, sinode, lembaga misi dan peneliti yang merencanakan pelayanan. Gereja dari daftar rumah ibadah Pemprov DKI dan OpenStreetMap di {NB} kecamatan dan {NALL} kelurahan, lengkap dengan sinode atau jaringannya, agama penduduk, RW kumuh, pendidikan, pertumbuhan, akses jalan kaki dan Indeks Kesenjangan Kehadiran Gereja. Daftar bersumber dengan kekurangan yang dinyatakan."
          if ID else f"Free map of {N:,} churches in DKI Jakarta, for churches, synods, mission groups and researchers planning where to serve. Churches from Jakarta government lists of houses of worship and OpenStreetMap across {NB} kecamatan and {NALL} kelurahan, each with its synod or network, plus residents' religion, slum neighbourhoods, schooling, growth, walking access and a Church Presence Gap Index. A sourced directory with stated gaps.")
    title=(f"Peta gereja Jakarta: {NI} gereja per kecamatan dan kelurahan | ChurchMaps" if ID else f"Jakarta church map: {NI} churches by kecamatan and kelurahan | ChurchMaps")
    ogt=(f"Peta {NI} gereja di Jakarta, per kecamatan dan kelurahan" if ID else f"Map of {N:,} Jakarta churches, by kecamatan and kelurahan")
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":url,"url":url,"name":ogt,"inLanguage":lang,"dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/jakarta/#dataset","name":"Jakarta Churches and Jakarta Data","url":"https://churchmaps.org/jakarta/","description":desc,"version":VER,"dateModified":ISO,"datePublished":ISO,"inLanguage":["en","id"],"isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"DKI Jakarta, Indonesia"},"temporalCoverage":"2019/2026"}]}
    head=f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/jakarta/"><link rel="alternate" hreflang="id" href="https://churchmaps.org/jakarta/id/"><link rel="alternate" hreflang="x-default" href="https://churchmaps.org/jakarta/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>{title}</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="ChurchMaps">
<meta property="og:title" content="{ogt}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}"><meta property="og:image" content="https://churchmaps.org/previews/jakarta.png"><meta property="og:locale" content="{'id_ID' if ID else 'en_GB'}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
'''
    dpath='../d.js' if ID else 'd.js'
    return head+STYLE+body+'\n'+LEAF+'\n<script src="'+dpath+'"></script>\n<script>\n'+a+'\n</script>\n<script src="'+('../../' if ID else '../')+'vendor/track.js" data-map="Jakarta"></script>\n</body>\n</html>\n'

LANGS=sys.argv[1:] or ['en','id']
os.makedirs(R+'jakarta/id',exist_ok=True);os.makedirs(R+'jakarta/data',exist_ok=True)
open(R+'jakarta/d.js','w').write('var D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n')
for lang in LANGS:
    body,a=build(lang)
    out=page(lang,body,a)
    if lang=='id':
        sys.path.insert(0,B);import id_strings
        out=id_strings.apply(out)
    open(R+('jakarta/id/index.html' if lang=='id' else 'jakarta/index.html'),'w').write(out)
    print('written',lang,len(out))
# downloads
PL={'building':'church building (OpenStreetMap)','gps':'government list coordinates','map':'base map or OpenStreetMap point','street':'street of the listed address','area':'kelurahan centre (approximate)','none':'not placed'}
with open(R+'jakarta/data/jakarta_churches.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['id','name','synod_or_network','synod_basis','family','listed_in','address','kecamatan','kelurahan','kota','community_in_name','placed','evidence','website','latitude','longitude'])
    for c in sorted(D['cong'],key=lambda c:c['n']):
        w.writerow([c['id'],c['n'],c['t'],c['tb'],c['fm'],c['dn'],c['a'],c['b'],c['nt'],c['r'],'; '.join(c['lt']),PL[c['p']],'government list' if c['ti']=='d' else 'OpenStreetMap only',c['w'],c['la'] if c['la'] is not None else '',c['lo'] if c['lo'] is not None else ''])
gj={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':c['id'],'name':c['n'],'synod_or_network':c['t'],'family':c['fm'],'kecamatan':c['b'],'kelurahan':c['nt'],'placed':PL[c['p']],'evidence':'government list' if c['ti']=='d' else 'OpenStreetMap only'},'geometry':{'type':'Point','coordinates':[c['lo'],c['la']]}} for c in D['cong'] if c['la'] is not None]}
json.dump(gj,open(R+'jakarta/data/jakarta_churches.geojson','w'),ensure_ascii=False)
K=['pop','chg','dens','sexr','chr','prot','cath','isl','bud','hin','khc','kep','kum','kumn','kumb','rw','elow','ehigh','ch','chn','cppc','ppc','beyond','gap']
with open(R+'jakarta/data/jakarta_kelurahan.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['kode','kelurahan','kecamatan','kota']+K+['gap_rank','gap_rank_p5','gap_rank_p95','part_christians_per_church','part_no_church_in_walk','part_need','part_growth','robust_top_fifth'])
    for ft in D['nta']['features']:
        p=ft['properties'];m=p['m'];gr=p.get('gr')
        w.writerow([p['id'],p['n'],p['b'],p['r']]+[(m[k][0] if k in m and m[k][0] is not None else '') for k in K]+([gr[0],gr[1],gr[2]]+gr[3] if gr else ['']*7)+['yes' if p.get('cc')=='l' else ''])
print('downloads written')
