"""Tables and plots of relative track isolation, |dz0| < 0.05 cm, from out/cands_1.csv (odd events). 99% cuts derived on out/cands_0.csv (even events):
ttbar W muons (the cut used), and W+Z sample prompt muons (for comparison). Second pass of the isolation study, with ttbar.
usage: ana.py   writes out/eff_cuts.csv, out/eff_bins.csv, out/*.png, prints the tables. NOT CHECKED."""
import os,csv,numpy as np; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.stats import beta
H=os.path.dirname(os.path.abspath(__file__)); O=H+'/../out/'
def rd(p):
    r=list(csv.DictReader(open(p))); return {k:np.array([x[k] for x in r]) for k in r[0]}
def num(d,k): return d[k].astype(float)
C=rd(O+'cands_1.csv'); E=rd(O+'cands_0.csv'); K='reliso_dz005'
sel=lambda d,s,c:(d['sample']==s)&(d['class']==c)
def eff(k,n):
    p=k/n if n else np.nan; e=np.sqrt(p*(1-p)/n) if n else np.nan; lo=beta.ppf(.16,k,n-k+1) if k>0 else 0.; hi=beta.ppf(.84,k+1,n-k) if k<n else 1.; return p,e,lo,hi
DPI=100; MINPT=24*72/DPI   # 24 px at 1920 px width (figures are 19.2 inch wide at 100 dpi)
plt.rcParams.update({'font.size':22,'axes.titlesize':22,'legend.fontsize':18,'xtick.labelsize':22,'ytick.labelsize':22,'axes.labelsize':22})
def save(fig,name):
    small=[t.get_text() for t in fig.findobj(matplotlib.text.Text) if t.get_text().strip() and t.get_fontsize()<MINPT-1e-6]
    assert not small,f'text below 24 px in {name}: {small[:5]}'
    assert abs(fig.get_size_inches()[0]*DPI-1920)<1; fig.savefig(O+name,dpi=DPI); plt.close(fig); print('wrote',name)
NOTE='PU200, CMSSW_20_1_0_pre5, D128, odd events. HLT muon track pT > 3, |eta| < 2.4, with segments. |dz0| < 0.05 cm. NOT CHECKED'
# classes: label, sample, class, colour, line style
SIG=(('W sample, prompt','WToMuNu','prompt','C0','-'),('Z sample, prompt','ZMM','prompt','C1','-'),('ttbar, W muon','TTbar','W','k','-'),
     ('ttbar, tau mother','TTbar','tau','C4','--'),('BsToMuMu, b decay (check)','BsToMuMu','bdecay','C8','--'))
BKG=(('ttbar, b to mu X','TTbar','b','C3','-'),('ttbar, c to mu X','TTbar','c','C5','-'),('ttbar, pileup muon','TTbar','pileup','C2','-'),
     ('ttbar, fake','TTbar','fake','C7','-'),('MinBias, pileup muon','MinBias','pileup','C2','--'),('MinBias, fake','MinBias','fake','C7','--'))
# --- 0. class content
print('== class content, odd events ==')
for s in ('WToMuNu','ZMM','TTbar','BsToMuMu','MinBias'):
    h=C['sample']==s; u,c=np.unique(C['class'][h],return_counts=True); print(s,'candidates',h.sum(),dict(zip(u,c.tolist())))
    u,c=np.unique(C['tp_motherId'][h],return_counts=True); print('   tp_motherId of the matched tp (-999999 = no tp):',sorted(zip(c.tolist(),u.tolist()),reverse=True))
for s in ('WToMuNu','ZMM'):
    h=sel(C,s,'prompt'); m=np.abs(C['tp_motherId'][h].astype(int)); print(f'   {s} prompt: mother 23/24 {int(((m==23)|(m==24)).sum())}, mother 13 within r<1 cm {int((m==13).sum())}; mother 13 with r>=1 cm left out',int(((C["sample"]==s)&(np.abs(C["tp_motherId"].astype(int))==13)&(num(C,"tp_r")>=1)).sum()))
