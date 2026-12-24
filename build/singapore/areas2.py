import csv,json,sys
sys.path.insert(0,'build')
from areas1 import read_sz,read_pa,num
g=json.load(open('raw/sz_bnd.geojson'))
pop25,_=read_sz('raw/pop_sz25.csv'); eth25,ethpa=read_sz('raw/eth_sz25.csv'); dw25,_=read_sz('raw/dw_sz25.csv')
pop20,_=read_sz('raw/pop_sz20.csv'); dw20,_=read_sz('raw/dw_sz20.csv')
fix=lambda d:{(('CHANGI',k[1]) if k[0]=='CENTRAL WATER CATCHMENT' and k[1].startswith('CHANGI') else k):v for k,v in d.items()}
pop20=fix(pop20)
rel25=read_pa('raw/rel_pa25.csv'); rel20=read_pa('raw/rel_pa20.csv')
lang=read_pa('raw/lang_pa25.csv'); inc=read_pa('raw/inc_pa25.csv'); edu=read_pa('raw/edu_pa25.csv')
relEth={r[0].strip():dict(zip(r[0:1]+list(range(len(r)-1)),r)) for r in []}
# national religion x ethnicity (15+), GHS 2025
rows=list(csv.reader(open('raw/relEth25.csv',encoding='utf-8-sig'))); h=rows[0]
ETH=['Chinese','Malays','Indians','Others']
RELK={'No Religion':'NoReligion','Buddhism':'Buddhism','Taoism1/':'Taoism1','Islam':'Islam','Hinduism':'Hinduism','Sikhism':'Sikhism','Catholic':'Christianity_Catholic','Other Christians':'Christianity_OtherChristians','Other Religions':'OtherReligions'}
seed={}
for r in rows[1:]:
    k=r[0].strip()
    if k in RELK: seed[RELK[k]]={e:num(r[h.index(e+'_Total')]) for e in ETH}
RELS=list(RELK.values())
PA_IN_TABLE=set(rel25)-{'TOTAL','OTHERS'}
def pagrp(pa): return pa if pa in PA_IN_TABLE else 'OTHERS'
# ethnic totals (all ages) per PA group, from subzone table
grp_eth={}
for k,v in eth25.items():
    if k=='_TOTAL':continue
    gk=pagrp(k[0]); d=grp_eth.setdefault(gk,{e:0 for e in ETH})
    for e in ETH: d[e]+=v[e+'_Total']
# IPF: P(rel,eth | group) fitted to rel margins (15+) and eth shares
cond={}
for gk,em in grp_eth.items():
    rm=rel25[gk]; T=rm['Total']; et=sum(em.values())
    emarg={e:em[e]/et*T for e in ETH}
    M={r:{e:max(seed[r][e],1.0) for e in ETH} for r in RELS}
    for it in range(200):
        for r in RELS:
            s=sum(M[r].values()); t=rm[r]
            for e in ETH: M[r][e]*= (t/s if s else 0)
        for e in ETH:
            s=sum(M[r][e] for r in RELS); t=emarg[e]
            for r in RELS: M[r][e]*= (t/s if s else 0)
    cond[gk]={e:{r:M[r][e]/max(1e-9,sum(M[q][e] for q in RELS)) for r in RELS} for e in ETH}
def median_income(d):
    bins=[('NoEmployedPerson',None),('Below_1_000',(0,1000))]+[(k,(int(k.split('_')[0])*1000,int(k.split('_')[2])*1000+1000 if k.count('_')==3 else None)) for k in d if k[0].isdigit()]
    # employed households only, from bins
    order=[k for k in d if k not in ('Total','NoEmployedPerson')]
    lo_hi=[]
    for k in order:
        if k=='Below_1_000': lo_hi.append((k,0,1000))
        elif k=='35_000andOver': lo_hi.append((k,35000,45000))
        else:
            p=k.split('_'); a=int(p[0])*1000+int(p[1]) if False else None
            nums=[int(x) for x in k.replace('and','_').split('_') if x.isdigit()]
            lo=nums[0]*1000+nums[1]; hi=nums[2]*1000+nums[3]+1
            lo_hi.append((k,lo,hi))
    tot=sum(d[k] for k,_,_ in lo_hi); half=tot/2; c=0
    for k,lo,hi in lo_hi:
        if c+d[k]>=half: return lo+(hi-lo)*(half-c)/d[k]
        c+=d[k]
