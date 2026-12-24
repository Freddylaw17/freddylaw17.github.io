import re,subprocess,html,sys,os,hashlib
C='/tmp/pr/raw/body/cache/';os.makedirs(C,exist_ok=True)
def get(u):
    f=C+hashlib.md5(u.encode()).hexdigest()
    if not os.path.exists(f):
        r=subprocess.run(['curl','-sL','-m','40','-A','Mozilla/5.0 (churchmaps open data build)',u],capture_output=True).stdout
        open(f,'wb').write(r)
    return open(f,'rb').read().decode('utf-8','replace')
def txt(s):
    s=re.sub(r'<(script|style)\b.*?</\1>','',s,flags=re.S|re.I);s=re.sub(r'<br\s*/?>|</(p|div|li|tr|h\d|td)>','\n',s,flags=re.I);s=re.sub(r'<[^>]+>',' ',s)
    s=html.unescape(s).replace('\xa0',' ')
    return '\n'.join(re.sub(r'[ \t]+',' ',x).strip() for x in s.split('\n') if x.strip())
ADDR=re.compile(r'([A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽa-záčďéěíňóřšťúůýž][^\n,;:]{1,50}?\s\d+[a-zA-Z]?(?:/\d+[a-zA-Z]?)?(?:,\s*[^\n,]{2,40})?,\s*(?:\d{3}\s?\d{2}\s*)?Praha(?:\s*\d{1,2})?(?:\s*[-–]\s*[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ][a-záčďéěíňóřšťúůýž]+)?)')
def addrs(t): return [m.group(1).strip() for m in ADDR.finditer(t)]
