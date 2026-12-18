"""Tables and plots of relative track isolation from out/cands_1.csv (odd events). 99% prompt cut derived on out/cands_0.csv (even events).
usage: ana.py   writes out/*.csv, out/*.png, prints the tables. NOT CHECKED."""
import os,csv,numpy as np; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.stats import beta
H=os.path.dirname(os.path.abspath(__file__)); O=H+'/../out/'
def rd(p):
    r=list(csv.DictReader(open(p))); return {k:np.array([x[k] for x in r]) for k in r[0]}
def num(d,k): return d[k].astype(float)
C=rd(O+'cands_1.csv'); E=rd(O+'cands_0.csv')
DZ=(('reliso_dz005','0.05'),('reliso_dz010','0.1'),('reliso_dz020','0.2')); CUTS=(0.1,0.2,0.3,0.5,1.0)
CL=(('W prompt','WToMuNu','prompt','C0'),('Z prompt','ZMM','prompt','C1'),('b decay','BsToMuMu','bdecay','C3'),('MinBias pileup muon','MinBias','pileup','C2'),('MinBias fake','MinBias','fake','C7'))
sel=lambda d,s,c:(d['sample']==s)&(d['class']==c)
def eff(k,n):
    p=k/n if n else np.nan; e=np.sqrt(p*(1-p)/n) if n else np.nan; lo=beta.ppf(.16,k,n-k+1) if k>0 else 0.; hi=beta.ppf(.84,k+1,n-k) if k<n else 1.; return p,e,lo,hi
plt.rcParams.update({'font.size':26,'axes.titlesize':24,'legend.fontsize':20,'xtick.labelsize':24,'ytick.labelsize':24})
NOTE='PU200, CMSSW_20_1_0_pre5, odd events.\nMuon: HLT track pT > 3, |eta| < 2.4, with segments. NOT CHECKED'
# --- 0. class content
print('== class content, odd events ==')
for s in ('WToMuNu','ZMM','BsToMuMu','MinBias'):
    h=C['sample']==s; u,c=np.unique(C['class'][h],return_counts=True); print(s,'candidates',h.sum(),dict(zip(u,c.tolist())))
    u,c=np.unique(C['tp_motherId'][h],return_counts=True); print('   tp_motherId of the matched tp (-999999 = no tp):',sorted(zip(c.tolist(),u.tolist()),reverse=True))
print('candidates with a second track within dR<0.01 and pT within 10% in the cone:',int((num(C,'n_dup_in_cone')>0).sum()),'of',len(C['pt']))
# --- 1. 99% cut from even-event prompt (W and Z together)
pe=sel(E,'WToMuNu','prompt')|sel(E,'ZMM','prompt'); C99={k:float(np.quantile(num(E,k)[pe],.99,method='higher')) for k,_ in DZ}
print('== 99% prompt cut, even events, W+Z prompt N =',int(pe.sum()),{z:round(C99[k],4) for k,z in DZ})
# --- 2. distributions
for k,z in DZ:
    fig,ax=plt.subplots(figsize=(16,9)); b=np.r_[np.linspace(0,2,41),2.05]
    for lab,s,c,col in CL:
        v=num(C,k)[sel(C,s,c)]
        if not len(v): continue
        h,_=np.histogram(np.clip(v,0,2.04),b); h=h/len(v); ax.stairs(h,b,color=col,lw=3,label=f'{lab} (N={len(v)}, underflow {int((v<0).sum())}, overflow {int((v>=2).sum())})')
    ax.axvline(2,color='k',ls=':'); ax.text(2.0,.35,'overflow',rotation=90,fontsize=20,transform=ax.get_xaxis_transform())
    ax.set_yscale('log'); ax.set_xlim(0,2.05); ax.set_xlabel('relative track isolation (sum pT in dR<0.3) / muon pT'); ax.set_ylabel('fraction of muons / 0.05')
    ax.set_title(f'|dz0| < {z} cm, tracks pT > 0.8 GeV. '+NOTE,fontsize=20); ax.legend(loc='upper right'); fig.tight_layout(); fig.savefig(O+f'reliso_dz{z}.png',dpi=120); plt.close(fig)
# --- 3. efficiency table
w=csv.writer(open(O+'eff_cuts.csv','w')); w.writerow(['dz0_cm','class','sample','N','cut','pass','eff','binom_err'])
for k,z in DZ:
    print(f'== |dz0| < {z} cm: efficiency of reliso < cut, pass/N, eff +- binomial error ==')
    print('class | N | '+' | '.join(f'< {c}' for c in CUTS)+f' | < {C99[k]:.3f} (99% even prompt)')
    for lab,s,c,_ in CL+(('W+Z prompt',None,'prompt',None),):
        h=(sel(C,'WToMuNu',c)|sel(C,'ZMM',c)) if s is None else sel(C,s,c); v=num(C,k)[h]; n=len(v); line=[]
        for cut in CUTS+(C99[k],):
            kk=int((v<cut).sum()); p,e,_,_=eff(kk,n); line.append(f'{kk} {100*p:.1f}+-{100*e:.1f}%'); w.writerow([z,lab,s or 'WToMuNu+ZMM',n,round(cut,4),kk,p,e])
        print(lab,'|',n,'|',' | '.join(line))
