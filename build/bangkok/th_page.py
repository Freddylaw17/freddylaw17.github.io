"""Make the Thai page bangkok/th/index.html from the English page bangkok/index.html,
and add the language button and hreflang links to the English page (idempotent).
Usage: python3 th_page.py /path/to/site
Method (as Amsterdam/Istanbul): head rewritten, findings()/about() replaced by fa_th.js,
a few explicit replacements, then every English text atom in the body and app script
looked up in th_dict.TH. Data stay English in D; Thai labels are swapped in by a small
script that runs before the app."""
import re, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from th_dict import TH

SITE = sys.argv[1]
ENP = os.path.join(SITE, 'bangkok/index.html')
src = open(ENP).read()

def rep_in(s, a, b, n=1):
    c = s.count(a)
    assert c == n, (c, a[:90])
    return s.replace(a, b)

# ---------- English page: hreflang, language button, fix "four parts" ----------
ALT = ('<link rel="alternate" hreflang="en" href="https://churchmaps.org/bangkok/">'
       '<link rel="alternate" hreflang="th" href="https://churchmaps.org/bangkok/th/">'
       '<link rel="alternate" hreflang="x-default" href="https://churchmaps.org/bangkok/">')
if 'hreflang="th"' not in src:
    src = rep_in(src, '<link rel="canonical" href="https://churchmaps.org/bangkok/">',
                 '<link rel="canonical" href="https://churchmaps.org/bangkok/">\n' + ALT)
    src = rep_in(src, '<button type="button" class="uxcopy" id="uxcopy">Copy link</button>',
                 '<a class="uxcopy langsw" id="langsw" href="th/" lang="th" hreflang="th" title="ภาษาไทย (มุมมองเดิม)" aria-label="เปลี่ยนเป็นภาษาไทย" '
                 'onclick="this.href=this.getAttribute(\'href\').split(\'#\')[0]+location.hash" style="text-decoration:none">🌐 ไทย</a> '
                 '<button type="button" class="uxcopy" id="uxcopy">Copy link</button>')
    src = rep_in(src, 'random weightings of its four parts.', 'random weightings of its two parts.')
    src = rep_in(src, "Version 1.0, 22 December 2026.</p>'+",
                 "Version 1.0, 22 December 2026. There is a Thai version at <a href=\"th/\" hreflang=\"th\" lang=\"th\">churchmaps.org/bangkok/th</a>.</p>'+")
    open(ENP, 'w').write(src)
    # keep the build copy of the method text in step
if '.uxhdr{flex-wrap:wrap}' not in src:
    src = rep_in(src, ' .topbar{padding:8px 12px}.uxhdr{width:100%}', ' .topbar{padding:8px 12px}.uxhdr{width:100%;flex-wrap:wrap}.uxhdr{flex-wrap:wrap}.views{flex:1 0 100%}')
    open(ENP, 'w').write(src)
EN = src

# ---------- Thai page ----------
s = EN
# head
DESC = ('แผนที่ฟรีของคริสตจักร 536 แห่งในกรุงเทพมหานครที่มีแหล่งข้อมูลสาธารณะ สำหรับคริสตจักร องค์การคริสตจักร กลุ่มพันธกิจ และนักวิจัยที่วางแผนว่าจะรับใช้ที่ใด: '
        'วัดคาทอลิก 57 แห่ง และคริสตจักรโปรเตสแตนต์ เซเว่นธ์เดย์แอ๊ดเวนตีส และออร์โธดอกซ์ 479 แห่ง ใน 50 เขตและ 169 แขวง '
        'พร้อมจำนวนผู้อยู่อาศัย ค.ศ. 2025 การเติบโตของประชากร การเข้าถึงโดยการเดิน และดัชนีช่องว่างการมีคริสตจักรแบบสองส่วน '
        'เป็นรายชื่อที่ระบุแหล่งที่มาและบอกช่องว่างของข้อมูลไว้')
