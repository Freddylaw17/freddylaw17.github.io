# HCP census population (RGPH 1994/2004/2014/2024, legal population), from citypopulation.de's table of the HCP results.
import json,pickle
out=json.load(open('/tmp/cas/raw/cp.json'))
CP={}
for c in out:
    if len(c)>=7 and c[1] in ('Arrondissement','Urban Commune','Rural Commune','Commune'):
        CP.setdefault(c[0],[]).append([None if v=='...' else int(v.replace(',','')) for v in c[3:7]])
MAP={'Al Fida':'Al Fida','Mers Sultan':'Mers-Sultan','Aïn Chock':'Aîn-Chock','Aïn Sebaâ':'Aïn Sebaâ','Hay Mohammadi':'Hay-Mohammadi','Roches Noires':'Assoukhour Assawda [Roches Noires]',
 "Ben M'Sick":"Ben M'sick",'Sbata':'Sbata','Anfa':'Anfa','Maârif':'El Maârif','Méchouar de Casablanca':'Méchouar de Casablanca','Sidi Belyout':'Sidi Belyout','Hay Hassani':'Hay-Hassani',
 'Moulay Rachid':'Moulay Rachid','Sidi Othmane':'Sidi Othmane','Sidi Bernoussi':'Sidi Bernoussi','Sidi Moumen':'Sidi Moumen','Aïn Harrouda':'Aïn Harrouda','Bni Yakhlef':'Bni Yakhlef',
 'Chellalate':'Ech-challalate','Mohammédia':'Mohammédia','Sidi Moussa Ben Ali':'Sidi Moussa Ben Ali','Sidi Moussa El Majdoub':'Sidi Moussa El Majdoub','El Majjatia Ouled Taleb':'Al Majjatia Oulad Taleb',
 'Lahraouyine':'Lahraouyine','Médiouna':'Mediouna','Sidi Hajjaj Oued Hassar':'Sidi Hajjaj Oued Hassar','Tit Mellil':'Tit Mellil','Bouskoura':'Bouskoura','Dar Bouazza':'Dar Bouazza','Nouaceur':'Nouaceur',
 'Oulad Azzouz':'Oulad Azzouz','Oulad Salah':'Oulad Salah'}
F=pickle.load(open('/tmp/cas/work/areas.pkl','rb'))
tot={}
for f in F:
    v=CP[MAP[f['n']]];assert len(v)==1,(f['n'],v);v=v[0]
    f['c94'],f['c04'],f['c14'],f['c24']=v;tot[f['pref']]=tot.get(f['pref'],0)+v[3]
    if f['n']=='Maârif': f['n']='Maârif'
print(tot,sum(tot.values()))
assert tot=={'Casablanca':3218036,'Mohammédia':514057,'Nouaceur':672324,'Médiouna':345787},tot
pickle.dump(F,open('/tmp/cas/work/areas.pkl','wb'))
