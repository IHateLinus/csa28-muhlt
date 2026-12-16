"""Corrected tables from ALL even events, and the 99.5% chi2 point of each candidate on even events with 5 folds (muon tested with a table made without it). NOT CHECKED.
Cells |eta| < 1.4 corrected with E (GeV) MB1 2.2, MB2 2.7, MB3 2.9, MB4 3.8, ME 2.0. Cells >= 1.4 are the stored numbers. Windows, g, use, pair types not changed.
SL option: direction error 0.3 rad added in quadrature for DT segments with 3 or 4 phi hits (one superlayer), their direction is wrong by 0.2-0.8 rad in 5-10% of the cases. The table itself is the same with and without SL.
regions and pT as in chi2_cut.derive. Cut region = |eta| cell 0-7 barrel, 8-11 overlap."""
from model2 import *
import json
EF=[2.2,2.7,2.9,3.8,2.,2.,2.,2.,2.]; NC=14; X3=(0.,-.28,.28); SLE=.3
def sl(z):
    D=z['D'].copy()
    for n,c in((0,'a'),(1,'b')): D[:,n]+=np.where((z['st_'+c]<4)&(z['nphi_'+c]<=4),SLE**2,0)
    return D
CAND={'corr':dict(),'corr 3 starts':dict(st=X3),'corr SL':dict(sl=True),'corr SL 3 starts':dict(sl=True,st=X3),'corr no removal':dict(trunc=False),'corr no removal SL 3 starts':dict(trunc=False,sl=True,st=X3),'stored':dict(E=[0]*9),'stored 3 starts':dict(E=[0]*9,st=X3),'stored SL':dict(E=[0]*9,sl=True),'stored no removal':dict(E=[0]*9,trunc=False)}
if __name__=='__main__':
    z,best=loadbest(); w=z['window']==1; fold=(np.random.default_rng(5).permutation(int(z['muon'].max())+1)%5)[z['muon'].astype(int)]; D0=z['D'].copy(); rng=np.random.default_rng(1); out={}
    print('candidate | region | muons | % below 10: 3-4, 4-5, 5-10, 3-10 | q95 q99 q99.5 (68% range) | width, bias, wrong charge of 1/pT 3-10')
    for nm,kw in CAND.items():
        DX=sl(z) if kw.get('sl') else D0; E=kw.get('E',EF); tr=kw.get('trunc',True); o=np.full((len(w),3),np.nan); st=kw.get('st',(0.,))
        for f in range(5): t=fold==f; M=derive2(z,best&~t,E,ncell=NC,trunc=tr); o[t]=np.stack(curv2(z['y'][t],DX[t],M,z['P'][t],z['e'][t],starts=st),1)
        c=o[:,2]; i=permuon(z,w,c); j=permuon(z,w&(c<10),o[:,1]); cuts=[]
        for r in range(3):
            a=(z['r'][i]==r)&(z['b'][i]>=0)&(z['b'][i]<3); x=c[i][a]; bt=np.percentile([np.percentile(rng.choice(x,len(x)),99.5) for _ in range(300)],[16,84]); s=j[(z['r'][j]==r)&(z['b'][j]>=0)&(z['b'][j]<3)]; v=o[s,0]*z['pt'][s]*z['q'][s]; cuts.append(float(np.percentile(x,99.5)))
            print(nm,RG[r],len(x),*['%.1f'%(100*(c[i][a&(z['b'][i]==b)]<10).mean()) for b in range(3)],'%.1f'%(100*(x<10).mean()),'%.1f %.1f %.1f (%.0f-%.0f)'%(*np.percentile(x,[95,99,99.5]),*bt),'%.3f %+.3f %d'%(w68(v),np.median(v)-1,(v<0).sum()),sep=' | ')
        M=derive2(z,best,E,ncell=NC,trunc=tr); n=nm.replace(' ','_'); np.savez(CE+f'table_{n}.npz',**M); out[nm]=dict(cut995=cuts,sl=bool(kw.get('sl')),starts=list(st))
    json.dump(out,open(O+'candidates.json','w'),indent=1)
