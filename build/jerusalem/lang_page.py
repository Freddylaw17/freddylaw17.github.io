"""Make jerusalem/ar/index.html (Arabic, RTL) and jerusalem/he/index.html (Hebrew, RTL) from the English page
jerusalem/index.html, and add the two language buttons to the English page (idempotent).
Usage: python3 lang_page.py /path/to/site
Method as cairo ar_page.py: head rewritten, findings()/about() replaced by fa_<lang>_j.js, explicit replacements,
then every English text atom in the body and app script looked up in the language dictionary. Data stay English in D;
local labels are swapped in by a script run before the app. First drafts, not reviewed by native speakers (said on the pages)."""
import re, json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ar_dict import AR as AR0
import jlm_dict, jlm_extra, jlm_data_tr as T

SITE = sys.argv[1]
ENP = os.path.join(SITE, 'jerusalem/index.html')
src = open(ENP).read()

def rep_in(s, a, b, n=1):
    c = s.count(a)
    assert c == n, (c, a[:100])
    return s.replace(a, b)

KEEP = "onclick=\"this.href=this.getAttribute('href').split('#')[0]+location.hash\" style=\"text-decoration:none\""
def btn(href, lang, label, title):
    return f'<a class="uxcopy langsw" href="{href}" lang="{lang}" hreflang="{lang}" title="{title}" aria-label="{title}" {KEEP}>🌐 {label}</a> '
B_AR = lambda pre: btn(pre + 'ar/', 'ar', 'العربية', 'العربية (العرض نفسه)')
B_HE = lambda pre: btn(pre + 'he/', 'he', 'עברית', 'עברית (אותה תצוגה)')
B_EN = btn('../', 'en', 'English', 'English version (same view)')
COPY = '<button type="button" class="uxcopy" id="uxcopy">Copy link</button>'
GROUP_EN = '<span id="langsw">' + B_AR('') + B_HE('') + '</span>'
if 'id="langsw"' not in src:
    src = rep_in(src, COPY, GROUP_EN + COPY)
    open(ENP, 'w').write(src)
EN = src

DD = json.loads(EN[EN.index('const D=') + 8:][:json.JSONDecoder().raw_decode(EN[EN.index('const D=') + 8:])[1]])
N = len(DD['cong']); NS = sum(1 for c in DD['cong'] if c['ti'] == 's'); NO = N - NS; NA = len(DD['nta']['features']); NB = len(DD['boro'])
J = lambda o: json.dumps(o, ensure_ascii=False)

