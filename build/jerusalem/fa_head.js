function findings(){const ns=D.cong.filter(c=>c.ti=='s').length,no=D.cong.filter(c=>c.ti=='o').length;
  const fam={};D.cong.forEach(c=>{fam[c.fm]=fam[c.fm]||[0,DEN[c.g][1]];fam[c.fm][0]++});const FM=Object.entries(fam).sort((a,b)=>b[1][0]-a[1][0]);
  const KN={};D.cong.forEach(c=>{KN[c.kn]=(KN[c.kn]||0)+1});const KK=Object.entries(KN).sort((a,b)=>b[1]-a[1]);
  const net={};D.cong.forEach(c=>{if(c.dn)net[c.dn]=(net[c.dn]||0)+1});const NW=Object.entries(net).sort((a,b)=>b[1]-a[1]).slice(0,12);
  const ni=D.cong.filter(c=>c.g=='I').length,ncg=D.cong.filter(c=>c.k=='c').length;
  const old=D.cong.filter(c=>/^Quarter 25 /.test(c.be)).length,oldp=NT.filter(n=>/^Quarter 25 /.test(n.be)).reduce((s,n)=>s+n.m.pop[0],0)/NT.reduce((s,n)=>s+n.m.pop[0],0),oldc=D.cong.filter(c=>/^Quarter 25 /.test(c.be)&&c.k=='c').length;
  const R=NT.filter(n=>n.res),tp=R.reduce((s,n)=>s+n.m.pop[0],0),out=R.reduce((s,n)=>s+(n.m.beyond[0]||0)*n.m.pop[0]/100,0);
  const byPA={};R.forEach(n=>{const p=byPA[n.b]=byPA[n.b]||[0,0];p[0]+=n.m.pop[0];p[1]+=(n.m.beyond[0]||0)*n.m.pop[0]/100});const PA=Object.entries(byPA).sort((a,b)=>b[1][1]-a[1][1]);
  const byL={};R.forEach(n=>{const p=byL[n.b]=byL[n.b]||[0,0];p[0]+=n.m.pop[0]});D.cong.forEach(c=>{if(byL[c.b])byL[c.b][1]++});const LG=Object.entries(byL).map(([k,v])=>[k,1e4*v[1]/v[0]]).sort((a,b)=>b[1]-a[1]);
  const nz=Object.values(byL).filter(v=>!v[1]).length;
  