TITLE_OG = 'แผนที่คริสตจักร 536 แห่งในกรุงเทพฯ แยกตามแขวง'
hi = s.index('</script>', s.index('application/ld+json')) + 9
H = s[:hi]
endesc = re.search(r'<meta name="description" content="([^"]+)">', H).group(1)
H = H.replace('<html lang="en">', '<html lang="th">').replace(endesc, DESC)
H = rep_in(H, '<link rel="canonical" href="https://churchmaps.org/bangkok/">', '<link rel="canonical" href="https://churchmaps.org/bangkok/th/">')
H = rep_in(H, '<title>Bangkok church map: 536 churches by subdistrict | Church Maps</title>', '<title>แผนที่คริสตจักรกรุงเทพฯ: 536 แห่ง แยกตามแขวง | Church Maps</title>')
H = rep_in(H, 'content="Map of 536 Bangkok churches, by subdistrict"', 'content="' + TITLE_OG + '"')
H = rep_in(H, '<meta property="og:url" content="https://churchmaps.org/bangkok/">', '<meta property="og:url" content="https://churchmaps.org/bangkok/th/">')
H = rep_in(H, 'content="en_GB"', 'content="th_TH"')
H = rep_in(H, 'family=Public+Sans:wght@400;500;600;700&', 'family=Public+Sans:wght@400;500;600;700&family=Noto+Sans+Thai:wght@400;500;600;700;800&')
ld = json.loads(H[H.index('{"@context"'):H.rindex('</script>')])
g = ld['@graph']
g[1].update({'@id': 'https://churchmaps.org/bangkok/th/', 'url': 'https://churchmaps.org/bangkok/th/', 'name': TITLE_OG, 'inLanguage': 'th'})
g[2].update({'name': 'คริสตจักรในกรุงเทพฯ และข้อมูลกรุงเทพฯ', 'url': 'https://churchmaps.org/bangkok/th/', 'description': DESC, 'inLanguage': 'th'})
g[2]['spatialCoverage']['name'] = 'กรุงเทพมหานคร ประเทศไทย'
H = H[:H.index('{"@context"')] + json.dumps(ld, ensure_ascii=False) + '</script>'
assert 'Free map' not in H
s = H + s[hi:]
# Thai font after the Latin one
s = rep_in(s, '--f-display:"Bricolage Grotesque","Segoe UI"', '--f-display:"Bricolage Grotesque","Noto Sans Thai","Segoe UI"')
s = rep_in(s, '--f-body:"Public Sans",system-ui', '--f-body:"Public Sans","Noto Sans Thai",system-ui')

# findings + about
i = s.index('function findings(){'); j = s.index('/* ---------- views, panels, controls */')
FA = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fa_th.js')).read()
s = s[:i] + '\0FA\0' + s[j:]

