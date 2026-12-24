A='23456789CFGHJMPQRVWX'
class _C: pass
def decode(code):
    c=code.replace('+','').upper();la=-90.0;lo=-180.0;r=20.0
    for k in range(0,min(len(c),10),2):
        la+=A.index(c[k])*r;lo+=A.index(c[k+1])*r;hla=hlo=r;r/=20
    for ch in c[10:]:
        hla/=5;hlo/=4;v=A.index(ch);la+=(v//4)*hla;lo+=(v%4)*hlo
    o=_C();o.latitudeCenter=la+hla/2;o.longitudeCenter=lo+hlo/2;return o
