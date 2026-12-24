import re,csv,html,time,subprocess,sys
UA='Mozilla/5.0 Chrome/120'
def get(u):
    for k in range(4):
        r=subprocess.run(['curl','-s','-A',UA,'-m','40',u],capture_output=True,text=True)
        if r.returncode==0 and len(r.stdout)>1000: return r.stdout
        time.sleep(2)
    return ''
out=csv.writer(open('/tmp/seoul/raw/kmc_churches.csv','w',newline=''));out.writerow(['kmc_id','conf','district','name','address','homepage','founded','note'])
n=0
for ac in range(1,7):
    p=1
    while True:
        t=get(f'https://his.kmc.or.kr/address/church?search_ac={ac}&search_pv=&search_keyword=&page={p}')
        rows=re.findall(r'<tr data-church-id="(\d+)" class="church-row">(.*?)</tr>',t,re.S)
        if not rows: break
        for cid,body in rows:
            tds=[html.unescape(re.sub(r'<small>.*?</small>','',re.sub(r'\s+',' ',x))).strip() for x in re.findall(r'<td[^>]*>(.*?)</td>',body,re.S)]
            tds=[re.sub('<[^>]+>','',x).strip() for x in tds]
            # tds: chk, conf, district, name, pastor, phone, address, homepage, founded, note
            out.writerow([cid,tds[1],tds[2],tds[3],tds[6],tds[7],tds[8],tds[9] if len(tds)>9 else '']);n+=1
        last=max([int(x) for x in re.findall(r'page=(\d+)',t)]+[p])
        print(ac,p,last,n,flush=True)
        if p>=last: break
        p+=1; time.sleep(0.4)
