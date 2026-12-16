"""Audit test 5. Direction quantities of matched DT/CSC segments in probe v14: sentinels, zero errors, non-finite pulls.
usage: t5_dir_values.py <list>"""
import sys,uproot,numpy as np,awkward as ak
f=lambda x,t=float:ak.to_numpy(ak.flatten(x)).astype(t)
BR='trk_pt io_ch_trk io_ch_det io_ch_st io_ch_dxdz io_ch_dydz io_ch_dxdzerr io_ch_dydzerr io_seg_ch io_seg_dx io_seg_pullx io_seg_haszed io_seg_hasphi io_seg_dxdz io_seg_dydz io_seg_dxdzerr io_seg_dydzerr'.split()
T={}
def add(k,v): T[k]=T.get(k,0)+int(v)
for l in open(sys.argv[1]):
    a=uproot.open(l.split()[1])['probe/t'].arrays(BR); n=len(a)
    off=lambda x:np.concatenate([[0],np.cumsum(ak.to_numpy(ak.num(x)))[:-1]])
    ev=np.repeat(np.arange(n),ak.to_numpy(ak.num(a.io_seg_dx))); g=off(a.io_ch_trk)[ev]+f(a.io_seg_ch,int); t=off(a.trk_pt)[ev]+f(a.io_ch_trk,int)[g]
    det=f(a.io_ch_det,int)[g]; pt=f(a.trk_pt)[t]; hp=f(a.io_seg_hasphi,int)==1; hz=f(a.io_seg_haszed,int)==1
    m=(det<3)&(pt>3)&(np.abs(f(a.io_seg_dx))<50)&(np.abs(f(a.io_seg_pullx))<3)
    sx,sy,ex,ey=[f(a['io_seg_'+v]) for v in('dxdz','dydz','dxdzerr','dydzerr')]; cx,cy,cex,cey=[f(a['io_ch_'+v])[g] for v in('dxdz','dydz','dxdzerr','dydzerr')]
    for nm,d in (('DT',det==1),('CSC',det==2)):
        k=m&d; add(nm+' rows |pullx|<3',k.sum()); add(nm+' hasphi',(k&hp).sum()); add(nm+' haszed',(k&hz).sum())
        xd=k&((det==2)|hp); my=k&((det==2)|hz)
        add(nm+' x-dir used',xd.sum()); add(nm+'   seg dxdz |v|>100',(xd&(np.abs(sx)>100)).sum()); add(nm+'   seg dxdzerr<=0',(xd&(ex<=0)).sum()); add(nm+'   trk dxdz |v|>100',(xd&(np.abs(cx)>100)).sum()); add(nm+'   trk dxdzerr<=0',(xd&(cex<=0)).sum())
        with np.errstate(all='ignore'): ax=np.abs(sx-cx)/np.hypot(ex,cex); ay=np.abs(sy-cy)/np.hypot(ey,cey)
        add(nm+'   x-dir pull not finite',(xd&~np.isfinite(ax)).sum())
        add(nm+' y-dir used',my.sum()); add(nm+'   seg dydz |v|>100',(my&(np.abs(sy)>100)).sum()); add(nm+'   seg dydzerr<=0',(my&(ey<=0)).sum()); add(nm+'   trk dydzerr<=0',(my&(cey<=0)).sum()); add(nm+'   y-dir pull not finite',(my&~np.isfinite(ay)).sum())
        if xd.sum(): T[nm+'   median x-dir pull']=float(np.nanmedian(ax[xd])); T[nm+'   median seg dxdzerr']=float(np.median(ex[xd])); T[nm+'   median trk dxdzerr']=float(np.median(cex[xd]))
        if my.sum(): T[nm+'   median y-dir pull']=float(np.nanmedian(ay[my])); T[nm+'   median seg dydzerr']=float(np.median(ey[my])); T[nm+'   median trk dydzerr']=float(np.median(cey[my]))
for k,v in T.items(): print(k,v)
