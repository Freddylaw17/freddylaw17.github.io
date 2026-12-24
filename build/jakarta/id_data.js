/* Indonesian labels for the shared data (the data file is in English) */
const _tl=Number.prototype.toLocaleString;Number.prototype.toLocaleString=function(l,o){return _tl.call(this,l||"id-ID",o)};
{const FI={C:'Katolik',L:'Lutheran dan gereja Batak',R:'Reformed dan Protestan arus utama (PGI)',M:'Metodis',V:'Injili',B:'Baptis',T:'Pentakosta dan karismatik',A:'Masehi Advent Hari Ketujuh',O:'Ortodoks',E:'Anglikan',X:'Sinode lain dan independen'};
const SI={'Jakarta houses of worship register 2023':'Daftar rumah ibadah Pemprov DKI 2023','Jakarta houses of worship register 2024–25':'Daftar rumah ibadah Pemprov DKI 2024–25','Jakarta houses of worship survey':'Survei rumah ibadah Pemprov DKI','Jakarta 1:1,000 base map':'Peta dasar Jakarta 1:1.000'};
 D.fam.forEach(f=>{f[1]=FI[f[0]]||f[1]});
 D.cong.forEach(c=>{c.fm=FI[c.g]||c.fm;c.t=SYNMAP[c.t]||c.t;if(c.a=='Withheld: a flat in a residential block')c.a='Disembunyikan: unit di gedung hunian';c.dn=c.dn.split('; ').map(x=>SI[x]||x).join('; ');c.lt=(c.lt||[]).map(x=>LMAP[x]||x)});}
