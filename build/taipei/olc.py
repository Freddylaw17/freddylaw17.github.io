A='23456789CFGHJMPQRVWX'
def decode(code):
    c=code.replace('+','').upper().rstrip('0')
    lat=-90.0;lng=-180.0;res=20.0
    pairs=c[:10]
    for i in range(0,len(pairs),2):
        lat+=A.index(pairs[i])*res;lng+=A.index(pairs[i+1])*res
        if i+2<len(pairs): res/=20
    la_s=res;lo_s=res
    rest=c[10:]
    for ch in rest:
        la_s/=5;lo_s/=4;v=A.index(ch);lat+=(v//4)*la_s;lng+=(v%4)*lo_s
    return lat+la_s/2,lng+lo_s/2
if __name__=='__main__': print(decode('7QQ32GQ9+XX'),decode('7QP3XGV4+4G'))
