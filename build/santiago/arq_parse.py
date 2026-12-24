# Parse the Archdiocese of Santiago parish directory pages: name, address, comuna, zone, website (no phones, e-mails or clergy names kept).
import re,html,glob,json,collections
out=[]
for f in sorted(glob.glob('/tmp/sc/raw/parr/*.html')):
    s=open(f,encoding='utf-8',errors='replace').read()
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',s,flags=re.S)
    x=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',t)))
    m=re.search(r'Nombre: (.*?) Dirección:\s*(.*?)\s*Comuna: (.*?) Región: .*? Zona: (.*?) Decanato: (.*?) Contacto .*?Sitio Web:\s*(.*?)\s*Whatsapp',x)
    if not m: print('FAIL',f); continue
    cr=re.search(r'Creada el (\d+ de \w+ de \d{4})',x)
    web=m.group(6).strip()
    if 'sin informaci' in web.lower() or '@' in web or ' ' in web: web=''
    out.append(dict(slug=f.split('/')[-1][:-5],n=m.group(1).strip(),addr=m.group(2).strip(),com=m.group(3).strip(),zona=m.group(4).strip(),web=web,created=cr.group(1) if cr else ''))
json.dump(out,open('/tmp/sc/raw/arq_parishes.json','w'),ensure_ascii=False,indent=0)
print(len(out),collections.Counter(bool(o['web']) for o in out))
