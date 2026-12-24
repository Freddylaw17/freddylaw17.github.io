"""Make the Arabic page cairo/ar/index.html (right-to-left) from the English page cairo/index.html,
and add the language button to the English page (idempotent).
Usage: python3 am_page.py /path/to/site   (run after aa_page.py)
Method as bangkok th_page.py: head rewritten, findings()/about() replaced by fa_am.js,
explicit replacements, then every English text atom in the body and app script looked up
in am_dict.AM. Data stay English in D; Amharic labels are swapped in by a script run before the app.
First draft: not reviewed by a native Amharic speaker (said on the page)."""
import re, json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ar_dict import AR as AM

SITE = sys.argv[1]
ENP = os.path.join(SITE, 'cairo/index.html')
src = open(ENP).read()

def rep_in(s, a, b, n=1):
    c = s.count(a)
    assert c == n, (c, a[:90])
    return s.replace(a, b)

BTN = ('<a class="uxcopy langsw" id="langsw" href="ar/" lang="ar" hreflang="ar" title="العربية (العرض نفسه)" aria-label="التحويل إلى العربية" '
       'onclick="this.href=this.getAttribute(\'href\').split(\'#\')[0]+location.hash" style="text-decoration:none">🌐 العربية</a> ')
if 'id="langsw"' not in src:
    src = rep_in(src, '<button type="button" class="uxcopy" id="uxcopy">Copy link</button>',
                 BTN + '<button type="button" class="uxcopy" id="uxcopy">Copy link</button>')
    open(ENP, 'w').write(src)
if 'weightings of its four parts' in src:
    src = src.replace('weightings of its four parts', 'weightings of its three parts')
    open(ENP, 'w').write(src)
EN = src
s = EN

DD = json.loads(src[src.index('const D=')+8:][:json.JSONDecoder().raw_decode(src[src.index('const D=')+8:])[1]])
N = len(DD['cong']); NS = sum(1 for c in DD['cong'] if c['ti']=='s'); NO = N-NS; NA = len(DD['nta']['features']); NB = len(DD['boro'])
DESC = (f'خريطة مجانية لـ{N} كنيسة لها مصدر عام في القاهرة الكبرى، للكنائس والطوائف والهيئات والباحثين الذين يخططون أين يخدمون: '
        f'كنائس قبطية أرثوذكسية وكاثوليكية وإنجيلية وأسقفية وغيرها من OpenStreetMap ({NS}) وOverture Maps ({NO})، '
        f'في {NB} حياً و{NA} شياخة، مع تقديرات السكان لعام 2025 والنمو وثروة الأسر وإمكانية الوصول سيراً ومؤشر فجوة الحضور الكنسي. '
        'دليل موثّق المصادر بنواقص معلنة.')
TITLE_OG = f'خريطة {N} كنيسة في القاهرة حسب الشياخة'
hi = s.index('</script>', s.index('application/ld+json')) + 9
H = s[:hi]
endesc = re.search(r'<meta name="description" content="([^"]+)">', H).group(1)
H = H.replace('<html lang="en">', '<html lang="ar" dir="rtl">').replace(endesc, DESC)
# og:description may be a longer English text than meta description after seo_pages: replace any og:description too
m = re.search(r'<meta property="og:description" content="([^"]+)">', H)
if m and m.group(1) != DESC:
    H = H.replace(m.group(0), '<meta property="og:description" content="' + DESC + '">')
