import re,html,json,subprocess,os,time
t=open('/tmp/par.html',encoding='utf-8',errors='replace').read()
tok=re.search(r'id="token" name="token"[^>]*value="([^"]+)"|value="([^"]+)"[^>]*id="token"',t)
tok=[x for x in tok.groups() if x][0] if tok else None
m=re.search(r'<input[^>]*id="token"[^>]*>',t);print(m.group(0)[:200])
tok=re.search(r'value="([^"]*)"',m.group(0)).group(1);print('token',tok)
i=t.find('id="parroquias"');j=t.find('</table>',i)
P=[]
for r in re.findall(r'<tr>(.*?)</tr>',re.sub(r'<!--.*?-->','',t[i:j],flags=re.S),flags=re.S):
    tds=re.findall(r'<td>(.*?)</td>',r,flags=re.S)
    if len(tds)<5: continue
    pid=re.search(r'datos\((\d+)\)',tds[0]).group(1);nm=html.unescape(re.sub(r'<[^>]+>','',tds[0])).strip()
    P.append(dict(id=pid,n=nm,pob=html.unescape(tds[1]).strip(),dir=html.unescape(tds[2]).strip(),vic=tds[4].strip()))
M=[p for p in P if p['pob'].lower()=='madrid'];print(len(P),'madrid',len(M))
C='/tmp/mad/cat/det.json';D=json.load(open(C)) if os.path.exists(C) else {}
for p in M:
    if p['id'] in D: continue
    r=subprocess.run(['curl','-s','-m','30','-A','Mozilla/5.0','-b','/tmp/arch.cj','-c','/tmp/arch.cj','-X','POST','-d','id='+p['id'],
      f'https://www.archimadrid.org/index.php?option=com_archimadrid&task=datos_parroquia&format=ajax&{tok}=1'],capture_output=True,text=True).stdout
    try: D[p['id']]=json.loads(r)[0]
    except Exception as e: print('fail',p['id'],r[:200]);D[p['id']]=None
    json.dump(D,open(C,'w'),ensure_ascii=False)
for p in M:
    d=D.get(p['id']) or {}
    p.update(la=d.get('lat'),lo=d.get('lng'),cp=d.get('cp'),web=d.get('web') or d.get('url'))
json.dump(M,open('/tmp/mad/cat/parishes.json','w'),ensure_ascii=False)
print(sum(1 for p in M if p['la']),list((D.get(M[0]['id']) or {}).keys()))
