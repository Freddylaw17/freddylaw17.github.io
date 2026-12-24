import re,html,json,sys,subprocess,time
B='https://www.cancilleria.gob.ar/es/ministerio-de-relaciones-exteriores-comercio-internacional-y-culto/secretaria-de-culto/listado-de-iglesias?page=%d'
def rows(s):
    t=s[s.find('<tbody'):s.find('</tbody>')]
    out=[]
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>',t,re.S):
        tds=[html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',td))).strip() for td in re.findall(r'<td[^>]*>(.*?)</td>',tr,re.S)]
        out.append(tds)
    return out
if sys.argv[1]=='probe':
    s=open('/tmp/ba/raw/canc5.html').read();R=rows(s);print(len(R),R[:3]);print(re.findall(r'page=(\d+)[^"]*"[^>]*title="Ir a la última',s)[:2],re.findall(r'pager-last.*?page=(\d+)',s,re.S)[:1])
else:
    N=int(sys.argv[2]);allr=[]
    for p in range(N+1):
        for k in range(3):
            r=subprocess.run(['curl','-s','-m','60','-L',B%p],capture_output=True,text=True).stdout
            R=rows(r)
            if R: break
            time.sleep(2)
        allr+=R
        if p%20==0: print(p,len(allr),flush=True)
    json.dump(allr,open('/tmp/ba/raw/canc_all.json','w'),ensure_ascii=False)
    print('total',len(allr))
