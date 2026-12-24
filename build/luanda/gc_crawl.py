# GCatholic.org church pages for Luanda: start from the Archdiocese of Luanda and Diocese of Viana pages, follow "Churches nearby"; location from the page's Plus Code.
import re,json,time,subprocess,os,html
import olc
D='/tmp/lu/raw/gc/'
def get(u,f):
    p=D+f
    if not os.path.exists(p) or os.path.getsize(p)<1000:
        subprocess.run(['curl','-s','-m','60','-A','Mozilla/5.0 (research; churchmaps.org)','-o',p,u]);time.sleep(0.7)
    return open(p,encoding='utf-8',errors='ignore').read()
q=[];seen=set();out={}
for d in ('luan0','vian1','caxi0'):
    s=get(f'https://gcatholic.org/dioceses/diocese/{d}.htm',d+'.html')
    q+=re.findall(r"/churches/africa/(\d+)",s)
while q:
    i=q.pop(0)
    if i in seen: continue
    seen.add(i);s=get(f'https://gcatholic.org/churches/africa/{i}',i+'.html')
    t=re.sub(r'<[^>]+>',' ',s);t=html.unescape(re.sub(r'\s+',' ',t))
    m=re.search(r'Location:\s*([23456789CFGHJMPQRVWX]{4,8}\+[23456789CFGHJMPQRVWX]{2,3})',t)
    if not m: continue
    c=olc.decode(m.group(1));la,lo=c.latitudeCenter,c.longitudeCenter
    if not (-9.40<la<-8.70 and 12.95<lo<13.50): continue
    ti=re.search(r'<title>([^<]+)</title>',s);ti=html.unescape(ti.group(1)) if ti else ''
    ty=re.search(r'Type:\s*(.*?)\s+Rite:',t);ju=re.search(r'Jurisdiction:\s*(.*?)\s+(Type:|&nbsp;)',t)
    h1=re.findall(r"\['[A-Za-z0-9]+','c[0-9a-z]*','/churches/africa/"+i+r"','([^']*)'",s)
    out[i]=dict(id=i,title=ti,nm=h1[0] if h1 else ti,type=ty.group(1) if ty else '',jur=ju.group(1).strip() if ju else '',pc=m.group(1),la=la,lo=lo)
    q+=[x for x in re.findall(r"/churches/africa/(\d+)",s) if x not in seen]
json.dump(list(out.values()),open('/tmp/lu/raw/gcatholic.json','w'),ensure_ascii=False,indent=0)
print(len(seen),len(out))
