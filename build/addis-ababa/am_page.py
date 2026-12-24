"""Make the Amharic page addis-ababa/am/index.html from the English page addis-ababa/index.html,
and add the language button to the English page (idempotent).
Usage: python3 am_page.py /path/to/site   (run after aa_page.py)
Method as bangkok th_page.py: head rewritten, findings()/about() replaced by fa_am.js,
explicit replacements, then every English text atom in the body and app script looked up
in am_dict.AM. Data stay English in D; Amharic labels are swapped in by a script run before the app.
First draft: not reviewed by a native Amharic speaker (said on the page)."""
import re, json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from am_dict import AM

SITE = sys.argv[1]
ENP = os.path.join(SITE, 'addis-ababa/index.html')
src = open(ENP).read()

def rep_in(s, a, b, n=1):
    c = s.count(a)
    assert c == n, (c, a[:90])
    return s.replace(a, b)

BTN = ('<a class="uxcopy langsw" id="langsw" href="am/" lang="am" hreflang="am" title="አማርኛ (ተመሳሳይ ዕይታ)" aria-label="ወደ አማርኛ ቀይር" '
       'onclick="this.href=this.getAttribute(\'href\').split(\'#\')[0]+location.hash" style="text-decoration:none">🌐 አማርኛ</a> ')
if 'id="langsw"' not in src:
    src = rep_in(src, '<button type="button" class="uxcopy" id="uxcopy">Copy link</button>',
                 BTN + '<button type="button" class="uxcopy" id="uxcopy">Copy link</button>')
    open(ENP, 'w').write(src)
if 'weightings of its four parts' in src:
    src = src.replace('weightings of its four parts', 'weightings of its three parts')
    open(ENP, 'w').write(src)
EN = src
s = EN

DESC = ('ሕዝባዊ ምንጭ ያላቸው በአዲስ አበባ የሚገኙ 373 አብያተ ክርስቲያናት ነፃ ካርታ፣ የት ማገልገል እንዳለባቸው ለሚያቅዱ አብያተ ክርስቲያናት፣ ቤተ እምነቶች፣ የሚሲዮን ድርጅቶች እና ተመራማሪዎች፦ '
        'ኢትዮጵያ ኦርቶዶክስ ተዋሕዶ፣ ካቶሊክ፣ መካነ ኢየሱስ፣ ቃለ ሕይወት፣ መሠረተ ክርስቶስ፣ ጴንጤቆስጤ እና ሌሎች አብያተ ክርስቲያናት ከOpenStreetMap (259) እና ከOverture Maps (114)፣ '
        'በ11 ክፍለ ከተሞች እና 116 ወረዳዎች፣ ከ2025 የሕዝብ ግምት፣ ዕድገት፣ የቤተሰብ ሀብት፣ የእግር ተደራሽነት እና ባለ ሦስት ክፍል የቤተ ክርስቲያን መገኘት ክፍተት መለኪያ ጋር። '
        'ክፍተቶቹ የተገለጹ፣ ምንጩ የተጠቀሰ ዝርዝር።')
TITLE_OG = 'የአዲስ አበባ 373 አብያተ ክርስቲያናት ካርታ፣ በወረዳ'
hi = s.index('</script>', s.index('application/ld+json')) + 9
H = s[:hi]
endesc = re.search(r'<meta name="description" content="([^"]+)">', H).group(1)
H = H.replace('<html lang="en">', '<html lang="am">').replace(endesc, DESC)
# og:description may be a longer English text than meta description after seo_pages: replace any og:description too
m = re.search(r'<meta property="og:description" content="([^"]+)">', H)
if m and m.group(1) != DESC:
    H = H.replace(m.group(0), '<meta property="og:description" content="' + DESC + '">')
