import json,re,sys,urllib.parse,subprocess,os,concurrent.futures as cf
items=[('Selangor','dun','N.%02d %s'%(i,n)) for i,n in []]
sel=['N.13 Kuang','N.14 Rawang','N.15 Taman Templer','N.16 Sungai Tua','N.17 Gombak Setia','N.18 Hulu Kelang','N.19 Bukit Antarabangsa','N.20 Lembah Jaya','N.21 Pandan Indah','N.22 Teratai','N.23 Dusun Tua','N.24 Semenyih','N.25 Kajang','N.26 Sungai Ramal','N.27 Balakong','N.28 Seri Kembangan','N.29 Seri Serdang','N.30 Kinrara','N.31 Subang Jaya','N.32 Seri Setia','N.33 Taman Medan','N.34 Bukit Gasing','N.35 Kampung Tunku','N.36 Bandar Utama','N.37 Bukit Lanjan','N.38 Paya Jaras','N.39 Kota Damansara','N.40 Kota Anggerik','N.41 Batu Tiga','N.42 Meru','N.43 Sementa','N.44 Selat Klang','N.45 Bandar Baru Klang','N.46 Pelabuhan Klang','N.47 Pandamaran','N.48 Sentosa','N.49 Sungai Kandis','N.50 Kota Kemuning','N.51 Sijangkang','N.52 Banting','N.55 Dengkil','N.56 Sungai Pelek','N.10 Bukit Melawati','N.11 Ijok','N.12 Jeram','N.07 Batang Kali','N.06 Kuala Kubu Baharu']
kl=['P.114 Kepong','P.115 Batu','P.116 Wangsa Maju','P.117 Segambut','P.118 Setiawangsa','P.119 Titiwangsa','P.120 Bukit Bintang','P.121 Lembah Pantai','P.122 Seputeh','P.123 Cheras','P.124 Bandar Tun Razak']
items=[('Selangor','dun',x) for x in sel]+[('W.P. Kuala Lumpur','parlimen',x) for x in kl]+[('W.P. Putrajaya','parlimen','P.125 Putrajaya')]
def get(t):
    st,g,i=t
    fn=i.replace(' ','_').replace('.','')+'.json'
    if os.path.exists(fn): return fn
    u='https://open.dosm.gov.my/dashboard/kawasanku/%s/%s/%s'%(urllib.parse.quote(st),g,urllib.parse.quote(i))
    s=subprocess.run(['curl','-sL','-m','60',u],capture_output=True,text=True).stdout
    m=re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',s,re.S)
    if not m: return 'FAIL '+i
    p=json.loads(m.group(1))['props']['pageProps']
    out={k:p[k] for k in ('params','geojson','bar','population_callout')}
    out['jit']={g['key']:[a for a in g['data'] if a['area']==i] for grp in p['jitterplot']['data'].values() for g in grp}
    json.dump(out,open(fn,'w'))
    if not os.path.exists('../choro.json'): json.dump(p['choropleth'],open('../choro.json','w'))
    return fn
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(get,items): print(r)
