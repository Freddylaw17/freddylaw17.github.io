# region = Metropolregion FrankfurtRheinMain (IHK definition, 8 cities + 18 Landkreise; Hanau kreisfrei since 1 Jan 2026)
import geopandas as gpd,json
KRS={'06412':'Frankfurt am Main','06415':'Hanau','06414':'Wiesbaden','06411':'Darmstadt','06413':'Offenbach am Main','06436':'Main-Taunus-Kreis','06434':'Hochtaunuskreis','06440':'Wetteraukreis','06435':'Main-Kinzig-Kreis','06438':'Kreis Offenbach','06433':'Kreis Groß-Gerau','06432':'Kreis Darmstadt-Dieburg','06437':'Odenwaldkreis','06431':'Kreis Bergstraße','06439':'Rheingau-Taunus-Kreis','06533':'Kreis Limburg-Weilburg','06531':'Kreis Gießen','06535':'Vogelsbergkreis','06631':'Kreis Fulda','07315':'Mainz','07319':'Worms','07331':'Kreis Alzey-Worms','07339':'Kreis Mainz-Bingen','09661':'Aschaffenburg','09671':'Kreis Aschaffenburg','09676':'Kreis Miltenberg'}
G='/tmp/fr/vg250/vg250_ebenen_0101/DE_VG250.gpkg'
g=gpd.read_file(G,layer='vg250_gem');g=g[(g.GF==4)&(g.AGS.str[:5].isin(KRS))].copy()
g['krs']=g.AGS.str[:5];g=g.dissolve(by='AGS',aggfunc='first').reset_index()
k=gpd.read_file(G,layer='vg250_krs');k=k[(k.GF==4)&(k.AGS.isin(KRS))].dissolve(by='AGS',aggfunc='first').reset_index()
print(len(g),'Gemeinden',len(k),'Kreise',round(g.to_crs(3035).area.sum()/1e6),'km2')
g[['AGS','GEN','BEZ','krs','geometry']].to_file('/tmp/fr/gem.gpkg');k[['AGS','GEN','BEZ','geometry']].to_file('/tmp/fr/krs.gpkg')
print(g.to_crs(3035).total_bounds, g.to_crs(4326).total_bounds)
