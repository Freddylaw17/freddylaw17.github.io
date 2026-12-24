# Decode GCatholic map codes (8 chars, base62 0-9A-Za-z; lat=v/40000-90, lon=v/40000-180), checked against OSM for the cathedral and St Gabriel.
import string,re,sys
A=string.digits+string.ascii_uppercase+string.ascii_lowercase
def v(s): 
    x=0
    for ch in s: x=x*64+A.index(ch)
    return x
def dec(c): return round(v(c[:4])/40000-90,5),round(v(c[4:])/40000-180,5)
if __name__=='__main__':
    t=open(sys.argv[1]).read()
    for m in re.finditer(r"\['(\w{8})','(\w+)','(/churches/[^']+)','([^']+)'",t): print(dec(m.group(1)),m.group(3),m.group(4))