H = rep_in(H, '<link rel="canonical" href="https://churchmaps.org/cairo/">', '<link rel="canonical" href="https://churchmaps.org/cairo/ar/">')
H = re.sub(r'<title>[^<]*</title>', f'<title>خريطة كنائس القاهرة: {N} كنيسة حسب الشياخة | Church Maps</title>', H, count=1)
ENOG = f'content="Map of {N:,} Cairo churches, by shiakha"'
H = rep_in(H, ENOG, 'content="' + TITLE_OG + '"', H.count(ENOG))
H = rep_in(H, '<meta property="og:url" content="https://churchmaps.org/cairo/">', '<meta property="og:url" content="https://churchmaps.org/cairo/ar/">')
H = rep_in(H, 'content="en_GB"', 'content="ar_EG"')
H = rep_in(H, 'family=Public+Sans:wght@400;500;600;700&', 'family=Public+Sans:wght@400;500;600;700&family=Noto+Sans+Arabic:wght@400;500;600;700&')
ld = json.loads(H[H.index('{"@context"'):H.rindex('</script>')])
g = ld['@graph']
g[1].update({'@id': 'https://churchmaps.org/cairo/ar/', 'url': 'https://churchmaps.org/cairo/ar/', 'name': TITLE_OG, 'inLanguage': 'ar'})
g[2].update({'name': 'كنائس القاهرة وبيانات القاهرة', 'url': 'https://churchmaps.org/cairo/ar/', 'description': DESC, 'inLanguage': 'ar'})
if isinstance(g[2].get('spatialCoverage'), dict):
    g[2]['spatialCoverage']['name'] = 'القاهرة الكبرى، مصر'
H = H[:H.index('{"@context"')] + json.dumps(ld, ensure_ascii=False) + '</script>'
assert 'Free map' not in H, 'English description left in head'
s = H + s[hi:]
s = rep_in(s, '--f-display:"Bricolage Grotesque","Segoe UI"', '--f-display:"Noto Sans Arabic","Bricolage Grotesque","Segoe UI"')
s = rep_in(s, '--f-body:"Public Sans",system-ui', '--f-body:"Noto Sans Arabic","Public Sans",system-ui')
s = rep_in(s, '</head>', '<style>/* right-to-left page: the map itself stays left-to-right */#map,.leaflet-container,.leaflet-control-container{direction:ltr}.num,td.num,th.num{direction:ltr;unicode-bidi:isolate}</style>\n</head>')

# noscript in Amharic
ni = s.index('<noscript><div'); nj = s.index('</noscript>', ni) + 11
NOS = ('<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.6 system-ui,sans-serif" dir="rtl"><h1>كنائس القاهرة وبيانات القاهرة</h1>'
       f'<p>خريطة مجانية ومفتوحة لـ{N} كنيسة لها مصدر عام في القاهرة الكبرى ({NB} حياً و{NA} شياخة): {NS} من OpenStreetMap و{NO} من بيانات Overture Maps المفتوحة، '
       'مصنّفة إلى قبطية أرثوذكسية وكاثوليكية وإنجيلية (سنودس النيل) وأسقفية وإخوة وخمسينية وغيرها، بأسمائها بالعربية والإنجليزية. '
       'تبيّن ألوان الشياخات تقديرات السكان لعام 2025، والنمو منذ 2020، وثروة الأسر، وإمكانية الوصول إلى الكنائس سيراً، ومؤشر فجوة الحضور الكنسي من ثلاثة أجزاء.</p>'
       '<p>هذا دليل موثّق المصادر وليس تعداداً؛ كنائس كثيرة غير مدرجة بعد. تحتاج الخريطة التفاعلية إلى JavaScript. هذه الصفحة العربية مسودة أولى لم يراجعها متحدث أصلي بعد.</p>'
       '<p>انظر أيضاً: <a href="/cairo/" lang="en" hreflang="en">English version</a> · <a href="/london/">London church map</a> · <a href="/">Church Maps</a>. إعداد Freddy Law.</p></div></noscript>')
s = s[:ni] + NOS + s[nj:]

# findings + about
i = s.index('function findings(){'); j = s.index('/* ---------- views, panels, controls */')
FA = open(os.path.join(HERE, 'fa_ar.js')).read()
s = s[:i] + '\0FA\0' + s[j:]