# data labels in Thai, run before the app
di = s.index('const D=') + 8
_, dend = json.JSONDecoder().raw_decode(s[di:])
dend += di
assert s[dend] == ';'
PRE = r""";
(function(){const FT={C:'คาทอลิก',O:'ออร์โธดอกซ์',A:'แองกลิกัน',L:'ลูเธอแรน',K:'สภาคริสตจักรในประเทศไทย',M:'เมธอดิสต์',B:'แบ๊บติสต์',S:'เซเว่นธ์เดย์แอ๊ดเวนตีส',P:'เพนเทคอสต์และคาริสมาติก',E:'อีแวนเจลิคัลและโปรเตสแตนต์อื่น ๆ',I:'โปรเตสแตนต์ ยังไม่ทราบเครือข่าย'};
const TT={Protestant:'โปรเตสแตนต์',Catholic:'คาทอลิก',Orthodox:'ออร์โธดอกซ์'};
const LB={'Read from the church’s name':'อ่านจากชื่อคริสตจักร','From the church’s own place listing category':'จากหมวดหมู่ในรายการสถานที่ของคริสตจักรเอง','From the church’s own website':'จากเว็บไซต์ของคริสตจักรเอง'};
const NW={'Archdiocese of Bangkok':'อัครสังฆมณฑลกรุงเทพฯ','Seventh-day Adventist Church in Thailand':'คริสตจักรเซเว่นธ์เดย์แอ๊ดเวนตีส ประเทศไทย','Church of Christ in Thailand':'สภาคริสตจักรในประเทศไทย','Evangelical Lutheran Church in Thailand':'คริสตจักรลูเธอแรนแห่งประเทศไทย','Christian and Missionary Alliance':'คริสเตียนแอนด์มิชชันนารีอัลไลแอนซ์ (C&MA)','Presbyterian':'เพรสไบทีเรียน','Anglican (Diocese of Singapore, Deanery of Thailand)':'แองกลิกัน (สังฆมณฑลสิงคโปร์ เขตประเทศไทย)','Russian Orthodox Church (Patriarchate of Moscow)':'คริสตจักรออร์โธดอกซ์รัสเซีย (สังฆราชมอสโก)','Coptic Orthodox Church':'คริสตจักรคอปติกออร์โธดอกซ์','Church of the Nazarene':'คริสตจักรนาซารีน','Assemblies of God (pastors ordained AG, church website)':'แอสเซมบลีส์ออฟก็อด (ศิษยาภิบาลได้รับการสถาปนาจาก AG, เว็บไซต์คริสตจักร)','Member of the Evangelical Fellowship of Thailand (church website)':'สมาชิกสหกิจคริสเตียนแห่งประเทศไทย (เว็บไซต์คริสตจักร)','Linked to OMF International (church website)':'เชื่อมโยงกับ OMF International (เว็บไซต์คริสตจักร)','Muang Thong Pattanakarn Baptist Church (church website)':'คริสตจักรแบ๊บติสต์เมืองทองพัฒนาการ (เว็บไซต์คริสตจักร)','Every Nation (church website)':'Every Nation (เว็บไซต์คริสตจักร)','Maitrichit Baptist churches':'เครือข่ายคริสตจักรแบ๊บติสต์ไมตรีจิต','Mahapawn churches':'เครือข่ายคริสตจักรมหาพร','Yun En churches':'เครือข่ายคริสตจักรหยุนเอิน','Nexus churches':'เครือข่าย Nexus','New Wine churches':'เครือข่าย New Wine','Churches of Christ':'คริสตจักรของพระคริสต์ (Churches of Christ)'};
D.fam.forEach(f=>{f[1]=FT[f[0]]||f[1]});
const BT={};D.boro.forEach(f=>{const p=f.properties;BT[p.n]=p.nth;p.ne=p.n;p.n=p.nth});
const NTT={};D.nta.features.forEach(f=>{const p=f.properties;NTT[p.b+'|'+p.n]=p.nth;p.ne=p.n;p.be=p.b;p.n=p.nth;p.b=p.r});
D.cong.forEach(c=>{c.nte=c.nt;c.be=c.b;c.nt=NTT[c.b+'|'+c.nt]||c.nt;c.b=BT[c.b]||c.b;c.fm=FT[c.g]||c.fm;c.t=TT[c.t]||c.t;c.lb=LB[c.lb]||c.lb;c.dn=NW[c.dn]||c.dn;c.lt=(c.lt||[]).map(l=>NW[l]||l)});
const GS={'Walk limit 10 minutes (800 m)':'ระยะเดิน 10 นาที (800 ม.)','Walk limit 20 minutes (1,600 m)':'ระยะเดิน 20 นาที (1,600 ม.)','Growth 2025–2030 (projected) instead of 2015–2025':'ใช้การเติบโตที่คาดการณ์ ค.ศ. 2025–2030 แทน 2015–2025','Only growth':'ใช้เฉพาะการเติบโต','Only residents per church':'ใช้เฉพาะผู้อยู่อาศัยต่อคริสตจักร'};
const tg=o=>Object.fromEntries(Object.entries(o).map(([k,v])=>[GS[k]||k,v]));D.gap.sens=tg(D.gap.sens);D.gap.drop=tg(D.gap.drop)})();"""
s = s[:dend] + PRE + s[dend + 1:]

def rep(a, b, n=1):
    global s
    s = rep_in(s, a, b, n)

# explicit replacements (word order, plurals, lower-case words, links)
rep('<a class="uxcopy langsw" id="langsw" href="th/" lang="th" hreflang="th" title="ภาษาไทย (มุมมองเดิม)" aria-label="เปลี่ยนเป็นภาษาไทย" ',
    '<a class="uxcopy langsw" id="langsw" href="../" lang="en" hreflang="en" title="English version (same view)" aria-label="Switch to English" ')