t=C['sample']=='TTbar'; r=num(C,'tp_r')
for c in ('W','b','c','mu13','tau','other'):
    h=t&(C['class']==c); print(f'   ttbar {c}: N {h.sum()}, production r<1 cm {int((r[h]<1).sum())}, r>=1 {int((r[h]>=1).sum())}')
m=np.abs(C['tp_motherId'].astype(int)); print('   ttbar charm mothers that are charmonium (44x):',int((t&(C['class']=='c')&((m%1000)//10==44)).sum()))
for c in ('pileup','fake'):
    h=t&(C['class']==c); pdg=np.abs(C['trk_any_pdg'][h].astype(int)); bx=C['trk_any_bx'][h].astype(int); ev=C['trk_any_evt'][h].astype(int)
    print(f'   ttbar {c}: N {h.sum()}; own track trk_any_pdg +-13 {int((pdg==13).sum())} (of which bx 0 {int(((pdg==13)&(bx==0)).sum())}); trk_any_evt 0 and bx 0 (hard interaction) {int(((ev==0)&(bx==0)).sum())}; matched pumu_evt 0 {int((C["pumu_evt"][h].astype(int)==0).sum())}')
    u,cc=np.unique(C['trk_any_pdg'][h],return_counts=True); print('      trk_any_pdg:',sorted(zip(cc.tolist(),u.tolist()),reverse=True)[:8])
h=(C['sample']=='MinBias'); 
for c in ('pileup','fake'):
    q=h&(C['class']==c); pdg=np.abs(C['trk_any_pdg'][q].astype(int)); print(f'   MinBias {c}: N {q.sum()}; own track trk_any_pdg +-13 {int((pdg==13).sum())}')
# --- 1. 99% cuts from even events
we=sel(E,'TTbar','W'); pe=sel(E,'WToMuNu','prompt')|sel(E,'ZMM','prompt')
CT=float(np.quantile(num(E,K)[we],.99,method='higher')); CW=float(np.quantile(num(E,K)[pe],.99,method='higher'))
print(f'== 99% cuts, even events: ttbar W muons N = {int(we.sum())} -> {CT:.4f};  W+Z sample prompt N = {int(pe.sum())} -> {CW:.4f}')
for nm,v in (('ttbar W',num(E,K)[we]),('W+Z prompt',num(E,K)[pe])): print(f'   {nm} even: passing reliso < own cut',int((v<(CT if nm=="ttbar W" else CW)).sum()),'of',len(v),'; reliso == 0:',int((v==0).sum()))
CUTS=((f'< {CT:.3f} (99% ttbar W, even)',CT),(f'< {CW:.3f} (99% W+Z, even)',CW),('< 0.1',.1),('< 0.15',.15),('< 0.2',.2),('< 0.3',.3))
# --- 2. efficiency table
w=csv.writer(open(O+'eff_cuts.csv','w')); w.writerow(['class','sample','N','cut','pass','eff','binom_err'])
print('== |dz0| < 0.05 cm, odd events: passed/N, eff +- binomial error ==')
print('class | N | '+' | '.join(c for c,_ in CUTS))
for lab,s,c,_,_ in SIG+BKG:
    v=num(C,K)[sel(C,s,c)]; n=len(v); line=[]
    for cn,cut in CUTS:
        kk=int((v<cut).sum()); p,e,_,_=eff(kk,n); line.append(f'{kk}/{n} {100*p:.1f}+-{100*e:.1f}%'); w.writerow([lab,s,n,round(cut,4),kk,p,e])
    print(lab,'|',n,'|',' | '.join(line))
# --- 3. distributions
fig,axs=plt.subplots(1,2,figsize=(19.2,10.8),sharey=True); b=np.r_[np.linspace(0,2,41),2.05]
for ax,G,tt in zip(axs,(SIG,BKG),('muons that should pass','muons to reject')):
    for lab,s,c,col,ls in G:
        v=num(C,K)[sel(C,s,c)]
        if not len(v): continue
        h,_=np.histogram(np.clip(v,0,2.04),b); h=h/len(v); ax.stairs(h,b,color=col,ls=ls,lw=3,label=f'{lab} N={len(v)}, uf {int((v<0).sum())}, of {int((v>=2).sum())}')
    ax.axvline(2,color='k',ls=':'); ax.text(2.0,.02,'overflow',rotation=90,fontsize=18,ha='right',transform=ax.get_xaxis_transform())
    ax.axvline(CT,color='k',lw=1); ax.set_yscale('log'); ax.set_xlim(0,2.05); ax.set_ylim(3e-4,40); ax.set_title(tt); ax.legend(loc='upper right')
    ax.set_xlabel('relative isolation, sum track pT in dR<0.3 / muon pT')
axs[0].set_ylabel('fraction of muons / 0.05'); axs[0].text(CT+.02,.6,f'99% ttbar W cut {CT:.3f}',fontsize=18,transform=axs[0].get_xaxis_transform())
fig.suptitle(NOTE+'\nuf = underflow (<0), of = overflow (>=2, last bin)',fontsize=18); fig.tight_layout(); save(fig,'reliso_dz0.05.png')
# --- 4. efficiency vs muon pT and track count, ttbar W and ttbar b to mu X, at the ttbar 99% cut
nt=num(C,'ntrk_pt08'); tw=sel(C,'TTbar','W'); NE=np.r_[0,np.round(np.quantile(nt[tw],[.2,.4,.6,.8]),-1),1e9]; PE=(3,5,10,20,1e9)
w2=csv.writer(open(O+'eff_bins.csv','w')); w2.writerow(['cut','variable','bin','class','N','pass','eff','binom_err'])
for var,x,edges,xl in (('ntrk',nt,NE,'number of tracks pT > 0.8 GeV in the event (stand-in for number of vertices)'),('pt',num(C,'pt'),PE,'muon track pT [GeV]')):
    fig,ax=plt.subplots(figsize=(19.2,10.8))
    lbs=[f'{edges[i]:.0f}-{edges[i+1]:.0f}' if edges[i+1]<1e8 else f'>{edges[i]:.0f}' for i in range(len(edges)-1)]
    if var=='ntrk': lbs[0]=f'<{edges[1]:.0f}'
    for j,(lab,s,c,col) in enumerate((('ttbar, W muon','TTbar','W','k'),('ttbar, b to mu X','TTbar','b','C3'))):
        h=sel(C,s,c); xs=[];ys=[];lo=[];hi=[]
        for i in range(len(edges)-1):
            bb=h&(x>=edges[i])&(x<edges[i+1]); n=int(bb.sum()); kk=int((num(C,K)[bb]<CT).sum()); p,e,l_,h_=eff(kk,n); xi=i+(j-.5)*.2
            w2.writerow([round(CT,4),var,lbs[i],lab,n,kk,p,e]); print(f'cut {CT:.3f} {var} {lbs[i]:>10} {lab:18} {kk}/{n} = {100*p:.1f}+-{100*e:.1f}%' if n else f'cut {CT:.3f} {var} {lbs[i]:>10} {lab:18} 0/0')
            if not n: ax.annotate('N=0',(xi,0.5),fontsize=18,ha='center',color=col); continue
            xs.append(xi); ys.append(p); lo.append(p-l_); hi.append(h_-p); ax.annotate(f'{kk}/{n}',(xi,l_-.01),fontsize=18,ha='center',va='top',color=col,rotation=90)
        ax.errorbar(xs,ys,yerr=[lo,hi],fmt='o',ms=12,color=col,label=lab,capsize=5)
    ax.set_xticks(range(len(lbs))); ax.set_xticklabels(lbs); ax.set_ylim(0,1.05); ax.axhline(1,color='gray',lw=1); ax.legend(loc='lower right')
    ax.set_ylabel(f'efficiency of reliso < {CT:.3f} (68% CP)'); ax.set_xlabel(xl+'\nfirst and last bins are open (include under/overflow)')
    ax.set_title(NOTE.replace('odd events.','odd events.\n'),fontsize=18); fig.tight_layout(); save(fig,f'eff_vs_{var}_dz0.05.png')
print('END ok')