L = {
 'ar': dict(
   AT={**AR0, **jlm_dict.AR, **jlm_extra.AR}, font='Noto+Sans+Arabic', fontname='Noto Sans Arabic', locale='ar_PS', city='القدس',
   group='<span id="langsw">' + B_EN + B_HE('../') + '</span>',
   desc=f'خريطة مجانية لـ{N} كنيسة في القدس لها مصدر عام، رُوجعت كل واحدة يدوياً، للكنائس والهيئات الكنسية والحجاج والباحثين: روم أرثوذكس ولاتين وكاثوليك شرقيون وأرمن وسريان وأقباط وأحباش وروس وأنجليكان ولوثريون وإنجيليون ومسيانيون، مع نوع كل كنيسة، في {NA} منطقة تعداد و{NB} ربعاً إحصائياً، مع أرقام تعداد 2022 وإمكانية الوصول سيراً. دليل موثّق المصادر بنواقص معلنة.',
   ogt=f'خريطة {N} كنيسة في القدس حسب منطقة التعداد', title=f'خريطة كنائس القدس: {N} كنيسة حسب منطقة التعداد | Church Maps',
   dsname='كنائس القدس وبيانات القدس', place='القدس (منطقة البلدية المستخدمة في تعداد 2022)',
   nos=('<h1>كنائس القدس وبيانات القدس</h1>'
        f'<p>خريطة مجانية ومفتوحة لـ{N} كنيسة لها مصدر عام في القدس، رُوجعت كل واحدة يدوياً: روم أرثوذكس وكاثوليك وأرمن وسريان وأقباط وأحباش وروس وروم كاثوليك وأنجليكان ولوثريون وإنجيليون وجماعات مسيانية، مع تحديد ما إذا كانت رعية محلية أو موقعاً مقدساً أو كنيسة دير، وبأسمائها بالعربية والعبرية والإنجليزية. تغطي منطقة بلدية القدس كما تستخدمها دائرة الإحصاء المركزية الإسرائيلية في تعداد 2022 ({NA} منطقة تعداد في {NB} ربعاً، بما فيها القدس الشرقية المتنازع على وضعها).</p>'
        '<p>هذا دليل موثّق المصادر وليس تعداداً: كثير من الجماعات الصغيرة غير مدرج بعد. تحتاج الخريطة التفاعلية إلى JavaScript. هذه الصفحة العربية مسودة أولى لم يراجعها متحدث أصلي بعد.</p>'
        '<p>انظر أيضاً: <a href="/jerusalem/" lang="en" hreflang="en">English version</a> · <a href="/jerusalem/he/" lang="he" hreflang="he">עברית</a> · <a href="/cairo/ar/">خريطة كنائس القاهرة</a> · <a href="/">Church Maps</a>. إعداد Freddy Law.</p>'),
   notice=('<b>دليل موثّق المصادر، وليس تعداداً.</b> <span id="ntot"></span> كنيسة معروضة، كل واحدة رُوجعت يدوياً: <span id="ns"></span> من OpenStreetMap و'
           '<span id="no"></span> من بيانات Overture Maps المفتوحة<span id="nd" hidden></span>. كثير من الجماعات الصغيرة التي تجتمع في قاعات غير مدرج بعد. '
           'لا تُعرض إلا مباني الكنائس العامة وأماكن الاجتماع المعلنة، ولا تُعرض الاجتماعات في البيوت أبداً. المنطقة هي حدود بلدية القدس المستخدمة في تعداد إسرائيل لعام 2022، وتشمل القدس الشرقية المتنازع على وضعها. <i>مسودة عربية لم تُراجع بعد.</i>'),
   ln='nl', lnlabel='Arabic name', enlabel='الاسم بالإنجليزية', anm='na', qk='qa', qword='الربع',
   unnamed='كنيسة',
   reps=[("' church'+(s[7]>1?'es':'')+' on this map within 500 m'", "' كنيسة على هذه الخريطة في نطاق 500 م'"),
         ("$('#tcount').textContent=rows.length.toLocaleString()+' churches'", "$('#tcount').textContent=rows.length.toLocaleString()+' كنيسة'"),
         ('Darker areas have a <b>higher</b> figure.', 'المناطق الأدكن لها رقم <b>أعلى</b>.'),
         ("(d<1000?Math.round(d/10)*10+' m'", "(d<1000?Math.round(d/10)*10+' م'"),
         ("'<dt>Hebrew name</dt>", "'<dt>الاسم بالعبرية</dt>"),
         ('>station<', '>محطة<'), ("(i==3?'seminary':n+' school')", "(i==3?'كلية لاهوتية':'مدرسة '+n)")]),
 'he': dict(
   AT={**jlm_dict.HE, **jlm_extra.HE}, font='Noto+Sans+Hebrew', fontname='Noto Sans Hebrew', locale='he_IL', city='ירושלים',
   group='<span id="langsw">' + B_EN + B_AR('../') + '</span>',
   desc=f'מפה חינמית של {N} כנסיות בירושלים עם מקור ציבורי, כל אחת נבדקה ידנית, לכנסיות, לגופים כנסייתיים, לצליינים ולחוקרים: יוונים-אורתודוקסים, לטינים וקתולים מזרחיים, ארמנים, סורים, קופטים, אתיופים, רוסים, אנגליקנים, לותרנים, אוונגלים ומשיחיים, עם סוג כל כנסייה, ב-{NA} אזורי מפקד ו-{NB} רבעים, עם נתוני מפקד 2022 ונגישות בהליכה. מדריך מבוסס מקורות עם פערים מוצהרים.',
   ogt=f'מפה של {N} כנסיות בירושלים לפי אזור מפקד', title=f'מפת הכנסיות של ירושלים: {N} כנסיות לפי אזור מפקד | Church Maps',
   dsname='כנסיות ירושלים ונתוני ירושלים', place='ירושלים (השטח העירוני ששימש את מפקד 2022)',
   nos=('<h1>כנסיות ירושלים ונתוני ירושלים</h1>'
        f'<p>מפה חינמית ופתוחה של {N} כנסיות עם מקור ציבורי בירושלים, כל אחת נבדקה ידנית: יוונים-אורתודוקסים, קתולים, ארמנים, סורים, קופטים, אתיופים, רוסים, מלכיטים, אנגליקנים, לותרנים, אוונגלים וקהילות משיחיות, עם ציון אם זו קהילה מקומית, מקום קדוש או כנסיית מנזר, ושמות בעברית, בערבית ובאנגלית. המפה מכסה את השטח העירוני של ירושלים כפי שהלשכה המרכזית לסטטיסטיקה השתמשה בו במפקד 2022 ({NA} אזורי מפקד ב-{NB} רבעים, כולל מזרח ירושלים, שמעמדה שנוי במחלוקת).</p>'
        '<p>זהו מדריך מבוסס מקורות ולא מפקד: קהילות קטנות רבות עדיין חסרות. המפה האינטראקטיבית דורשת JavaScript. העמוד העברי הוא טיוטה ראשונה שטרם נבדקה בידי דובר שפת אם.</p>'
        '<p>ראו גם: <a href="/jerusalem/" lang="en" hreflang="en">English version</a> · <a href="/jerusalem/ar/" lang="ar" hreflang="ar">العربية</a> · <a href="/london/">London church map</a> · <a href="/">Church Maps</a>. הוכן בידי Freddy Law.</p>'),
   notice=('<b>מדריך מבוסס מקורות, לא מפקד.</b> מוצגות <span id="ntot"></span> כנסיות, כל אחת נבדקה ידנית: <span id="ns"></span> מ-OpenStreetMap ו-'
           '<span id="no"></span> מנתוני המקומות הפתוחים של Overture Maps<span id="nd" hidden></span>. קהילות קטנות רבות המתכנסות באולמות עדיין אינן ברשימה. '
           'מוצגים רק בנייני כנסיות ציבוריים ומקומות מפגש מפורסמים; מפגשים בבתים אינם מוצגים לעולם. האזור הוא גבול עיריית ירושלים ששימש את מפקד 2022, והוא כולל את מזרח ירושלים, שמעמדה שנוי במחלוקת. <i>טיוטה עברית שטרם נבדקה.</i>'),
   ln='nh', lnlabel='Hebrew name', enlabel='שם באנגלית', anm='nh', qk='qh', qword='רובע',
   unnamed='כנסייה',
   reps=[("' church'+(s[7]>1?'es':'')+' on this map within 500 m'", "' כנסיות במפה זו בטווח 500 מ׳'"),
         ("$('#tcount').textContent=rows.length.toLocaleString()+' churches'", "$('#tcount').textContent=rows.length.toLocaleString()+' כנסיות'"),
         ('Darker areas have a <b>higher</b> figure.', 'לאזורים כהים יותר יש ערך <b>גבוה</b> יותר.'),
         ("(d<1000?Math.round(d/10)*10+' m'", "(d<1000?Math.round(d/10)*10+' מ׳'"),
         ("'<dt>Arabic name</dt>", "'<dt>שם בערבית</dt>"),
         ('>station<', '>תחנה<'), ("(i==3?'seminary':n+' school')", "(i==3?'סמינר':'בית ספר '+n)")]),
}

