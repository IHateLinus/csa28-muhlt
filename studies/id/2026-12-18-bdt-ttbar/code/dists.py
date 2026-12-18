"""Copied from 2026-12-17-bdt-quality/code/dists.py, classes of the third pass, |dxy|/error with beam width added.
Input distributions per class, odd half, unit area, log y, with underflow and overflow bins (grey) and their counts in the legend. usage: dists.py
One plot per quality input (selected ones marked in the title) and one for |dxy|/error (not an input). Output out/dist_<var>.png and out/dist_counts.csv."""
import os,sys,json,numpy as np,pandas as pd; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from lib import load,NAME,check_text,FS,O
d=load(False); te=d[d.parity==1]; sel=json.load(open(O+'/selection.json'))['selected']
CL=[('prompt W/Z',te.cls=='prompt','C0'),('prompt Upsilon',te.cls=='ups','C2'),('TTbar W',te.cls=='ttW','C9'),('TTbar b',te.cls=='ttb','C3'),('TTbar c',te.cls=='ttc','C6'),
    ('BsToMuMu b',te.cls=='b','C5'),('pileup muons MinBias+TTbar',te.pumu,'C1'),('fakes MinBias+TTbar',te.cls.isin(['fakepu','ttfakepu'])&~te.pumu,'C4')]
R={'chi2ndof':(0,5,50),'fit_hits':(0,35,35),'pixel':(0,15,15),'strip':(0,30,30),'lost':(0,5,5),'stations':(0,5,5),'dt_st':(0,5,5),'csc_st':(0,5,5),'inner':(0,2,2),
   'match_chi2':(0,10,40),'max_pull':(0,10,40),'nseg_win':(0,15,15),'seg_hits':(0,13,26),'seg_time':(0,13,26),'pt_pull':(-10,10,40),'sdxy':(0,20,40),'sdxy_bs':(0,20,40)}
plt.rcParams.update({'font.size':FS,'axes.labelsize':FS,'xtick.labelsize':FS,'ytick.labelsize':FS,'legend.fontsize':FS-2}); rows=[]
for v,(lo,hi,nb) in R.items():
    e=np.linspace(lo,hi,nb+1); w=e[1]-e[0]; f,ax=plt.subplots(figsize=(10,13)); ymin=1
    for nm,m,c in CL:
        x=te[v].values[m.values]; nn=np.isnan(x); x=x[~nn]; h,_=np.histogram(x,e); u=int((x<lo).sum()); o=int((x>=hi).sum()); n=len(x)
        if n==0: rows.append([v,nm,0,0,0,int(nn.sum())]); continue
        y=np.r_[u,h,o]/n; xe=np.r_[lo-w,e,hi+w]; ax.stairs(y,xe,lw=2.5,color=c,label=f'{nm} {n}, under {u}, over {o}'+(f', no value {int(nn.sum())}' if nn.sum() else ''))
        ymin=min(ymin,y[y>0].min()); rows.append([v,nm,n,u,o,int(nn.sum())])
    ax.axvspan(lo-w,lo,color='0.85',zorder=0); ax.axvspan(hi,hi+w,color='0.85',zorder=0); ax.set_yscale('log'); ax.set_ylim(ymin/3,30); ax.set_xlim(lo-w,hi+w)
    ax.set_xlabel(NAME[v]+'   (grey: underflow, overflow)'); ax.set_ylabel('fraction of candidates'); ax.legend(loc='upper center',bbox_to_anchor=(0.5,-0.13),frameon=False)
    tag='selected' if v in sel else ('not an input' if v in('sdxy','sdxy_bs') else 'not selected')
    ax.set_title(f'{NAME[v]}, {tag}\nPU200 20_1_0_pre5, pT>3, |eta|<2.4, odd half',fontsize=FS-2); f.tight_layout(); check_text(f); f.savefig(f'{O}/dist_{v}.png',dpi=96); plt.close(f)
pd.DataFrame(rows,columns=['input','class','N with value','underflow','overflow','no value']).to_csv(O+'/dist_counts.csv',index=False); print('END ok')