rep('style="text-decoration:none">🌐 ไทย</a>', 'style="text-decoration:none">🌐 English</a>')
EN_NOTICE = re.search(r'<div class="notice" role="note">(.*?)</div>', s).group(1)
rep(EN_NOTICE, '<b>รายชื่อที่ระบุแหล่งที่มา ไม่ใช่การนับทั้งหมด</b> แสดงคริสตจักร <span id="ntot"></span> แห่ง: '
    '<span id="nd"></span> แห่งจากรายการสถานที่ของ Overture Maps (บางแห่งอยู่ใน OpenStreetMap ด้วย) และ <span id="ns"></span> แห่งจาก OpenStreetMap เท่านั้น '
    'คริสตจักรที่ประชุมในบ้าน สำนักงาน โรงแรม และร้านค้ามักไม่ปรากฏ และคริสตจักรนอกคริสต์ศาสนาสายหลักตั้งใจไม่รวมไว้ '
    'แขวงที่มีจุดน้อยหมายถึง “ยังไม่ได้เก็บข้อมูล” ไม่ใช่ “ไม่มีคริสตจักร”')
rep("(c.ti=='d'?'listing':'OpenStreetMap')", "(c.ti=='d'?'รายการสถานที่':'OpenStreetMap')")
rep("(s[7]?s[7]+' church'+(s[7]>1?'es':'')+' on this map within 500 m'", "(s[7]?'คริสตจักร '+s[7]+' on this map within 500 m'")
rep("(i==3?'seminary':n+' school')", "(i==3?'สถาบันพระคริสตธรรม':'โรงเรียน'+n)")
rep('>station<', '>สถานี<')
rep('<script src="../vendor/track.js"', '<script src="../../vendor/track.js"')
rep("'OpenStreetMap only'):c[k]||'';", "'OpenStreetMap only'):k=='p'?({building:'ที่อาคาร',listing:'จุดในรายการสถานที่',area:'กลางแขวง'}[c.p]||''):c[k]||'';")
rep('Darker areas have a <b>higher</b> figure.', 'พื้นที่สีเข้มมีค่า<b>สูงกว่า</b>')
rep("(c.nt?esc(c.nt)+' · '+esc(c.b)+' district'", "(c.nt?'แขวง'+esc(c.nt)+' · เขต'+esc(c.b)")
rep(">Subdistrict (khwaeng) '+esc(n.nth)+' · '+esc(n.b)+' district ('+esc(n.r)+')<", ">แขวง · เขต'+esc(n.b)+' · '+esc(n.ne)+'<")
rep("(d<1000?Math.round(d/10)*10+' m'", "(d<1000?Math.round(d/10)*10+' ม.'")
rep("'About this list: '+D.cong.length.toLocaleString()+' Bangkok churches with a source'",
    "'เกี่ยวกับรายการนี้: คริสตจักรในกรุงเทพฯ ที่มีแหล่งข้อมูล '+D.cong.length.toLocaleString()+' แห่ง'")
rep("if(!(c.n+' '+(c.nl||'')+' '+c.a", "if(!(c.n+' '+(c.ne||'')+' '+(c.nte||'')+' '+(c.be||'')+' '+(c.nl||'')+' '+c.a")
rep("const LOC='en-GB'", "const LOC='th-TH'", s.count("const LOC='en-GB'")) if "const LOC='en-GB'" in s else None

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
        if t in TH:
            used.add(t); return TH[t]
        return t
    return re.sub(r"[^'\"<>`\0]+", f, seg)
out = s[:bstart] + tr(s[bstart:lf[0]]) + s[lf[0]:dend] + tr(s[dend:])
out = out.replace('\0FA\0', FA)
os.makedirs(os.path.join(SITE, 'bangkok/th'), exist_ok=True)
open(os.path.join(SITE, 'bangkok/th/index.html'), 'w').write(out)
print('unused atoms:', [k for k in TH if k not in used])
