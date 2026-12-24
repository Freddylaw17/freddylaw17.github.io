import csv,json,re
def num(x):
    x=(x or '').strip().replace(',','')
    return 0.0 if x in ('-','','na') else float(x)
def read_sz(f):
    rows=list(csv.reader(open(f,encoding='utf-8-sig')))
    hdr=rows[0]; pa=None; out={}; pat={}
    for r in rows[1:]:
        n=r[0].strip()
        if n=='Total': out['_TOTAL']=dict(zip(hdr[1:],map(num,r[1:]))); continue
        if n.endswith(' - Total'): pa=n[:-8].strip(); pat[pa.upper()]=dict(zip(hdr[1:],map(num,r[1:]))); continue
        out[(pa.upper(),n.upper())]=dict(zip(hdr[1:],map(num,r[1:])))
    return out,pat
def read_pa(f):
    rows=list(csv.reader(open(f,encoding='utf-8-sig'))); hdr=rows[0]; out={}
    for r in rows[1:]:
        out[r[0].strip().upper()]=dict(zip(hdr[1:],map(num,r[1:])))
    return out
if __name__=='__main__':
    g=json.load(open('raw/sz_bnd.geojson'))
    keys={(f['properties']['PLN_AREA_N'],f['properties']['SUBZONE_N']) for f in g['features']}
    for f in ['pop_sz25','eth_sz25','dw_sz25','pop_sz20','eth_sz20','dw_sz20']:
        d,_=read_sz(f'raw/{f}.csv'); ks=set(k for k in d if k!='_TOTAL')
        print(f,len(ks),'unmatched data',sorted(ks-keys)[:15],'unmatched bnd',sorted(keys-ks)[:15])
    for f in ['rel_pa25','rel_pa20','lang_pa25','inc_pa25','edu_pa25']:
        d=read_pa(f'raw/{f}.csv'); pas={k[0] for k in keys}
        print(f,len(d),sorted(set(d)-pas-{'TOTAL'})[:10],sorted(pas-set(d))[:20])