SC = {'El Tebbin':'التبين','Helwan':'حلوان','El Maasara':'المعصرة','15th of May':'15 مايو','Tura':'طرة','Maadi':'المعادي','El Basatin':'البساتين','Dar El Salam':'دار السلام','Old Cairo (Masr El Qadima)':'مصر القديمة','El Sayeda Zeinab':'السيدة زينب','El Khalifa':'الخليفة','El Mokattam':'المقطم','Manshiyet Nasser':'منشأة ناصر','El Darb El Ahmar':'الدرب الأحمر','El Muski':'الموسكي','Abdeen':'عابدين','Qasr El Nil':'قصر النيل','Zamalek':'الزمالك','Bulaq':'بولاق','El Azbakiya':'الأزبكية','Bab El Shaariya':'باب الشعرية','El Gamaliya':'الجمالية','El Daher':'الظاهر','El Wayli':'الوايلي','Hadayek El Qubba':'حدائق القبة','El Sharabiya':'الشرابية','Shubra':'شبرا','Rod El Farag':'روض الفرج','El Sahel':'الساحل','El Zawya El Hamra':'الزاوية الحمراء','El Amiriya':'الأميرية','El Zeitoun':'الزيتون','El Matariya':'المطرية','Ein Shams':'عين شمس','El Marg':'المرج','El Salam 1':'أول السلام','El Salam 2':'ثان السلام','El Nozha':'النزهة','Heliopolis (Masr El Gedida)':'مصر الجديدة','Nasr City 1':'أول مدينة نصر','Nasr City 2':'ثان مدينة نصر','New Cairo 1':'أول القاهرة الجديدة','New Cairo 2':'ثان القاهرة الجديدة','New Cairo 3':'ثالث القاهرة الجديدة','El Shorouk':'الشروق','Badr':'بدر',
 'Shubra El Kheima 1':'أول شبرا الخيمة','Shubra El Kheima 2':'ثان شبرا الخيمة','El Khusus':'الخصوص','El Obour':'العبور','Imbaba':'إمبابة','El Agouza':'العجوزة','Dokki':'الدقي','Giza':'الجيزة','Bulaq El Dakrour':'بولاق الدكرور','El Omraniya':'العمرانية','El Talbiya':'الطالبية','El Haram':'الهرم','Abu El Nomros':'أبو النمرس','El Warraq':'الوراق','Sheikh Zayed':'الشيخ زايد','6th of October 1':'أول 6 أكتوبر','6th of October 2':'ثان 6 أكتوبر','6th of October 3':'ثالث 6 أكتوبر'}