out=[]
for f in g['features']:
    p=f['properties']; key=(p['PLN_AREA_N'],p['SUBZONE_N']); pa=p['PLN_AREA_N']; gk=pagrp(pa)
    P=pop25[key]; E=eth25[key]; W=dw25[key]; P0=pop20.get(key,{}).get('Total_Total',0)
    tot=P['Total_Total']
    a={'id':p['SUBZONE_C'],'n':p['SUBZONE_N'].title(),'pa':pa.title(),'reg':p['REGION_N'].title().replace(' Region',''),'pop':tot,'pop20':P0,'paIn':gk!='OTHERS'}
    if tot>0:
        a['u15']=100*(P['Total_0_4']+P['Total_5_9']+P['Total_10_14'])/tot
        a['o65']=100*sum(P[k] for k in ['Total_65_69','Total_70_74','Total_75_79','Total_80_84','Total_85_89','Total_90andOver'])/tot
        for e,k in zip(ETH,['chi','mal','ind','oth']): a[k]=100*E[e+'_Total']/tot
        a['hdb']=100*W['HDBDwellings_Total']/tot; a['hdb12']=100*W['HDBDwellings_HDB1_and2_RoomFlats1']/tot; a['hdb3']=100*W['HDBDwellings_HDB3_RoomFlats']/tot
        a['condo']=100*W['CondominiumandOtherApartments']/tot; a['landed']=100*W['LandedProperties']/tot
        a['chg']=100*(tot-P0)/P0 if P0>=500 else None
        # estimated religion (all residents, using 15+ conditional rates)
        es={e:E[e+'_Total'] for e in ETH}; es_t=sum(es.values()) or 1
        rel={r:sum(es[e]/es_t*cond[gk][e][r] for e in ETH)*100 for r in RELS}
        a['chr_e']=rel['Christianity_Catholic']+rel['Christianity_OtherChristians']; a['cath_e']=rel['Christianity_Catholic']
        a['norel_e']=rel['NoReligion']; a['bud_e']=rel['Buddhism']+rel['Taoism1']; a['isl_e']=rel['Islam']; a['hin_e']=rel['Hinduism']+rel['Sikhism']
    R=rel25[gk]; R0=rel20.get(gk) if gk in rel20 else None
    a['chr_pa']=100*(R['Christianity_Catholic']+R['Christianity_OtherChristians'])/R['Total']
    if R0: a['chr_pa20']=100*(R0['Christianity_Catholic']+R0['Christianity_OtherChristians'])/R0['Total']
    L=lang[gk]; a['l_en']=100*L['English_Total']/L['Total']; a['l_zh']=100*L['Mandarin_Total1']/L['Total']; a['l_dia']=100*L['ChineseDialects_Total1']/L['Total']; a['l_ms']=100*L['Malay_Total1']/L['Total']; a['l_ta']=100*L['IndianLanguages_Tamil_Total1']/L['Total']
    I=inc[gk]; a['inc']=median_income(I); a['noemp']=100*I['NoEmployedPerson']/I['Total']
    U=edu[gk]; a['uni']=100*U['University']/U['Total']
    out.append(a)
json.dump(out,open('areas.json','w'),indent=0)
# checks
import statistics
t=sum(a['pop'] for a in out); print('pop25 sum',t,'official',pop25['_TOTAL']['Total_Total'])
est=sum(a['pop']*a.get('chr_e',0)/100 for a in out); print('est Christian share all ages %.2f%%'%(100*est/t),'official 15+ %.2f%%'%(100*(seed['Christianity_Catholic']['Chinese']*0+sum(seed['Christianity_Catholic'].values())+sum(seed['Christianity_OtherChristians'].values()))/3625000))
# PA check: pop-weighted subzone estimates vs PA figure
for pa in ['BUKIT TIMAH','BEDOK','WOODLANDS','JURONG WEST','TAMPINES']:
    s=[a for a in out if a['pa'].upper()==pa and a['pop']>0]; w=sum(a['pop'] for a in s)
    print(pa,'est %.1f'%(sum(a['pop']*a['chr_e'] for a in s)/w),'PA(15+) %.1f'%s[0]['chr_pa'])
print(len(out), sum(1 for a in out if a['pop']>0))