H = rep_in(H, '<link rel="canonical" href="https://churchmaps.org/addis-ababa/">', '<link rel="canonical" href="https://churchmaps.org/addis-ababa/am/">')
H = re.sub(r'<title>[^<]*</title>', '<title>የአዲስ አበባ አብያተ ክርስቲያናት ካርታ፦ 373 አብያተ ክርስቲያናት በወረዳ | Church Maps</title>', H, count=1)
H = rep_in(H, 'content="Map of 373 Addis Ababa churches, by woreda"', 'content="' + TITLE_OG + '"', H.count('content="Map of 373 Addis Ababa churches, by woreda"'))
H = rep_in(H, '<meta property="og:url" content="https://churchmaps.org/addis-ababa/">', '<meta property="og:url" content="https://churchmaps.org/addis-ababa/am/">')
H = rep_in(H, 'content="en_GB"', 'content="am_ET"')
H = rep_in(H, 'family=Public+Sans:wght@400;500;600;700&', 'family=Public+Sans:wght@400;500;600;700&family=Noto+Sans+Ethiopic:wght@400;500;600;700&')
ld = json.loads(H[H.index('{"@context"'):H.rindex('</script>')])
g = ld['@graph']
g[1].update({'@id': 'https://churchmaps.org/addis-ababa/am/', 'url': 'https://churchmaps.org/addis-ababa/am/', 'name': TITLE_OG, 'inLanguage': 'am'})
g[2].update({'name': 'የአዲስ አበባ አብያተ ክርስቲያናት እና የአዲስ አበባ መረጃ', 'url': 'https://churchmaps.org/addis-ababa/am/', 'description': DESC, 'inLanguage': 'am'})
if isinstance(g[2].get('spatialCoverage'), dict):
    g[2]['spatialCoverage']['name'] = 'አዲስ አበባ፣ ኢትዮጵያ'
H = H[:H.index('{"@context"')] + json.dumps(ld, ensure_ascii=False) + '</script>'
assert 'Free map' not in H, 'English description left in head'
s = H + s[hi:]
s = rep_in(s, '--f-display:"Bricolage Grotesque","Segoe UI"', '--f-display:"Bricolage Grotesque","Noto Sans Ethiopic","Segoe UI"')
s = rep_in(s, '--f-body:"Public Sans",system-ui', '--f-body:"Public Sans","Noto Sans Ethiopic",system-ui')

# noscript in Amharic
ni = s.index('<noscript><div'); nj = s.index('</noscript>', ni) + 11
NOS = ('<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>የአዲስ አበባ አብያተ ክርስቲያናት እና የአዲስ አበባ መረጃ</h1>'
       '<p>በአዲስ አበባ 11 ክፍለ ከተሞች እና 116 ወረዳዎች ውስጥ ሕዝባዊ ምንጭ ያላቸው 373 አብያተ ክርስቲያናት ነፃ እና ክፍት ካርታ፦ 259 ከOpenStreetMap እና 114 ከOverture Maps ክፍት ቦታዎች፣ '
       'በኢትዮጵያ ኦርቶዶክስ ተዋሕዶ፣ ካቶሊክ፣ መካነ ኢየሱስ (ሉተራን)፣ ቃለ ሕይወት፣ መሠረተ ክርስቶስ (መኖናይት)፣ ጴንጤቆስጤ እና ሌሎች ቤተ እምነቶች የተመደቡ፣ ስሞቻቸው በእንግሊዝኛ እና በአማርኛ። '
       'የወረዳ ቀለሞች የ2025 የነዋሪዎች ግምት፣ ከ2020 ወዲህ ያለውን ዕድገት፣ የቤተሰብ ሀብት፣ ወደ አብያተ ክርስቲያናት የእግር ተደራሽነት እና ባለ ሦስት ክፍል የቤተ ክርስቲያን መገኘት ክፍተት መለኪያ ያሳያሉ።</p>'
       '<p>ይህ ምንጩ የተጠቀሰ ዝርዝር እንጂ ቆጠራ አይደለም፤ ብዙ ጉባኤዎች ገና አልተዘረዘሩም። በይነተገናኙ ካርታ JavaScript ያስፈልገዋል። ይህ የአማርኛ ገጽ የመጀመሪያ ረቂቅ ነው፤ በአማርኛ ተናጋሪ ገና አልተገመገመም።</p>'
       '<p>እንዲሁም፦ <a href="/addis-ababa/" lang="en" hreflang="en">English version</a> · <a href="/london/">London church map</a> · <a href="/">Church Maps</a>። ያዘጋጀው Freddy Law።</p></div></noscript>')