GOVA = {'Cairo':'محافظة القاهرة','Giza':'محافظة الجيزة','Qalyubia':'محافظة القليوبية'}
FT = {'O':'قبطية أرثوذكسية','R':'أرثوذكسية أخرى (روم وأرمن وسريان وغيرهم)','C':'كاثوليكية (أقباط كاثوليك ولاتين وطقوس شرقية)','P':'إنجيلية (مشيخية، سنودس النيل)','E':'أسقفية (أنجليكانية)','B':'الإخوة والمعمدانية','M':'الميثودست والقداسة','T':'خمسينية ورسولية','S':'السبتيون (الأدفنتست)','I':'مستقلة أو غير محددة'}
NW = {'Coptic Orthodox Church':'الكنيسة القبطية الأرثوذكسية','Coptic Orthodox Church (judged from its Coptic dedication)':'الكنيسة القبطية الأرثوذكسية (مُستنتج من اسم القديس)','Evangelical Church of Egypt (Synod of the Nile)':'الكنيسة الإنجيلية المشيخية بمصر (سنودس النيل الإنجيلي)','Catholic Church, Latin rite (Apostolic Vicariate of Alexandria)':'الكنيسة الكاثوليكية، الطقس اللاتيني (النيابة الرسولية بالإسكندرية)','Catholic Church (rite not given)':'الكنيسة الكاثوليكية (الطقس غير مذكور)','Apostolic Church of Egypt':'الكنيسة الرسولية بمصر','Greek Orthodox Patriarchate of Alexandria':'بطريركية الروم الأرثوذكس بالإسكندرية','Holiness Revival Church (Nahdet El Qadasa)':'كنيسة نهضة القداسة','Brethren Church (Plymouth Brethren)':'كنيسة الإخوة','Episcopal/Anglican Diocese of Egypt':'الإيبارشية الأسقفية (الأنجليكانية) بمصر','Coptic Catholic Church':'كنيسة الأقباط الكاثوليك','Church of God (Egypt)':'كنيسة الله بمصر','Maronite Catholic Church':'الكنيسة المارونية','Baptist churches':'الكنائس المعمدانية','Seventh-day Adventist Church':'كنيسة السبتيين (الأدفنتست)','Melkite Greek Catholic Church':'كنيسة الروم الكاثوليك','Ethiopian Orthodox Tewahedo Church':'الكنيسة الإثيوبية الأرثوذكسية','Armenian Apostolic Church':'كنيسة الأرمن الأرثوذكس','Chaldean Catholic Church':'الكنيسة الكلدانية','Armenian Catholic Church':'كنيسة الأرمن الكاثوليك','Redeemed Christian Church of God':'كنيسة الله المسيحية المفدية (RCCG)','Pentecostal (network not identified)':'خمسينية (الشبكة غير محددة)','Assemblies of God':'جماعات الله','Russian Orthodox Church':'الكنيسة الروسية الأرثوذكسية','Syriac Orthodox Church':'كنيسة السريان الأرثوذكس','Free Methodist Church of Egypt':'الكنيسة الميثودستية الحرة بمصر','Church of the Nazarene':'كنيسة الناصري','Syriac Catholic Church':'كنيسة السريان الكاثوليك'}
GS = {'Walk limit 10 minutes (800 m)':'حد المشي 10 دقائق (800 م)','Walk limit 20 minutes (1,600 m)':'حد المشي 20 دقيقة (1,600 م)','Without residents per church':'بدون «السكان لكل كنيسة»','Without lower wealth':'بدون «انخفاض الثروة»','Without growth':'بدون «النمو»'}
J = lambda o: json.dumps(o, ensure_ascii=False)
di = s.index('const D=') + 8
_, dend = json.JSONDecoder().raw_decode(s[di:]); dend += di
assert s[dend] == ';'
PRE = (';\n(function(){const SC=' + J(SC) + ',FT=' + J(FT) + ',NW=' + J(NW) + ',GS=' + J(GS) + ';const FN={};'
       "D.fam.forEach(f=>{FN[f[1]]=FT[f[0]]||f[1];f[1]=FT[f[0]]||f[1]});"
       "D.boro.forEach(f=>{const p=f.properties;p.ne=p.n;p.n=SC[p.n]||p.n});"
       "const GOVA=" + J(GOVA) + ";const NTT={};D.nta.features.forEach(f=>{const p=f.properties;const a=p.na||p.n;NTT[p.n]=a;p.ne=p.n;p.be=p.b;p.n=a;p.b=SC[p.b]||p.b;p.r=GOVA[p.r]||p.r});"
       "D.cong.forEach(c=>{c.nte=c.nt;c.be=c.b;c.nt=NTT[c.nt]||c.nt;c.b=SC[c.b]||c.b;c.fm=FT[c.g]||c.fm;c.t=FN[c.t]||c.t;c.dne=c.dn;c.dn=NW[c.dn]||c.dn;c.lt=(c.lt||[]).map(l=>NW[l]||l);"
       "if(c.n=='Unnamed church')c.n='كنيسة بلا اسم';else if(c.n=='Unnamed Coptic Orthodox church')c.n='كنيسة قبطية أرثوذكسية بلا اسم';else if(c.n=='Unnamed Catholic church')c.n='كنيسة كاثوليكية بلا اسم';"
       "if(c.nl){c.ne=c.n;c.n=c.nl.replace(/^[^\\p{L}\\p{N}]+/u,'');c.nl=c.ne}});"
       "const tg=o=>Object.fromEntries(Object.entries(o).map(([k,v])=>[GS[k]||k,v]));D.gap.sens=tg(D.gap.sens);D.gap.drop=tg(D.gap.drop)})();")
s = s[:dend] + PRE + s[dend + 1:]

def rep(a, b, n=1):
    global s
    s = rep_in(s, a, b, n)

