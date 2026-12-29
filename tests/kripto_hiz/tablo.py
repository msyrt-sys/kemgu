# Taban tablosu: 8 öbek, 8 giriş. Giriş (blok j, k): 2^(32j)·(2^24 ± 2^16 ± 2^8 ± 1)·B; k'nin 0,1,2. biti 2^0, 2^8, 2^16'nın artısı.
p=2**255-19; d=-121665*pow(121666,-1,p)%p; I=pow(2,(p-1)//4,p); L=2**252+27742317777372353535851937790883648493
def xr(y):
    xx=(y*y-1)*pow(d*y*y+1,-1,p); x=pow(xx,(p+3)//8,p)
    if (x*x-xx)%p: x=x*I%p
    return p-x if x%2 else x
By=4*pow(5,-1,p)%p; B=(xr(By),By)
def add(P,Q):
    a,b=P;c,e=Q; t=d*a*b*c*e%p
    return ((a*e+b*c)*pow(1+t,-1,p)%p,(b*e+a*c)*pow(1-t,-1,p)%p)
def neg(P): return (-P[0]%p,P[1])
def dbl(P,n):
    for _ in range(n): P=add(P,P)
    return P
def sozler():
    T=[]
    for j in range(8):
        q=[dbl(B,32*j+8*t) for t in range(4)]
        for k in range(8):
            P=q[3]
            for t in range(3): P=add(P,q[t] if k>>t&1 else neg(q[t]))
            x,y=P
            for v in ((y+x)%p,(y-x)%p,2*d*x*y%p): T+=[v>>(64*i)&(2**64-1) for i in range(4)]
    return T
if __name__=='__main__':
    T=sozler(); print(len(T),hex(T[0]))
    for i in range(0,len(T),4): print(','.join('0x%016xULL'%v for v in T[i:i+4])+',')
    c=(2**256-1)*pow(2,-1,L)%L
    f=lambda v,n:[hex(v>>(64*i)&(2**64-1)) for i in range(n)]
    print('yarim',f(pow(2,-1,L),4)); print('ek',f(c,4)); print('mu',f(2**512//L,5)); print('L',f(L,4))
    print('d',[hex(d>>(51*i)&(2**51-1)) for i in range(5)],'d2',[hex(2*d%p>>(51*i)&(2**51-1)) for i in range(5)],'i',[hex(I>>(51*i)&(2**51-1)) for i in range(5)])