s = s[:ni] + NOS + s[nj:]

# findings + about
i = s.index('function findings(){'); j = s.index('/* ---------- views, panels, controls */')
FA = open(os.path.join(HERE, 'fa_am.js')).read()
s = s[:i] + '\0FA\0' + s[j:]

SC = {'Addis Ketema': 'አዲስ ከተማ', 'Akaki Kality': 'አቃቂ ቃሊቲ', 'Arada': 'አራዳ', 'Bole': 'ቦሌ', 'Gulele': 'ጉለሌ', 'Kirkos': 'ቂርቆስ',
      'Kolfe Keraniyo': 'ኮልፌ ቀራኒዮ', 'Lemi Kura': 'ለሚ ኩራ', 'Lideta': 'ልደታ', 'Nifas Silk Lafto': 'ንፋስ ስልክ ላፍቶ', 'Yeka': 'የካ'}
FT = {'O': 'የኢትዮጵያ ኦርቶዶክስ ተዋሕዶ', 'R': 'ሌሎች ኦርቶዶክስ (ግሪክ፣ አርመን፣ ኮፕት እና ሌሎች)', 'C': 'ካቶሊክ', 'L': 'ሉተራን (መካነ ኢየሱስ) እና ሌሎች ሉተራን',
      'K': 'ቃለ ሕይወት እና ሌሎች ወንጌላውያን', 'M': 'መኖናይት (መሠረተ ክርስቶስ)', 'B': 'ባፕቲስት እና ብሬዝረን', 'T': 'ጴንጤቆስጤ እና ካሪዝማቲክ',
      'E': 'አንግሊካን', 'S': 'ሰባተኛው ቀን አድቬንቲስት', 'I': 'ገለልተኛ ወይም ያልታወቀ'}
NW = {'Ethiopian Orthodox Tewahedo Church': 'የኢትዮጵያ ኦርቶዶክስ ተዋሕዶ ቤተ ክርስቲያን',
      'Ethiopian Orthodox Tewahedo Church (judged from its saint dedication)': 'የኢትዮጵያ ኦርቶዶክስ ተዋሕዶ ቤተ ክርስቲያን (ከቅዱሱ ስም የተገመተ)',
      'Independent Pentecostal or charismatic church (judged from its name)': 'ገለልተኛ የጴንጤቆስጤ ወይም ካሪዝማቲክ ቤተ ክርስቲያን (ከስሙ የተገመተ)',
      "Ethiopian Full Gospel Believers' Church": 'የኢትዮጵያ ሙሉ ወንጌል አማኞች ቤተ ክርስቲያን',
      'Ethiopian Evangelical Church Mekane Yesus (EECMY)': 'የኢትዮጵያ ወንጌላዊት ቤተ ክርስቲያን መካነ ኢየሱስ',
      'Catholic Church (Archeparchy of Addis Abeba)': 'የካቶሊክ ቤተ ክርስቲያን (የአዲስ አበባ ሊቀ ጳጳሳት መንበር)',
      'Ethiopian Kale Heywet Church': 'የኢትዮጵያ ቃለ ሕይወት ቤተ ክርስቲያን', 'Meserete Kristos Church (Mennonite)': 'መሠረተ ክርስቶስ ቤተ ክርስቲያን (መኖናይት)',
      'Seventh-day Adventist Church': 'የሰባተኛው ቀን አድቬንቲስት ቤተ ክርስቲያን', 'Ethiopian Genet Church': 'የኢትዮጵያ ገነት ቤተ ክርስቲያን',
      'Baptist churches': 'የባፕቲስት አብያተ ክርስቲያናት', 'Beza International Church': 'ቤዛ ኢንተርናሽናል ቤተ ክርስቲያን',
      'Emmanuel United Church': 'አማኑኤል ኅብረት ቤተ ክርስቲያን', 'Zetseat Apostolic Reformation Church': 'ዘጸአት ሐዋርያዊ ተሐድሶ ቤተ ክርስቲያን',
      'Lutheran (other)': 'ሉተራን (ሌላ)', 'Assemblies of God (Ethiopia)': 'የእግዚአብሔር ጉባኤ (Assemblies of God)', 'Hiwot Berhan Church': 'ሕይወት ብርሃን ቤተ ክርስቲያን',
      'Evangelical (network not identified)': 'ወንጌላዊ (ማኅበሩ ያልታወቀ)', 'Anglican Church (Diocese of the Horn of Africa)': 'የአንግሊካን ቤተ ክርስቲያን (የአፍሪካ ቀንድ ሀገረ ስብከት)',
      'Presbyterian and Reformed': 'ፕሬስቢቴሪያን እና ሪፎርምድ', 'Brethren churches': 'የብሬዝረን አብያተ ክርስቲያናት'}
