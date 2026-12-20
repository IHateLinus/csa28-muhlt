"""Release (trk<0.25 and release calo) against ours (3 GeV, rho, cut 0.1688 from ana.py) in bins of our muon pT, odd matched muons.
All background classes of ana.py together, and W/Z. usage: python3 bins.py > ../bins.log"""
import numpy as np, pandas as pd
exec(open('look.py').read().split("o = relabel")[0])   # relabel, rows only
O='/home/users/yagil/csa28/exchange/muhlt/studies/iso/2026-12-19-pf-calo-iso/out/'
o=relabel(pd.read_csv(O+'pfiso_cands_1.csv')); e=relabel(pd.read_csv(O+'pfiso_cands_0.csv'))
ew=e['sample'].isin(['WToMuNu','ZMM'])&(e['class']=='prompt'); EA=e['n_3.0_0.0'][ew].mean()/e.rho[ew].mean()
o['rel']=(o.rel_dr>=0)&(o.rel_ecal/o.rel_pt<0.41)&(o.rel_hcal/o.rel_pt<0.40)&(o.rel_hgcal/o.rel_pt<4.70)&(o.reliso_dz005<0.25)
o['ours']=(o.reliso_dz005*o.pt+np.maximum(0,o['n_3.0_0.0']-EA*o.rho))/o.pt<0.1688
R=rows(o); bg=np.zeros(len(o),bool)
for n,h in R[2:]: bg|=h.values
for lab,h in (('W/Z',R[0][1].values),('ttbar W',R[1][1].values),('all backgrounds of the table (rows 3-9)',bg)):
    print(lab)
    for a,b in ((0,5),(5,10),(10,20),(20,30),(30,1e9)):
        d=o[h&(o.rel_dr>=0)&(o.pt>=a)&(o.pt<b)]
        print(f'  pT {a:>3}-{b:<5g} N {len(d):5d}  release(trk&calo) {int(d.rel.sum()):5d}  ours(3,rho) {int(d.ours.sum()):5d}')
