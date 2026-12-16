"""Muons found against pT per region, and fakes per region, release HLT and ours without L1. From out/cells.csv and out/summary.csv. usage: plot.py"""
import csv,os,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
O=os.path.dirname(os.path.abspath(__file__))+'/../out/'; C={'today':'#2a78d6','new noL1 dir':'#eb6834'}; L={'today':'Release HLT, starts from L1','new noL1 dir':'Ours, no L1'}; MK={'today':'o','new noL1 dir':'s'}
d={(r['setup'],r['region'],r['pt']):(int(r['found']),int(r['muons'])) for r in csv.DictReader(open(O+'cells.csv')) if r['sample']=='BsToMuMu'}; s={r['setup']:r for r in csv.DictReader(open(O+'summary.csv'))}
plt.rcParams.update({'font.size':12,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#888'}); fig,ax=plt.subplots(1,4,figsize=(17,5.6),gridspec_kw=dict(width_ratios=[1,1,1,1.05]))
P=['3-4','4-5','5-10','>10']; T=['|eta| < 0.83, barrel','0.83 to 1.24, overlap','1.24 to 2.4, endcap']
for a,g,t in zip(ax,['barrel','overlap','endcap'],T):
    for j,n in enumerate(C):
        k,m=np.array([d[n,g,p] for p in P]).T; e=k/m; z=1.0; c=(e+z/2/m)/(1+z/m); h=z/(1+z/m)*np.sqrt(e*(1-e)/m+z/4/m**2); x=np.arange(4)+(j-.5)*.16
        a.errorbar(x,e,yerr=[np.maximum(e-c+h,0),np.maximum(c+h-e,0)],fmt=MK[n],color=C[n],ms=9,lw=2,label=L[n])
        for i in range(4): a.text(i,-.10-.07*j,f'{k[i]}/{m[i]}',ha='center',fontsize=10,color='#333')
    if g=='barrel': a.text(-.62,-.10,'Rel.',ha='right',fontsize=10); a.text(-.62,-.17,'Ours',ha='right',fontsize=10); a.set_ylabel('fraction of true muons found'); a.legend(frameon=False,loc='upper left',bbox_to_anchor=(0,1.0),fontsize=11)
    a.set_ylim(-.22,1.2 if g=='barrel' else 1.2); a.set_yticks(np.arange(0,1.01,.2)); a.set_xlim(-.6,3.6); a.axvline(2.5,ls=':',color='#999'); a.set_xticks(range(4)); a.set_xticklabels(['3-4','4-5','5-10','> 10\n(overflow)']); a.set_title(t,fontsize=12); a.set_xlabel('true muon pT [GeV]'); a.grid(axis='y',color='#e4e4e4'); a.set_axisbelow(True)
a=ax[3]
for j,n in enumerate(C):
    v=np.array([int(s[n]['fake_'+g]) for g in ('barrel','overlap','endcap')]); y=v/2750; x=np.arange(3)+(j-.5)*.36; a.bar(x,y,.33,color=C[n]); a.errorbar(x,y,yerr=np.sqrt(v)/2750,fmt='none',ecolor='#333',lw=1.5)
    for i in range(3): a.text(x[i],y[i]+np.sqrt(v[i])/2750+.003,str(v[i]),ha='center',fontsize=11)
a.set_xticks(range(3)); a.set_xticklabels(['barrel','overlap','endcap']); a.set_ylabel('fakes per MinBias event'); a.set_title('Fakes, counts in 2750 events',fontsize=12); a.grid(axis='y',color='#e4e4e4'); a.set_axisbelow(True)
fig.suptitle('NOT CHECKED. BsToMuMu and MinBias, 200 pileup, CMSSW_20_1_0_pre5. Prompt true muons, pT > 3 GeV, |eta| < 2.4. Muons below 3 GeV are not counted.\nFound = an HLT muon above 3 GeV within dR 0.05. Fake = no true muon of the same crossing within dR 0.05. Ours has the direction cut and no standalone muon. Bars 68%.',fontsize=11.5)
fig.tight_layout(rect=(0,0,1,.93)); fig.savefig(O+'release_vs_ours.png',dpi=110)