# --- 4. prompt efficiency vs track count and muon pT
pp=sel(C,'WToMuNu','prompt')|sel(C,'ZMM','prompt'); nt=num(C,'ntrk_pt08'); qe=np.quantile(nt[pp],[.2,.4,.6,.8]); NE=np.r_[0,np.round(qe,-1),1e9]
PE=(3,5,10,20,1e9); w2=csv.writer(open(O+'eff_bins.csv','w')); w2.writerow(['dz0_cm','cut','variable','bin','sample','N','pass','eff','err'])
nint=num(C,'n_interactions_with_tracks'); print('== stand-ins: correlation of track count (pT>0.8) with number of simulated interactions with a matched track, all candidates: r = %.3f; mean ratio tracks/interaction %.1f'%(np.corrcoef(nt,nint)[0,1],np.mean(nt/nint)))
for var,x,edges,xl in (('ntrk',nt,NE,'number of tracks pT > 0.8 GeV in the event (stand-in for number of vertices)'),('pt',num(C,'pt'),PE,'muon track pT [GeV]')):
    for k,z in DZ:
        fig,axs=plt.subplots(1,2,figsize=(19.2,9),sharey=True)
        for ax,(cn,cut) in zip(axs,(('< 0.5',0.5),(f'< {C99[k]:.3f} (99% prompt, even)',C99[k]))):
            for j,(s,col,lab) in enumerate((('WToMuNu','C0','W prompt'),('ZMM','C1','Z prompt'))):
                h=sel(C,s,'prompt'); xs=[];ys=[];lo=[];hi=[]
                for i in range(len(edges)-1):
                    b=h&(x>=edges[i])&(x<edges[i+1]); n=int(b.sum()); kk=int((num(C,k)[b]<cut).sum()); p,e,l_,h_=eff(kk,n)
                    lb=f'{edges[i]:.0f}-{edges[i+1]:.0f}' if edges[i+1]<1e8 else f'>{edges[i]:.0f}'; w2.writerow([z,round(cut,4),var,lb,s,n,kk,p,e])
                    print(f'dz{z} cut {cut:.3f} {var} {lb:>10} {s:8} {kk}/{n} = {100*p:.1f}+-{100*e:.1f}%' if n else f'dz{z} cut {cut:.3f} {var} {lb:>10} {s:8} 0/0')
                    if not n: ax.annotate('N=0',(i+(j-.5)*.15,0.86),fontsize=18,ha='center',color=col,rotation=90)
                    if n: xs.append(i+(j-.5)*.15); ys.append(p); lo.append(p-l_); hi.append(h_-p); ax.annotate(f'{kk}/{n}',(i+(j-.5)*.15,max(p-(p-l_)-.004,0.9)),fontsize=18,ha='center',va='top',color=col,rotation=90)
                ax.errorbar(xs,ys,yerr=[lo,hi],fmt='o',ms=10,color=col,label=lab,capsize=4)
            lbs=[f'{edges[i]:.0f}-{edges[i+1]:.0f}' if edges[i+1]<1e8 else f'>{edges[i]:.0f}' for i in range(len(edges)-1)]
            if var=='ntrk': lbs[0]=f'<{edges[1]:.0f}'
            ax.set_xticks(range(len(lbs))); ax.set_xticklabels(lbs,rotation=20 if var=='ntrk' else 0); ax.set_title(f'reliso {cn}',fontsize=24); ax.set_ylim(0.85,1.01); ax.axhline(1,color='gray',lw=1)
        axs[0].set_ylabel('prompt efficiency (68% Clopper-Pearson)'); axs[0].legend(loc='lower left'); fig.supxlabel(xl+'\nunderflow/overflow: first and last bins are open',fontsize=22)
        fig.suptitle(f'|dz0| < {z} cm. '+NOTE,fontsize=20); fig.tight_layout(); fig.savefig(O+f'eff_vs_{var}_dz{z}.png',dpi=100); plt.close(fig)
# --- 5. open choice check: prompt including tp_motherId +-13 with production vertex r < 0.1 cm
for s in ('WToMuNu','ZMM'):
    h=(C['sample']==s)&(np.abs(C['tp_motherId'].astype(int))==13); r=np.hypot(num(C,'tp_vx'),num(C,'tp_vy')); g=h&(r<0.1); v=num(C,'reliso_dz010')
    print(f'{s}: matched tp with mother +-13: {h.sum()}, of which r<0.1 cm {g.sum()}; dz0.1 reliso<0.5 for those {int((v[g]<.5).sum())}/{g.sum()}; strict prompt {int((v[sel(C,s,"prompt")]<.5).sum())}/{sel(C,s,"prompt").sum()}')
# --- 6. diagnostic: Bs->mumu partner muon. b-decay candidates with another b-decay candidate of the same event within dR<0.3 and |dz| < 0.1
h=sel(C,'BsToMuMu','bdecay'); key=list(zip(C['file'][h],C['evt'][h])); et=num(C,'eta')[h]; ph=num(C,'phi')[h]; z0=num(C,'z0')[h]; v=num(C,'reliso_dz010')[h]; by={}
for i,kk in enumerate(key): by.setdefault(kk,[]).append(i)
part=np.zeros(len(key),bool)
for g in by.values():
    for i in g:
        for j in g:
            if i!=j and np.hypot(et[i]-et[j],np.mod(ph[i]-ph[j]+np.pi,2*np.pi)-np.pi)<0.3 and abs(z0[i]-z0[j])<0.1: part[i]=True
print('b decay: partner b-decay candidate in cone (dR<0.3, dz<0.1):',int(part.sum()),'of',len(part),'; reliso_dz0.1<0.1 with partner',int((v[part]<.1).sum()),'/',int(part.sum()),'without partner',int((v[~part]<.1).sum()),'/',int((~part).sum()))
print('END ok')
