"""Quick look: dxy reference (beam offset fit dxy = -x0 sin phi + y0 cos phi), variable ranges, pT spectra. usage: look.py"""
import pandas as pd,numpy as np; d=pd.read_csv(__file__.rsplit('/code',1)[0]+'/out/cands.csv')
p=d[d['sample'].isin(['WToMuNu','ZMM'])&d.motherId.abs().isin([23,24,13])]
for c in ['dxy','fit_dxy']:
    x=p[c].values; ph=p.phi.values; A=np.c_[np.sin(ph),np.cos(ph),np.ones(len(ph))]; s=np.linalg.lstsq(A,x,rcond=None)[0]; print(c,'median %.4f  16-84: %.4f %.4f   fit sin,cos,const:'%(np.median(x),*np.percentile(x,[16,84])),np.round(s,4))
print('corr dxy fit_dxy',np.corrcoef(p.dxy,p.fit_dxy)[0,1],'median |diff|',np.median(abs(p.dxy-p.fit_dxy)),' nhits==fit hits',(p.nhits==p.nfit_hits).mean())
pd.set_option('display.width',200); V=['pt','chi2ndof','nhits','pixel','lost','stations','fit_dxyerr']
print('prompt W/Z\n',p[V].describe().round(3))
b=d[(d['sample']=='BsToMuMu')&(d.motherId.abs()//100%10==5)]; print('b\n',b[V].describe().round(3))
f=d[(d['sample']=='MinBias')&(d.trk_tp<0)]; print('MinBias fake/pileup\n',f[V].describe().round(3))
E=[3,5,10,20,1e9]; print('pT 3-5 5-10 10-20 >20  prompt',np.histogram(p.pt,E)[0],' b',np.histogram(b.pt,E)[0],' MinBias',np.histogram(f.pt,E)[0])