GS = {'Walk limit 10 minutes (800 m)': 'የእግር ገደብ 10 ደቂቃ (800 ሜ)', 'Walk limit 20 minutes (1,600 m)': 'የእግር ገደብ 20 ደቂቃ (1,600 ሜ)',
      'Without residents per church': 'ያለ “ነዋሪዎች ለቤተ ክርስቲያን”', 'Without lower wealth': 'ያለ “ዝቅተኛ ሀብት”', 'Without growth': 'ያለ “ዕድገት”'}
J = lambda o: json.dumps(o, ensure_ascii=False)
di = s.index('const D=') + 8
_, dend = json.JSONDecoder().raw_decode(s[di:]); dend += di
assert s[dend] == ';'
PRE = (';\n(function(){const SC=' + J(SC) + ',FT=' + J(FT) + ',NW=' + J(NW) + ',GS=' + J(GS) + ';const FN={};'
       "D.fam.forEach(f=>{FN[f[1]]=FT[f[0]]||f[1];f[1]=FT[f[0]]||f[1]});"
       "D.boro.forEach(f=>{const p=f.properties;p.ne=p.n;p.n=SC[p.n]||p.n});"
       "const NTT={};D.nta.features.forEach(f=>{const p=f.properties;const a=(SC[p.old]||p.old)+' ወረዳ '+(+p.wo);NTT[p.n]=a;p.ne=p.n;p.be=p.b;p.n=a;p.b=SC[p.b]||p.b;p.r='አዲስ አበባ'});"
       "D.cong.forEach(c=>{c.nte=c.nt;c.be=c.b;c.nt=NTT[c.nt]||c.nt;c.b=SC[c.b]||c.b;c.fm=FT[c.g]||c.fm;c.t=FN[c.t]||c.t;c.dne=c.dn;c.dn=NW[c.dn]||c.dn;c.lt=(c.lt||[]).map(l=>NW[l]||l);"
       "if(c.n=='Unnamed church')c.n='ስም ያልተሰጠው ቤተ ክርስቲያን';else if(c.n=='Unnamed Orthodox church')c.n='ስም ያልተሰጠው የኦርቶዶክስ ቤተ ክርስቲያን';"
       "if(c.nl){c.ne=c.n;c.n=c.nl.replace(/^[^\\p{L}\\p{N}]+/u,'');c.nl=c.ne}});"
       "const tg=o=>Object.fromEntries(Object.entries(o).map(([k,v])=>[GS[k]||k,v]));D.gap.sens=tg(D.gap.sens);D.gap.drop=tg(D.gap.drop)})();")
