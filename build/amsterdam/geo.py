import json,os,subprocess,urllib.parse,re
C='/tmp/ams/geocache.json';G=json.load(open(C)) if os.path.exists(C) else {}
def geocode(pc,street):
    pc=pc.replace(' ','').upper();m=re.search(r'(\d+)\s*([A-Za-z]{0,3})?(?:\s*-\s*\S+)?$',street.strip())
    nr=m.group(1) if m else ''
    k=f'{pc}|{nr}'
    if k not in G:
        q=f'postcode:{pc}'+(f' AND huisnummer:{nr}' if nr else '')
        u='https://api.pdok.nl/bzk/locatieserver/search/v3_1/free?'+urllib.parse.urlencode({'q':q,'fq':'type:adres','rows':1,'fl':'weergavenaam,centroide_ll,straatnaam,huisnummer,postcode,woonplaatsnaam,huisletter,huisnummertoevoeging'})
        r=subprocess.run(['curl','-s','-m','20',u],capture_output=True).stdout
        try: d=json.loads(r)['response']['docs']
        except Exception: d=[]
        if not d and nr:
            u='https://api.pdok.nl/bzk/locatieserver/search/v3_1/free?'+urllib.parse.urlencode({'q':f'postcode:{pc}','fq':'type:postcode','rows':1,'fl':'weergavenaam,centroide_ll'})
            r=subprocess.run(['curl','-s','-m','20',u],capture_output=True).stdout
            try: d=json.loads(r)['response']['docs'];d=[dict(x,pconly=1) for x in d]
            except Exception: d=[]
        G[k]=d[0] if d else None
        json.dump(G,open(C,'w'),ensure_ascii=False)
    g=G[k]
    if not g: return None
    lo,la=map(float,re.findall(r'[\d.]+',g['centroide_ll']))
    return dict(la=la,lo=lo,addr=g['weergavenaam'],pconly=g.get('pconly',0))
def geofree(q):
    k='Q|'+q
    if k not in G:
        u='https://api.pdok.nl/bzk/locatieserver/search/v3_1/free?'+urllib.parse.urlencode({'q':q,'fq':'type:adres','rows':1,'fl':'weergavenaam,centroide_ll,gemeentenaam'})
        r=subprocess.run(['curl','-s','-m','20',u],capture_output=True).stdout
        try: d=json.loads(r)['response']['docs']
        except Exception: d=[]
        G[k]=d[0] if d else None
        json.dump(G,open(C,'w'),ensure_ascii=False)
    g=G[k]
    if not g or g.get('gemeentenaam')!='Amsterdam': return None
    lo,la=map(float,re.findall(r'[\d.]+',g['centroide_ll']))
    return dict(la=la,lo=lo,addr=g['weergavenaam'],pconly=0)
