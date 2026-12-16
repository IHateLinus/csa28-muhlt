"""Plots of the results deck. Every number comes from out/found.csv, minbias.csv and minbias_cells.csv of studies/io-match/2026-12-15-final-table. usage: plots.py"""
import csv,os,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__)); S=H+'/../../../studies/io-match/2026-12-15-final-table/out/'; A=H+'/../assets/'
F={(r['path'],r['sample'],r['region'],r['pt']):(int(r['found']),int(r['muons'])) for r in csv.DictReader(open(S+'found.csv'))}
M={(r['path'],r['kind'],r['region'],r['pt']):int(r['objects']) for r in csv.DictReader(open(S+'minbias_cells.csv'))}
P=['3-4','4-5','5-10','>10']; G=['barrel','overlap','endcap']; T=['Barrel, |η| < 0.83','Overlap, 0.83 to 1.24','Endcap, 1.24 to 2.4']
B,O='#2a78d6','#eb6834'; W=dict(R=('Release, L1 as released',B,'o','white'),Rf=('Release, L1 fixed',B,'o',B),N=('New, no L1',O,'s',O)); KEY=dict(R='R',Rf='R fix',N='N all')
# Figures are 16.8 in wide and shown 1680 px wide, so 1 pt is 1.39 px on the slide. No text below MIN pt (24 px). save() stops if any is, or if two texts overlap or one is cut.
MIN=17.5; plt.rcParams.update({'font.size':20,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#666','axes.titlesize':23,'axes.labelsize':21,'xtick.labelsize':20,'ytick.labelsize':20,'legend.fontsize':22})
def save(fig,name):
    for t in fig.findobj(matplotlib.text.Text): assert not t.get_text().strip() or not t.get_visible() or t.get_fontsize()>=MIN,(name,t.get_text(),t.get_fontsize())
    fig.canvas.draw(); R_=fig.canvas.get_renderer(); L=[(t.get_text(),t.get_window_extent(R_)) for t in fig.findobj(matplotlib.text.Text) if t.get_text().strip() and t.get_visible()]; W_,H_=fig.canvas.get_width_height()
    for i,(t,b) in enumerate(L):
        assert b.x0>=0 and b.y0>=0 and b.x1<=W_+1 and b.y1<=H_+1,('cut',name,t)
        for u,c in L[i+1:]: assert not(b.x0<c.x1 and c.x0<b.x1 and b.y0+2<c.y1 and c.y0+2<b.y1),('overlap',name,t,u)
    fig.savefig(A+name,dpi=200); plt.close(fig)
def frame(h,note,n):
    top,bottom=.80,(1.35+.34*n)/h
    fig,ax=plt.subplots(1,3,figsize=(16.8,h),sharey=True); fig.subplots_adjust(left=.15,right=.985,top=top,bottom=bottom,wspace=.06); fig.text(.985,.885,note,ha='right',fontsize=20); return fig,ax
def rows(ax,R_):
    h=ax[0].get_position().height*ax[0].figure.get_figheight(); y0,dy=-1.38/h,.34/h
    for j,(l,c,f) in enumerate(R_):
        ax[0].text(-.03,y0-dy*j,l,ha='right',va='center',fontsize=19,color=c,transform=ax[0].transAxes,fontweight='bold')
        for a,g in zip(ax,G):
            for i,b in enumerate(P): a.text(i,y0-dy*j,str(f(g,b)),ha='center',va='center',fontsize=20,color='black',transform=a.get_xaxis_transform())
TK=['3-4','4-5','5-10','>10\noverflow']; D='#1c5cab'; E='#b8431a'
fig,ax=frame(7.0,'BsToMuMu, PU200, prompt muons above 3 GeV. Bars 68%',4)
for a,g,t in zip(ax,G,T):
    for j,n in enumerate(W):
        l,c,m,f=W[n]; k,q=np.array([F[KEY[n],'BsToMuMu',g,b] for b in P]).T; e=k/q; c0=(e+.5/q)/(1+1/q); h=np.sqrt(e*(1-e)/q+.25/q**2)/(1+1/q)
        a.errorbar(np.arange(4)+(j-1)*.2,e,yerr=[np.maximum(e-c0+h,0),np.maximum(c0+h-e,0)],fmt=m,color=c,mfc=f,mew=2.8,ms=10,lw=2.8,label=l)
    a.set_title(t,pad=10); a.set_xticks(range(4)); a.set_xticklabels(TK); a.set_xlim(-.55,3.55); a.set_ylim(0,1.06); a.set_yticks(np.arange(0,1.01,.2)); a.axvline(2.5,ls=':',color='#999'); a.grid(axis='y',color='#e4e4e4'); a.set_axisbelow(True); a.set_xlabel('true muon pT [GeV]',labelpad=2)
ax[0].set_ylabel('fraction found'); fig.legend(*ax[0].get_legend_handles_labels(),loc='upper left',ncol=3,frameon=False,bbox_to_anchor=(.12,1.01),handletextpad=.3)
rows(ax,[('All','black',lambda g,b:F['R','BsToMuMu',g,b][1])]+[(l,c,lambda g,b,n=n:F[n,'BsToMuMu',g,b][0]) for l,c,n in (('L1 as released',D,'R'),('L1 fixed',D,'R fix'),('New, no L1',E,'N all'))]); save(fig,'eff_all.png')
T[2]='Endcap, above 1.24'
fig,ax=frame(7.0,'MinBias, PU200, 2750 events. Bars 68%',3)
for a,g,t in zip(ax,G,T):
    for j,n in enumerate(W):
        l,c,m,f=W[n]; v=np.array([M.get((KEY[n],'fake',g,b),0) for b in P]); x=np.arange(4)+(j-1)*.28; a.bar(x,v/2750,.25,color=f,edgecolor=c,lw=2.4,label=l); a.errorbar(x,v/2750,yerr=np.sqrt(v)/2750,fmt='none',ecolor='#222',lw=2)
    a.set_title(t,pad=10); a.set_xticks(range(4)); a.set_xticklabels(TK); a.set_xlim(-.55,3.55); a.axvline(2.5,ls=':',color='#999'); a.grid(axis='y',color='#e4e4e4'); a.set_axisbelow(True); a.set_xlabel('HLT muon pT [GeV]',labelpad=2)
ax[0].set_ylabel('fakes per event'); fig.legend(*ax[0].get_legend_handles_labels(),loc='upper left',ncol=3,frameon=False,bbox_to_anchor=(.12,1.01),handletextpad=.4)
rows(ax,[(l,c,lambda g,b,n=n:M.get((n,'fake',g,b),0)) for l,c,n in (('L1 as released',D,'R'),('L1 fixed',D,'R fix'),('New, no L1',E,'N all'))]); save(fig,'fakes_all.png')
for q in KEY.values(): print(q,'fakes from cells',sum(v for k,v in M.items() if k[0]==q and k[1]=='fake'))
# time of the standalone candidates, from out/candidates_odd.csv and window.csv of the standalone-time-cut study
Q=H+'/../../../studies/io-match/2026-12-15-standalone-time-cut/out/'; Z=list(csv.DictReader(open(Q+'candidates_odd.csv'))); w=[r for r in csv.DictReader(open(Q+'window.csv')) if r['name']=='w99'][0]; lo,hi=float(w['low_ns']),float(w['high_ns'])
fig,ax=plt.subplots(1,2,figsize=(16.8,6.8)); fig.subplots_adjust(left=.07,right=.985,top=.79,bottom=.14,wspace=.16); e=np.arange(-110,111,5)  # the first and last bin are under and overflow, beyond 105 ns
for a,d,t in zip(ax,('BsToMuMu','MinBias'),('BsToMuMu, PU200','MinBias, PU200, 2750 events')):
    a.axvspan(lo,hi,color='#dcdcdc',zorder=0); b=np.zeros(len(e)-1); tot=0
    for k,l,c in (('real','muon of this crossing','#2a78d6'),('other','muon of another crossing','#eb6834'),('none','no true muon','#444')):
        v=np.array([float(r['time_ns']) for r in Z if r['sample']==d and r['kind']==k and r['time_ns']]); out_=int((np.abs(v)>105).sum()); h=np.histogram(np.clip(v,-107,107),e)[0]; assert h.sum()==len(v)==sum(r['sample']==d and r['kind']==k for r in Z); a.bar(e[:-1]+2.5,h,4.4,bottom=b,color=c,label=l,zorder=2); b+=h; tot+=len(v); print(d,k,len(v),'in band',((v>=lo)&(v<=hi)).sum(),'under or over',out_)
    a.set_title(f'{t}, {tot} candidates',pad=10); a.set_xlim(-110,110); [a.axvline(x_,ls=':',color='#999') for x_ in(-105,105)]; a.set_xticks([-100,-75,-50,-25,0,25,50,75,100]); a.set_ylim(0,b.max()*1.08); a.set_yticks(np.arange(0,b.max()*1.08,20)); a.grid(axis='y',color='#e4e4e4',zorder=1); a.set_axisbelow(True); a.set_xlabel('candidate time [ns], end bins under and overflow')
ax[0].set_ylabel('candidates per 5 ns'); fig.legend(*ax[0].get_legend_handles_labels(),loc='upper left',ncol=3,frameon=False,bbox_to_anchor=(.06,1.01)); save(fig,'segment_time.png')