s = s[:dend] + PRE + s[dend + 1:]

def rep(a, b, n=1):
    global s
    s = rep_in(s, a, b, n)

rep(BTN.split(' onclick=')[0], '<a class="uxcopy langsw" id="langsw" href="../" lang="en" hreflang="en" title="English version (same view)" aria-label="Switch to English"')
rep('style="text-decoration:none">🌐 አማርኛ</a>', 'style="text-decoration:none">🌐 English</a>')
EN_NOTICE = re.search(r'<div class="notice" role="note">(.*?)</div>', s).group(1)
rep(EN_NOTICE, '<b>ምንጩ የተጠቀሰ ዝርዝር እንጂ ቆጠራ አይደለም።</b> <span id="ntot"></span> አብያተ ክርስቲያናት ይታያሉ፦ <span id="ns"></span> ከOpenStreetMap እና '
    '<span id="no"></span> ከOverture Maps ክፍት ቦታዎች<span id="nd" hidden></span>። ብዙ የኦርቶዶክስ እና የፕሮቴስታንት ጉባኤዎች ገና አልተዘረዘሩም፤ የቤት ኅብረቶች ሆን ተብለው አልተካተቱም። '
    'በአንድ ወረዳ ጥቂት ነጥቦች ማለት “ገና አልተሰበሰበም” ማለት ነው እንጂ “ቤተ ክርስቲያን የለም” ማለት አይደለም። <i>የአማርኛ ረቂቅ፣ ገና ያልተገመገመ።</i>')
rep("(s[7]?s[7]+' church'+(s[7]>1?'es':'')+' on this map within 500 m'", "(s[7]?'በ500 ሜ ውስጥ በዚህ ካርታ ላይ '+s[7]+' ቤተ ክርስቲያን'")
rep("(i==3?'seminary':n+' school')", "(i==3?'የነገረ መለኮት ኮሌጅ':n+' ትምህርት ቤት')")
rep('>station<', '>ጣቢያ<')
rep('<script src="../vendor/track.js"', '<script src="../../vendor/track.js"')
rep('Darker areas have a <b>higher</b> figure.', 'ጥቁር አካባቢዎች <b>ከፍተኛ</b> አሃዝ አላቸው።')
rep("(d<1000?Math.round(d/10)*10+' m'", "(d<1000?Math.round(d/10)*10+' ሜ'")
rep("+' km')", "+' ኪ.ሜ')", s.count("+' km')"))
rep("'About this list: '+D.cong.length.toLocaleString()+' Addis Ababa churches with a source'",
    "'ስለዚህ ዝርዝር፦ ምንጭ ያላቸው '+D.cong.length.toLocaleString()+' የአዲስ አበባ አብያተ ክርስቲያናት'")
rep("if(!(c.n+' '+(c.nl||'')+' '+c.a", "if(!(c.n+' '+(c.ne||'')+' '+(c.nte||'')+' '+(c.be||'')+' '+(c.nl||'')+' '+c.a")
rep("'<br><span lang=\"am\" style=\"font-weight:600\">'", "'<br><span lang=\"en\" style=\"font-weight:600\">'")
rep("<dt>English name</dt><dd>spelled by machine from the Amharic name</dd>", "<dt>የእንግሊዝኛ ስም</dt><dd>ከአማርኛው ስም በማሽን የተጻፈ</dd>")
rep("' of '+NG+' (1 = largest gap)", "' ከ'+NG+' (1 = ትልቁ ክፍተት)")
rep('<a href="data/addis_ababa', '<a href="../data/addis_ababa', s.count('<a href="data/addis_ababa'))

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
os.makedirs(os.path.join(SITE, 'addis-ababa/am'), exist_ok=True)
open(os.path.join(SITE, 'addis-ababa/am/index.html'), 'w').write(out)
print('unused atoms:', [k for k in AM if k not in used])