for lang, P in L.items():
    s = EN
    AT = P['AT']
    hi = s.index('</script>', s.index('application/ld+json')) + 9
    H = s[:hi]
    endesc = re.search(r'<meta name="description" content="([^"]+)">', H).group(1)
    H = H.replace('<html lang="en">', f'<html lang="{lang}" dir="rtl">').replace(endesc, P['desc'])
    m = re.search(r'<meta property="og:description" content="([^"]+)">', H)
    if m: H = H.replace(m.group(0), '<meta property="og:description" content="' + P['desc'] + '">')
    url = f'https://churchmaps.org/jerusalem/{lang}/'
    H = rep_in(H, '<link rel="canonical" href="https://churchmaps.org/jerusalem/">', f'<link rel="canonical" href="{url}">')
    H = re.sub(r'<title>[^<]*</title>', '<title>' + P['title'] + '</title>', H, count=1)
    ENOG = f'content="Map of {N:,} Jerusalem churches, by census area"'
    H = rep_in(H, ENOG, 'content="' + P['ogt'] + '"', H.count(ENOG))
    H = rep_in(H, '<meta property="og:url" content="https://churchmaps.org/jerusalem/">', f'<meta property="og:url" content="{url}">')
    H = rep_in(H, 'content="en_GB"', f'content="{P["locale"]}"')
    H = rep_in(H, 'family=Public+Sans:wght@400;500;600;700&', f'family=Public+Sans:wght@400;500;600;700&family={P["font"]}:wght@400;500;600;700&')
    ld = json.loads(H[H.index('{"@context"'):H.rindex('</script>')])
    g = ld['@graph']
    g[1].update({'@id': url, 'url': url, 'name': P['ogt'], 'inLanguage': lang})
    g[2].update({'name': P['dsname'], 'url': url, 'description': P['desc'], 'inLanguage': lang})
    g[2]['spatialCoverage']['name'] = P['place']
    H = H[:H.index('{"@context"')] + json.dumps(ld, ensure_ascii=False) + '</script>'
    assert 'Free map' not in H, 'English description left in head'
    s = H + s[hi:]
    s = rep_in(s, '--f-display:"Bricolage Grotesque","Segoe UI"', f'--f-display:"{P["fontname"]}","Bricolage Grotesque","Segoe UI"')
    s = rep_in(s, '--f-body:"Public Sans",system-ui', f'--f-body:"{P["fontname"]}","Public Sans",system-ui')
    s = rep_in(s, '</head>', '<style>/* right-to-left page: the map itself stays left-to-right */#map,.leaflet-container,.leaflet-control-container{direction:ltr}.num,td.num,th.num{direction:ltr;unicode-bidi:isolate}</style>\n</head>')
    ni = s.index('<noscript><div'); nj = s.index('</noscript>', ni) + 11
    s = s[:ni] + '<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.6 system-ui,sans-serif" dir="rtl">' + P['nos'] + '</div></noscript>' + s[nj:]
    i = s.index('function findings(){'); j = s.index('/* ---------- views, panels, controls */')
    FA = open(os.path.join(HERE, f'fa_{lang}_j.js')).read()
    s = s[:i] + '\0FA\0' + s[j:]
    # labels swapped into the data before the app runs
    QN = {}
    for f in DD['nta']['features']:
        p = f['properties']; QN[p['b']] = re.sub(r'^Quarter (\d+) .*', lambda m: P['qword'] + ' ' + m.group(1), p['b']) + ' (' + p[P['qk']] + ')'
    for f in DD['boro']:
        assert f['properties']['n'] in QN, f['properties']['n']
    di = s.index('const D=') + 8
    _, dend = json.JSONDecoder().raw_decode(s[di:]); dend += di
    assert s[dend] == ';'
    PRE = (';\n(function(){const FT=' + J(T.FT[lang]) + ',NW=' + J(T.NW[lang]) + ',KN=' + J(T.KN[lang]) + ',REL=' + J(T.REL[lang]) + ',QN=' + J(QN) + ';const FN={};'
           "D.fam.forEach(f=>{FN[f[1]]=FT[f[0]]||f[1];f[1]=FT[f[0]]||f[1]});"
           "D.boro.forEach(f=>{const p=f.properties;p.ne=p.n;p.n=QN[p.n]||p.n});"
           "const NTT={};D.nta.features.forEach(f=>{const p=f.properties;const a=p." + P['anm'] + "||p.n;NTT[p.n+'|'+p.b]=a;p.ne=p.n;p.be=p.b;p.n=a;p.b=QN[p.b]||p.b;p.r=" + J(P['city']) + ";p.rel=REL[p.rel||'']||p.rel});"
           "D.cong.forEach(c=>{c.nte=c.nt;c.be=c.b;c.nt=NTT[c.nt+'|'+c.b]||c.nt;c.b=QN[c.b]||c.b;c.fm=FT[c.g]||c.fm;c.t=FN[c.t]||c.t;c.kn=KN[c.kn]||c.kn;c.dne=c.dn;c.dn=NW[c.dn]||c.dn;c.lt=(c.lt||[]).map(l=>NW[l]||l);"
           "if(c." + P['ln'] + "){c.ne=c.n;c.n=c." + P['ln'] + ";c." + P['ln'] + "=c.ne}})})();")
    s = s[:dend] + PRE + s[dend + 1:]
    def rep(a, b, n=1):
        global s
        s = rep_in(s, a, b, n)
    rep(GROUP_EN, P['group'])
    EN_NOTICE = re.search(r'<div class="notice" role="note">(.*?)</div>', s).group(1)
    rep(EN_NOTICE, P['notice'])
    # card: the local-name row now holds the English name
    ln_lang = 'ar' if lang == 'ar' else 'he'
    rep("'<dt>" + P['lnlabel'] + "</dt><dd lang=\"" + ln_lang + "\" dir=\"rtl\">'", "'<dt>" + P['enlabel'] + "</dt><dd lang=\"en\" dir=\"ltr\">'")
    for a, b in P['reps']:
        rep(a, b, s.count(a) if s.count(a) > 1 else 1)
    if "+' km')" in s: rep("+' km')", "+' كم')" if lang == 'ar' else "+' ק״מ')", s.count("+' km')"))
    rep('<script src="../vendor/track.js"', '<script src="../../vendor/track.js"')
    if "if(!(c.n+' '+(c.nl||'')" in s:
        rep("if(!(c.n+' '+(c.nl||'')", "if(!(c.n+' '+(c.ne||'')+' '+(c.nte||'')+' '+(c.be||'')+' '+(c.nl||'')+' '+(c.nh||'')")
    s = s.replace('href="data/jerusalem', 'href="../data/jerusalem')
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
            if t in AT:
                used.add(t); return AT[t]
            return t
        return re.sub(r"[^'\"<>`\0]+", f, seg)
    out = s[:bstart] + tr(s[bstart:lf[0]]) + s[lf[0]:dend] + tr(s[dend:])
    out = out.replace('\0FA\0', FA)
    os.makedirs(os.path.join(SITE, f'jerusalem/{lang}'), exist_ok=True)
    open(os.path.join(SITE, f'jerusalem/{lang}/index.html'), 'w').write(out)
    print(lang, len(out), 'atoms used', len(used))
