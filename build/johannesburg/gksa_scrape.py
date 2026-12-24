# Gereformeerde Kerke in Suid-Afrika (gksa.org.za/kerke): every church page carries schema.org Church JSON-LD with address and coordinates.
import re,json,subprocess,os,time
os.makedirs('/tmp/jhb/raw/gksa',exist_ok=True)
h=subprocess.run(['curl','-s','-m','40','https://www.gksa.org.za/'],capture_output=True,text=True).stdout
h+=subprocess.run(['curl','-s','-m','40','https://www.gksa.org.za/kerke'],capture_output=True,text=True).stdout
slugs=sorted(set(re.findall(r'/kerke/([a-z0-9-]+)',h)))
print('slugs',len(slugs))
out=[]
for s in slugs:
    fn='/tmp/jhb/raw/gksa/'+s+'.html'
    if not os.path.exists(fn): subprocess.run(['curl','-s','-m','40','-o',fn,'https://www.gksa.org.za/kerke/'+s]);time.sleep(0.15)
    t=open(fn,errors='ignore').read()
    for m in re.finditer(r'<script type="application/ld\+json"[^>]*>(.*?)</script>',t,re.S):
        try: j=json.loads(m.group(1))
        except Exception: continue
        for x in (j if isinstance(j,list) else [j]):
            if x.get('@type')=='Church':
                g=x.get('geo') or {}
                out.append(dict(slug=s,n=x.get('name'),a=(x.get('address') or {}).get('streetAddress',''),la=g.get('latitude'),lo=g.get('longitude'),w=x.get('url')))
json.dump(out,open('/tmp/jhb/work/gksa.json','w'),ensure_ascii=False)
print(len(out),sum(1 for o in out if o['la']))