rep(BTN.split(' onclick=')[0], '<a class="uxcopy langsw" id="langsw" href="../" lang="en" hreflang="en" title="English version (same view)" aria-label="Switch to English"')
rep('style="text-decoration:none">🌐 العربية</a>', 'style="text-decoration:none">🌐 English</a>')
EN_NOTICE = re.search(r'<div class="notice" role="note">(.*?)</div>', s).group(1)
rep(EN_NOTICE, '<b>دليل موثّق المصادر، وليس تعداداً.</b> <span id="ntot"></span> كنيسة معروضة: <span id="ns"></span> من OpenStreetMap و'
    '<span id="no"></span> من بيانات Overture Maps المفتوحة<span id="nd" hidden></span>. كنائس كثيرة، قبطية أرثوذكسية وكاثوليكية وبروتستانتية، غير مدرجة بعد. '
    'لا تُعرض إلا المباني التي تعرّف نفسها علناً ككنائس، ولا تُعرض الاجتماعات في البيوت أبداً. قلة النقاط في شياخة تعني «لم تُجمع بعد» لا «لا توجد كنيسة». <i>مسودة عربية لم تُراجع بعد.</i>')
rep("(s[7]?s[7]+' church'+(s[7]>1?'es':'')+' on this map within 500 m'", "(s[7]?s[7]+' كنيسة على هذه الخريطة في نطاق 500 م'")
rep("(i==3?'seminary':n+' school')", "(i==3?'كلية لاهوتية':'مدرسة '+n)")
rep('>station<', '>محطة<')
rep('<script src="../vendor/track.js"', '<script src="../../vendor/track.js"')
rep("$('#tcount').textContent=rows.length.toLocaleString()+' churches'", "$('#tcount').textContent=rows.length.toLocaleString()+' كنيسة'")
rep('Darker areas have a <b>higher</b> figure.', 'المناطق الأدكن لها رقم <b>أعلى</b>.')
rep("(d<1000?Math.round(d/10)*10+' m'", "(d<1000?Math.round(d/10)*10+' م'")
rep("+' km')", "+' كم')", s.count("+' km')"))
rep("'About this list: '+D.cong.length.toLocaleString()+' Cairo churches with a source'",
    "'عن هذه القائمة: '+D.cong.length.toLocaleString()+' كنيسة في القاهرة لها مصدر'")
rep("if(!(c.n+' '+(c.nl||'')+' '+c.a", "if(!(c.n+' '+(c.ne||'')+' '+(c.nte||'')+' '+(c.be||'')+' '+(c.nl||'')+' '+c.a")
rep("'<br><span lang=\"ar\" style=\"font-weight:600\">'", "'<br><span lang=\"en\" dir=\"ltr\" style=\"font-weight:600\">'")
rep("<dt>English name</dt><dd>spelled by machine from the Arabic name</dd>", "<dt>الاسم بالإنجليزية</dt><dd>كُتب آلياً من الاسم العربي</dd>")
rep("' of '+NG+' (1 = largest gap)", "' من '+NG+' (1 = أكبر فجوة)")
if '<a href="data/cairo' in s: rep('<a href="data/cairo', '<a href="../data/cairo', s.count('<a href="data/cairo'))

# atoms in the body and the app script (not Leaflet, not the data)
bstart = s.index('<body')
blocks = [(m.start(), m.end()) for m in re.finditer(r'<script\b[^>]*>.*?</script>', s, flags=re.S)]
lf = [b for b in blocks if 'Leaflet 1.9.4' in s[b[0]:b[0] + 200]][0]
di = s.index('const D=') + 8
_, dend = json.JSONDecoder().raw_decode(s[di:]); dend += di
used = set()
def tr(seg):
    def f(m):
        t = m.group(0)
        if t in AM:
            used.add(t); return AM[t]
        return t
    return re.sub(r"[^'\"<>`\0]+", f, seg)
out = s[:bstart] + tr(s[bstart:lf[0]]) + s[lf[0]:dend] + tr(s[dend:])
out = out.replace('\0FA\0', FA)
os.makedirs(os.path.join(SITE, 'cairo/ar'), exist_ok=True)
open(os.path.join(SITE, 'cairo/ar/index.html'), 'w').write(out)
print('unused atoms:', [k for k in AM if k not in used])
