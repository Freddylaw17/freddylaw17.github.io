# Add census indicators to areas.json: residents scaled to INDEC total population per partido/comuna (indicator 37, 2022),
# age (182), material deprivation IPMH (203) by radio -> fracción; growth 2010-2022 by partido/comuna.
import json,collections,os
O='/tmp/ba/'
A=json.load(open(O+'areas.json'));P=json.load(open(O+'respts.json'))
def rec(f,key=None):
    d=json.load(open(O+f))['body']['data'];return {x['path_97069']:x['value'] for x in d if x['value'] is not None}
pop={x['path_97069']:x['value'] for x in json.load(open(O+'r187.json'))['body']['data']}
k014=rec('r182_13224.json');k6579=rec('r182_13226.json');k80=rec('r182_13227.json');ip=rec('r203.json')
ipc=rec('r203c.json') if os.path.exists(O+'r203c.json') and os.path.getsize(O+'r203c.json')>1e6 else {}
tot={x['code_1030']:x['value'] for x in json.load(open(O+'r37.json'))['body']['data']}
P2010={'06028':552902,'06035':342677,'06091':324244,'06260':300959,'06270':163722,'06274':426005,'06371':414196,'06408':181241,'06410':167824,'06412':265981,'06427':1775816,'06434':459263,'06490':616279,'06515':322375,'06539':528494,'06560':452505,'06568':321109,'06658':582943,'06749':163240,'06756':292878,'06760':276190,'06805':376381,'06840':340071,'06861':269420,
 '02007':205886,'02014':157932,'02021':187537,'02028':218245,'02035':179005,'02042':176076,'02049':220591,'02056':187237,'02063':161797,'02070':166022,'02077':189832,'02084':200116,'02091':231331,'02098':225970,'02105':182574}
assert sum(v for k,v in P2010.items() if k[:2]=='06')==9916715 and sum(v for k,v in P2010.items() if k[:2]=='02')==2890151
hh=collections.Counter()
for p in P: hh[p[4][:5]]+=p[2]
sc={d:tot[d]/hh[d] for d in hh}
print('scale',round(min(sc.values()),4),round(max(sc.values()),4))
for p in P: p[2]=round(p[2]*sc[p[4][:5]],2)
agg=collections.defaultdict(lambda: collections.Counter())
for p in P:
    r=p[4];f=r[:7];w=pop[r];a=agg[f]
    a['hp']+=w;a['k']+=k014.get(r,0);a['o']+=k6579.get(r,0)+k80.get(r,0);a['o80']+=k80.get(r,0)
    if r in ip: a['ipw']+=w;a['ip']+=ip[r]*w
    if r in ipc: a['icw']+=w;a['ic']+=ipc[r]*w
for a in A:
    g=agg[a['id']];d=a['dcode'];a['pop']=round(a['pop']*sc[d])
    a['u15']=100*g['k']/g['hp'] if g['hp'] else None;a['o65']=100*g['o']/g['hp'] if g['hp'] else None;a['o80']=100*g['o80']/g['hp'] if g['hp'] else None
    a['ipmh']=g['ip']/g['ipw'] if g['ipw'] else None;a['conv']=g['ic']/g['icw'] if g['icw'] else None
    a['chg']=100*(tot[d]/P2010[d]-1)
json.dump(A,open(O+'areas.json','w'),ensure_ascii=False);json.dump(P,open(O+'respts.json','w'))
print('pop',sum(a['pop'] for a in A),sum(tot[d] for d in sc),'ipmh range',min(a['ipmh'] for a in A if a['ipmh'] is not None),max(a['ipmh'] for a in A if a['ipmh'] is not None),'conv',len(ipc))
