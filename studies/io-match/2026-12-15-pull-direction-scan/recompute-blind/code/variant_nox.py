"""Cells with zero Cx entries: default = no x cut. Variant = station never passes there."""
import lib, main
from main import *
d0=main.derive
t0=table1(*build()[:2])
def d2(*a,**k):
    C=d0(*a,**k); X=C[0].copy(); X[np.isinf(X)]=-1; return X,C[1]
main.derive=d2
Fa,Ft,info,M,R,TC,lg=build(); t=table1(Fa,Ft)
print('cells without x entries (M):',[(PTB[p],REG[r],k//4+1,k%4+1) for p,r,k in np.argwhere(M[0]<0)]); print('same, R:',len(np.argwhere(R[0]<0)),'T:',[len(np.argwhere(c[0]<0)) for c in TC])
t['k_default']=t0.k.values; t['bkg_default']=t0.bkg.values; print(t[['tagged','set','k','k_default','bkg','bkg_default']].to_string(index=False))
i0=main.build.__globals__; print('chosen q, all, f=.99',[[QG[i] for i in r] for r in info[False][0][.99]])
