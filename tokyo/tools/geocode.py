import json,re,unicodedata,glob,os
N=lambda s:unicodedata.normalize('NFKC',s or '')
KAN='〇一二三四五六七八九'
def kan(n):
    n=int(n)
    if n>99:return str(n)
    if n<10:return KAN[n]
    if n<20:return '十'+(KAN[n-10] if n>10 else '')
    return KAN[n//10]+'十'+(KAN[n%10] if n%10 else '')
G={}
for f in glob.glob(os.environ.get('GEOLONIA_DIR','geo')+'/*.json'):
    code=os.path.basename(f)[:5];G[code]={}
    for t in json.load(open(f,encoding='utf8')):
        if not t.get('koaza'):G[code][t['town']]=(t['lat'],t['lng'])
def var(s):
    out={s,s.replace('ケ','ヶ'),s.replace('ヶ','ケ'),s.replace('が','ケ'),s.replace('が','ヶ'),s.replace('ヶ','が'),s.replace('ケ','が'),s.replace('ノ','の'),s.replace('の','ノ'),s.replace('町','')}
    return out
def geocode(code,addr):
    a=N(addr).replace('東京都','');a=re.sub(r'^.+?区','',a,1).replace('丁目','-')
    m=re.match(r'([^0-9\-]+)([0-9]+)?',a)
    if not m:return None
    town,ch=m.group(1).strip(),m.group(2)
    T=G[code];cands=[]
    for t in var(town):
        if ch:cands.append(t+kan(ch)+'丁目')
        cands.append(t)
    for c in cands:
        if c in T:return c,T[c]
    return None
