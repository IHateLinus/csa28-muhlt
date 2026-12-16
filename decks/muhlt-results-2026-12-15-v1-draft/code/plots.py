"""Plots of the results deck. Every number comes from out/found.csv, minbias.csv and minbias_cells.csv of studies/io-match/2026-12-15-final-table. usage: plots.py"""
import csv,os,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__)); S=H+'/../../../studies/io-match/2026-12-15-final-table/out/'; A=H+'/../assets/'
F={(r['path'],r['sample'],r['region'],r['pt']):(int(r['found']),int(r['muons'])) for r in csv.DictReader(open(S+'found.csv'))}
M={(r['path'],r['kind'],r['region'],r['pt']):int(r['objects']) for r in csv.DictReader(open(S+'minbias_cells.csv'))}
P=['3-4','4-5','5-10','>10']; G=['barrel','overlap','endcap']; T=['Barrel, |η| < 0.83','Overlap, 0.83 to 1.24','Endcap, 1.24 to 2.4']
B,O='#2a78d6','#eb6834'; W=dict(R=('Release, L1 as released',B,'o','white'),Rf=('Release, L1 fixed',B,'o',B),N=('New, no L1',O,'s',O)); KEY=dict(R='R',Rf='R fix',N='N all')
plt.rcParams.update({'font.size':17,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#888'})
def deco(fig,ax,x,note): ax[0].set_ylabel(x[1]); fig.legend(*ax[0].get_legend_handles_labels(),loc='upper left',ncol=3,frameon=False,bbox_to_anchor=(.05,1.0)); fig.text(.985,.905,note,ha='right',fontsize=14,color='#444'); fig.tight_layout(rect=(0,0,1,.9))
fig,ax=plt.subplots(1,3,figsize=(16.8,7.0),sharey=True)
for a,g,t in zip(ax,G,T):
    for j,n in enumerate(W):
        l,c,m,f=W[n]; k,q=np.array([F[KEY[n],'BsToMuMu',g,b] for b in P]).T; e=k/q; c0=(e+.5/q)/(1+1/q); h=np.sqrt(e*(1-e)/q+.25/q**2)/(1+1/q)
        a.errorbar(np.arange(4)+(j-1)*.17,e,yerr=[np.maximum(e-c0+h,0),np.maximum(c0+h-e,0)],fmt=m,color=c,mfc=f,mew=2.2,ms=11,lw=2.2,label=l)
        for i in range(4): a.text(i,-.10-.08*j,f'{k[i]}/{q[i]}',ha='center',fontsize=13,color='#333')
    a.set_title(t,fontsize=18); a.set_xticks(range(4)); a.set_xticklabels(['3-4','4-5','5-10','>10\n(overflow)']); a.set_xlim(-.6,3.6); a.set_ylim(-.31,1.05); a.set_yticks(np.arange(0,1.01,.2)); a.axvline(2.5,ls=':',color='#999'); a.grid(axis='y',color='#e4e4e4'); a.set_axisbelow(True); a.set_xlabel('true muon pT [GeV]')
for j,l in enumerate(('Rel.','Fixed','New')): ax[0].text(-.64,-.10-.08*j,l,ha='right',fontsize=13)
deco(fig,ax,(0,'fraction of true muons found'),'BsToMuMu, PU200, prompt muons above 3 GeV. Bars 68%'); fig.savefig(A+'eff_all.png',dpi=110); plt.close(fig)
fig,ax=plt.subplots(1,3,figsize=(16.8,6.8),sharey=True)
for a,g,t in zip(ax,G,T):
    for j,n in enumerate(W):
        l,c,m,f=W[n]; v=np.array([M.get((KEY[n],'fake',g,b),0) for b in P]); x=np.arange(4)+(j-1)*.28; a.bar(x,v/2750,.25,color=f,edgecolor=c,lw=2,label=l); a.errorbar(x,v/2750,yerr=np.sqrt(v)/2750,fmt='none',ecolor='#333',lw=1.5)
        for i in range(4): a.text(x[i],(v[i]+np.sqrt(v[i]))/2750+.002,str(v[i]),ha='center',fontsize=11.5)
    a.set_title(t,fontsize=18,pad=14); a.set_xticks(range(4)); a.set_xticklabels(['3-4','4-5','5-10','>10\n(overflow)']); a.grid(axis='y',color='#e4e4e4'); a.set_axisbelow(True); a.set_xlabel('HLT muon pT [GeV]')
deco(fig,ax,(0,'fakes per MinBias event'),'MinBias, PU200, counts in 2750 events. Bars 68%'); fig.savefig(A+'fakes_all.png',dpi=110)
for q in KEY.values(): print(q,'fakes from cells',sum(v for k,v in M.items() if k[0]==q and k[1]=='fake'))
