"""Plots of the results deck. Every number comes from out/found.csv, minbias.csv and minbias_cells.csv of studies/timing/2026-12-15-two-paths-consistent. usage: plots.py"""
import csv,os,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__)); S=H+'/../../../studies/timing/2026-12-15-two-paths-consistent/out/'; A=H+'/../assets/'
F={(r['path'],r['sample'],r['region'],r['pt']):(int(r['found']),int(r['muons'])) for r in csv.DictReader(open(S+'found.csv'))}
M={(r['path'],r['kind'],r['region'],r['pt']):int(r['objects']) for r in csv.DictReader(open(S+'minbias_cells.csv'))}
C={'R':'#2a78d6','N':'#eb6834'}; P=['3-4','4-5','5-10','>10']; G=['barrel','overlap','endcap']; T=['Barrel, |η| < 0.83','Overlap, 0.83 to 1.24','Endcap, 1.24 to 2.4']
plt.rcParams.update({'font.size':17,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#888'})
def eff(new,lab,name,rl):
    fig,ax=plt.subplots(1,3,figsize=(16.8,6.4),sharey=True)
    for a,g,t in zip(ax,G,T):
        for j,(p,c,m,l) in enumerate((('R',C['R'],'o',rl),(new,C['N'],'s',lab))):
            k,n=np.array([F[p,'BsToMuMu',g,b] for b in P]).T; e=k/n; c0=(e+.5/n)/(1+1/n); h=np.sqrt(e*(1-e)/n+.25/n**2)/(1+1/n)
            a.errorbar(np.arange(4)+(j-.5)*.16,e,yerr=[np.maximum(e-c0+h,0),np.maximum(c0+h-e,0)],fmt=m,color=c,ms=12,lw=2.5,label=l)
            for i in range(4): a.text(i,-.11-.085*j,f'{k[i]}/{n[i]}',ha='center',fontsize=13.5,color='#333')
        a.set_title(t,fontsize=18); a.set_xticks(range(4)); a.set_xticklabels(['3-4','4-5','5-10','>10\n(overflow)']); a.set_xlim(-.6,3.6); a.set_ylim(-.25,1.05); a.set_yticks(np.arange(0,1.01,.2)); a.axvline(2.5,ls=':',color='#999'); a.grid(axis='y',color='#e4e4e4'); a.set_axisbelow(True); a.set_xlabel('true muon pT [GeV]')
    ax[0].set_ylabel('fraction of true muons found'); ax[0].text(-.64,-.11,'Rel.',ha='right',fontsize=13.5); ax[0].text(-.64,-.195,'New',ha='right',fontsize=13.5)
    fig.legend(*ax[0].get_legend_handles_labels(),loc='upper left',ncol=2,frameon=False,bbox_to_anchor=(.05,1.0)); fig.text(.985,.965,'BsToMuMu, PU200, prompt muons above 3 GeV. Bars 68%',ha='right',fontsize=14,color='#444'); fig.tight_layout(rect=(0,0,1,.93)); fig.savefig(A+name,dpi=110); plt.close(fig)
eff('N all','New, all muons, no L1','eff_all.png','Release HLT, starts from L1'); eff('N trigger','New, needs an L1 muon','eff_trigger.png','Release HLT, starts from L1')
fig,ax=plt.subplots(1,3,figsize=(16.8,6.2),sharey=True)
for a,g,t in zip(ax,G,T):
    for j,(p,c,l) in enumerate((('R',C['R'],'Release HLT, starts from L1'),('N all',C['N'],'New, all muons, no L1'))):
        v=np.array([M.get((p,'fake',g,b),0) for b in P]); x=np.arange(4)+(j-.5)*.38; a.bar(x,v/2750,.35,color=c,label=l); a.errorbar(x,v/2750,yerr=np.sqrt(v)/2750,fmt='none',ecolor='#333',lw=1.6)
        for i in range(4): a.text(x[i],(v[i]+np.sqrt(v[i]))/2750+.002,str(v[i]),ha='center',fontsize=14)
    a.set_title(t,fontsize=18); a.set_xticks(range(4)); a.set_xticklabels(['3-4','4-5','5-10','>10\n(overflow)']); a.grid(axis='y',color='#e4e4e4'); a.set_axisbelow(True); a.set_xlabel('HLT muon pT [GeV]')
ax[0].set_ylabel('fakes per MinBias event'); fig.legend(*ax[0].get_legend_handles_labels(),loc='upper left',ncol=2,frameon=False,bbox_to_anchor=(.05,1.0)); fig.text(.985,.965,'MinBias, PU200, counts in 2750 events. Bars 68%',ha='right',fontsize=14,color='#444'); fig.tight_layout(rect=(0,0,1,.93)); fig.savefig(A+'fakes_all.png',dpi=110)
for p in ('R','N all','N trigger'): print(p,'fakes from cells',sum(v for k,v in M.items() if k[0]==p and k[1]=='fake'))
