import re,json,sys
sys.path.insert(0,'/tmp/tp/build')
from zh_dict import ZH
src=open('/tmp/tp/site/en.html').read()
D=json.load(open('/tmp/tp/out/D.json'));NN=len(D['cong']);ND=sum(1 for c in D['cong'] if c['ti']=='d');NO=NN-ND
def rep(a,b,n=1):
    global src
    c=src.count(a); assert c==n,(c,a[:80]); src=src.replace(a,b)
NNs=f'{NN:,}'
DESC=f"免費地圖：臺北市及新北市 {NNs} 間教會，涵蓋 1,495 個里的居民、所得、成長及步行距離，給教會、宣教團體和研究者規劃在哪裡服事。"
DESCL=DESC+"資料來自華人教會名錄、天主教堂區、市府教會登記及 OpenStreetMap，涵蓋全部 1,495 個里，並有居民、所得、人口成長、步行可及性及教會分布缺口指數。這是一份註明來源與缺漏的名錄。"
hend=src.index('</script>',src.index('application/ld+json'))+9
H=src[:hend]
endesc=re.search(r'<meta name="description" content="([^"]+)">',H).group(1)
enlong=re.search(r'<meta property="og:description" content="([^"]+)">',H).group(1)
H=H.replace(enlong,DESCL).replace(endesc,DESC)
H=H.replace('<html lang="en">','<html lang="zh-Hant">')
H=H.replace('<link rel="canonical" href="https://churchmaps.org/taipei/">','<link rel="canonical" href="https://churchmaps.org/taipei/zh/">')
H=H.replace(f'<title>Taipei church map: {NNs} churches by village | Church Maps</title>',f'<title>雙北教會地圖：臺北市及新北市 {NNs} 間教會（按里） | Church Maps</title>')
H=H.replace(f'content="Map of {NNs} churches in Taipei and New Taipei, by village"',f'content="臺北市及新北市 {NNs} 間教會地圖（按里）"')
H=H.replace('<meta property="og:url" content="https://churchmaps.org/taipei/">','<meta property="og:url" content="https://churchmaps.org/taipei/zh/">').replace('content="en_GB"','content="zh_TW"')
ld=json.loads(H[H.index('{"@context"'):H.rindex('</script>')])
g=ld['@graph']
for x in g:
    if x.get('@type')=='WebPage': x.update({'@id':'https://churchmaps.org/taipei/zh/','url':'https://churchmaps.org/taipei/zh/','name':f'臺北市及新北市 {NNs} 間教會地圖（按里）','inLanguage':'zh-Hant'})
    if x.get('@type')=='Dataset':
        x.update({'name':'雙北教會與社區資料','url':'https://churchmaps.org/taipei/zh/','description':DESCL,'inLanguage':'zh-Hant'})
        if isinstance(x.get('spatialCoverage'),dict): x['spatialCoverage']['name']='臺北市及新北市，台灣'
H=H[:H.index('{"@context"')]+json.dumps(ld,ensure_ascii=False)+'</script>'
assert 'Free map' not in H and 'Map of' not in H, 'head'
src=H+src[hend:]
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
FA=open('/tmp/tp/build/fa_zh.js').read()
src=src[:i]+'\0FA\0'+src[j:]
rep('<a class="uxcopy langsw" id="langsw" href="/taipei/zh/" hreflang="zh-Hant" lang="zh-Hant" title="繁體中文版 (same view)">中文</a>','<a class="uxcopy langsw" id="langsw" href="/taipei/" hreflang="en" lang="en" title="English version (same view)">English</a>')
rep('<script src="d.js"></script>','<script src="../d.js"></script>')
rep("const OTHER='/taipei/zh/',OTHERL='繁體中文版',DL='data/';","const OTHER='/taipei/',OTHERL='English version',DL='../data/';")
LGZ={'English':'英語','Indigenous (Amis, Atayal and others)':'原住民族（阿美、泰雅等）','Indonesian':'印尼語','Hakka':'客家語','Korean':'韓語','Thai':'泰語','Sign language':'手語','Japanese':'日語','Vietnamese':'越南語','Tagalog':'菲律賓語','Filipino':'菲律賓語'}
JS=("const LOC='zh-TW',LANG='zh';const CZ=r=>r&&r.slice(0,3)=='New'?'新北市':'臺北市',TZ={Protestant:'基督新教',Catholic:'天主教',Orthodox:'東正教'},LGZ="+json.dumps(LGZ,ensure_ascii=False)+
 ";D.cong.forEach(c=>{c.fm=c.ff;c.dn=c.dnf||c.dn;c.fed=c.fedz||c.fed;c.b=c.bz||c.b;c.cm=c.bz||c.cm;c.nt=c.ntz||c.nt;c.r=CZ(c.r);c.t=TZ[c.t]||c.t;c.lt=(c.lt||[]).map(l=>LGZ[l]||l);c.lb='依教會名稱判斷'});"
 "D.nta.features.forEach(f=>{const p=f.properties;p.n=p.nz||p.n;p.b=p.bz||p.b;p.cm=p.bz||p.cm;p.r=p.rz||CZ(p.r)});D.boro.forEach(f=>{const p=f.properties;p.n=p.nz||p.n;p.r=CZ(p.r)});"
 "const DEN=Object.fromEntries(D.famfr.map(f=>[f[0],[f[1],f[2]]]));")
rep("const LOC='en-GB',LANG='en';const DEN=Object.fromEntries(D.fam.map(f=>[f[0],[f[1],f[2]]]));",JS)
EN_NS=re.search(r'<noscript><div[^>]*><h1>[^<]*</h1><p>([^<]+)</p>',src).group(1)
rep(EN_NS,f'一份免費、開放的地圖，收錄臺北市及新北市 {NNs} 間有公開來源的教會。其中 {ND:,} 間列於華人教會名錄、GCatholic 天主教台北總教區名單或市府教會登記，{NO} 間僅來自 OpenStreetMap，涵蓋 41 個行政區的 1,495 個里。區域顏色顯示居民、所得、人口成長、步行到教會的可及性，以及教會分布缺口指數。')
rep('<a href="/taipei/zh/" hreflang="zh-Hant" lang="zh-Hant">繁體中文版</a>','<a href="/taipei/" hreflang="en" lang="en">English version</a>')
blocks=[(m.start(),m.end()) for m in re.finditer(r'<script\b[^>]*>.*?</script>',src,flags=re.S)]
lf=[b for b in blocks if 'Leaflet 1.9.4' in src[b[0]:b[0]+200]][0]
bstart=src.index('<body')
used=set()
def tr(seg):
    def f(m):
        t=m.group(0)
        if t in ZH: used.add(t);return ZH[t]
        return t
    return re.sub(r"[^'\"<>`\0]+",f,seg)
out=src[:bstart]+tr(src[bstart:lf[0]])+src[lf[0]:lf[1]]+tr(src[lf[1]:])
out=out.replace('\0FA\0',FA).replace('<h1>Taipei Churches and Data</h1>','<h1>雙北教會與社區資料</h1>').replace('"尚未收錄"，不是 "沒有教會"','「尚未收錄」，不是「沒有教會」')
import os;os.makedirs('/home/user/site/taipei/zh',exist_ok=True)
open('/tmp/tp/site/zh.html','w').write(out);open('/home/user/site/taipei/zh/index.html','w').write(out)
print('unused',[k for k in ZH if k not in used])
