"""Two slides, displaced muons. pT from studies/io-match/2026-12-17-displaced-track/out/gun.npz. Numbers from studies/io-match/2026-12-17-offline-with-inout/out/compare.csv and release.csv of this folder. usage: build.py, then render.py <firefox profile>"""
import csv,os,json,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__)); P=H+'/../project/'; A=H+'/../assets/'; B=['0-1','1-5','5-20','20-50','0-50']
F={r['dxy']:r for r in csv.DictReader(open(H+'/../../../studies/io-match/2026-12-17-offline-with-inout/out/compare.csv')) if (r['sample'],r['region'],r['what'],r['pT'])==('displaced','all','found','3-100')}; Q={r['dxy']:r for r in csv.DictReader(open(H+'/../release.csv'))}
MIN=17.5; plt.rcParams.update({'font.size':20,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#666','axes.titlesize':22,'axes.labelsize':21,'xtick.labelsize':20,'ytick.labelsize':20,'legend.fontsize':21})
def save(fig,name):
    L=[t for t in fig.findobj(matplotlib.text.Text) if t.get_text().strip() and t.get_visible()]; fig.canvas.draw(); R=fig.canvas.get_renderer(); W,Y=fig.canvas.get_width_height(); L=[(t.get_text(),t.get_fontsize(),t.get_window_extent(R)) for t in L]
    for i,(t,s,b) in enumerate(L):
        assert s>=MIN,(t,s); assert b.x0>=0 and b.y0>=0 and b.x1<=W+1 and b.y1<=Y+1,('cut',t)
        for u,_,c in L[i+1:]: assert not(b.x0<c.x1 and c.x0<b.x1 and b.y0+2<c.y1 and c.y0+2<b.y1),('overlap',t,u)
    fig.savefig(A+name,dpi=200); plt.close(fig)

for x in B: assert F[x]['muons']==Q[x]['muons']
S={r['dxy']:r for r in csv.DictReader(open(H+'/../../../studies/io-match/2026-12-17-displaced-l1/out/gun.csv')) if (r['region'],r['pT'])==('all','3-1e+09')}
G=[('0-5',['0-1','1-5']),('5-20',['5-20']),('20-50',['20-50']),('0-50',['0-50'])]; su=lambda D,k:np.array([sum(int(D[b][k]) for b in g) for _,g in G]); n=su(F,'muons'); assert [int(S[x]['N']) for x,_ in G]==list(n)
V=[('Release\nHLT','#2a78d6','o',su(Q,'release')),('New\nL1 SA','#7a1f5c','d',np.array([int(S[x]['L1 SA 0.6']) for x,_ in G])),('New\nno L1','#7a1f5c','D',su(F,'ours all')),('Offline\nno L1','#444444','s',su(F,'off all'))]
fig,ax=plt.subplots(figsize=(16.8,3.75)); fig.subplots_adjust(left=.075,right=.5,top=.88,bottom=.2)
for j,(l,c,m,v) in enumerate(V): e=v/n; ax.errorbar(np.arange(4)+(j-1.5)*.17,100*e,yerr=100*np.sqrt(e*(1-e)/n),fmt=m,color=c,mfc='white' if m=='d' else c,mew=2.6,ms=11,lw=2.6)
ax.set_xticks(range(4)); ax.set_xticklabels(['0-5','5-20','20-50','all']); ax.set_xlim(-.5,3.5); ax.axvline(2.5,color='#999'); ax.set_ylim(-4,106); ax.grid(axis='y',color='#e4e4e4'); ax.set_axisbelow(True); ax.set_xlabel('distance to the beam line dxy [cm]',labelpad=2); ax.set_ylabel('found [%]'); ax.set_title('Displaced muon gun, no pileup, pT > 3 GeV, |η| < 2.4',pad=8)
X=[.53,.65,.725,.8,.875,.955]; y=.8
for x,t,c in zip(X,['dxy','N']+[v[0] for v in V],['#000','#000']+[v[1] for v in V]): fig.text(x,y,t,ha='left' if x==X[0] else 'center',va='center',fontsize=20,fontweight='bold',color=c)
for i,(b,_) in enumerate(G):
    for x,t in zip(X,[b+' cm' if i<3 else 'all',str(n[i])]+[f'{100*v[3][i]/n[i]:.1f}%' for v in V]): fig.text(x,y-.2-i*.125,t,ha='left' if x==X[0] else 'center',va='center',fontsize=20)
save(fig,'found.png')
def box(x,y,w,h,t,s=(),fill='#fff',c='#000'):
    o=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{c}" stroke-width="2.5"/>'; L=len(t)+len(s); y0=y+h/2-(len(t)*36+len(s)*32)/2+28
    for i,q in enumerate(t): o+=f'<text x="{x+w/2}" y="{y0+i*36}" font-size="30" font-weight="700" text-anchor="middle">{q}</text>'
    for i,q in enumerate(s): o+=f'<text x="{x+w/2}" y="{y0+len(t)*36+i*32-2}" font-size="26" text-anchor="middle">{q}</text>'
    return o
ar=lambda x1,y1,x2,y2:f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#000" stroke-width="3" marker-end="url(#a)"/>'
tx=lambda x,y,L,w=400:''.join(f'<text x="{x}" y="{y+i*34}" font-size="26" font-weight="{w}">{q}</text>' for i,q in enumerate(L))
O1,P1='#fdece4','#f3e6ef'
O1='#f3e6ef'
svg='<svg width="1680" height="168" viewBox="-3 -3 1686 168" font-family="Arial, Helvetica, sans-serif"><defs><marker id="a" markerWidth="9" markerHeight="8" refX="8" refY="4" orient="auto"><path d="M0,0 L9,4 L0,8 z"/></marker></defs>'
B5=[(['Segments'],['not used by','prompt muons']),(['Standalone 1'],['pointing to the','beam line,','2 stations']),(['Standalone 2'],['on the rest,','any direction,','3 stations']),(['L1 standalone'],['muon within','ΔR 0.6']),(['Kalman fit'],['pT without','the beam spot']),(['Tracker track'],['added when found,','not required'])]
for q,(t,u) in enumerate(B5): svg+=box(q*286,5,248,150,t,u,O1)+(ar(q*286+248,80,q*286+283,80) if q<5 else '')
svg+='</svg>'
txt=lambda b,t:f'<p style="margin:0 0 2px;font-size:26px;line-height:36px"><b>{b}</b> {t}</p>'
body=svg+'<img src="assets/found.png" style="width:1680px;display:block;margin:0 0 2px">'+txt('','MinBias events with a muon above 20 GeV are 0.4% without L1, and 1 event of 5500 with the L1 muon.')+txt('','A tracker track is found for 41% of our muons, 45% above 10 GeV. It improves the pT, next slide.')+txt('','The most we can get with L1 standalone is 68%, 85% in the barrel and 55% in the endcap.')+txt('','Muon ID and isolation come last.')
def slide(i,n,topic,ti,body,src): open(f'{P}slides/{i}.html','w').write(f'<section id="{i}">\n<p class="topic">{topic}</p>\n<h2>{ti}</h2>\n{body}\n<p class="source">{src}</p>\n<p class="pg">{n}</p>\n</section>')
slide('displaced',1,'Displaced muons at the HLT, where the design stands, 17 December 2026','Requiring L1 standalone, we find 66% of muons displaced up to 50 cm.',body,'Found within ΔR 1.0. L1 SA is L1 standalone. The release starts from L1 tracker muons. Segments within 12.5 ns. MinBias at PU200. Open and full diamonds are ours with and without L1. Release, L1 SA and tracker track not checked yet. CMSSW_20_1_0_pre5.')

# slide 2, pT on the same muons
Z=np.load(H+'/../../../studies/io-match/2026-12-17-displaced-track/out/gun.npz')['R']; h=(Z[:,0]>10)&(Z[:,4]>0)&((Z[:,12]>0)|(Z[:,13]>0)); Z=Z[h]; q=Z[:,0]; et=abs(Z[:,1]); D=[('New, standalone pT','#c79bb5',Z[:,4]/q,'-'),('New, tracker track when found','#7a1f5c',np.where(Z[:,5]>0,Z[:,5],Z[:,4])/q,'-'),('Offline','#444444',np.where(Z[:,13]>0,Z[:,13],Z[:,12])/q,'--')]; sp=lambda v:100*np.diff(np.percentile(v,[16,84]))[0]/2
fig,ax=plt.subplots(figsize=(16.8,5.25)); fig.subplots_adjust(left=.07,right=.47,top=.9,bottom=.155); E=np.r_[np.arange(0,2.501,.1),2.6]; top=0
for l,c,v,ls in D: H_=np.histogram(np.where(v>=2.5,2.55,v),E)[0]; assert H_.sum()==len(v); top=max(top,H_.max()); ax.stairs(H_,E,color=c,lw=3.2,ls=ls,label=l)
ax.set_xlim(0,2.6); ax.set_ylim(0,top*1.5); ax.axvline(2.5,ymax=.45,color='#999'); ax.set_xticks([0,.5,1,1.5,2,2.5]); ax.set_xticklabels(['0','0.5','1','1.5','2','> 2.5']); ax.set_xlabel('pT over true pT'); ax.set_ylabel('muons per 0.1'); ax.legend(frameon=False,loc='upper right',fontsize=19,borderaxespad=0); ax.set_title('Displaced muon gun, no pileup, true pT > 10 GeV, |η| < 2.4',pad=8,fontsize=20)
X=[.5,.605,.69,.785,.875,.96]; y=.83; fig.text(.875,y+.12,'pT spread',ha='center',va='center',fontsize=20,fontweight='bold')
for x,t,c in zip(X,['region','N','has a\ntrack','standalone','track if\nfound','offline'],['#000','#000','#7a1f5c','#a0688a','#7a1f5c','#444']): fig.text(x,y-.02,t,ha='left' if x==X[0] else 'center',va='center',fontsize=20,fontweight='bold',color=c)
for i,(nm,lo,hi) in enumerate((('barrel',0,.83),('overlap',.83,1.24),('endcap',1.24,9),('all',0,9))):
    g=(et>=lo)&(et<hi)
    for x,t in zip(X,[nm,str(g.sum()),f'{100*(Z[g,5]>0).mean():.0f}%']+[f'{sp(v[g]):.0f}%' for _,_,v,_ in D]): fig.text(x,y-.19-i*.13,t,ha='left' if x==X[0] else 'center',va='center',fontsize=20)
    print(nm,g.sum(),(Z[g,5]>0).sum(),[round(sp(v[g]),1) for _,_,v,_ in D])
save(fig,'track.png')
slide('track',2,'Displaced muons at the HLT, the tracker track','Adding tracker tracks cuts our pT spread from 36% to 21%, close to offline.','<img src="assets/track.png" style="width:1680px;display:block;margin:14px 0 8px">'+txt('','We search for tracker hits from our standalone muon inwards, with the displaced tracking of the offline release.')+txt('','The 45% of our muons with a track have a spread of '+f'{sp(Z[Z[:,5]>0,5]/q[Z[:,5]>0]):.0f}%'+'. In the barrel only 17% get one, '+f'{100*(Z[et<.83,13]>0).mean():.0f}%'+' for offline, and we do not know why.')+txt('','In MinBias with L1 standalone, 1 event of 5500 has a muon above 20 GeV, with or without the tracker track.')+txt('','This gun has no pileup. With pileup the search can pick up a wrong track, which is not tested yet.'),'Same muons for the three, found by ours with L1 standalone and by offline without L1. pT spread is half of the 16 to 84% range of pT over true pT. The barrel ends at |η| 0.83, the endcap starts at 1.24. The release HLT finds 4 of 4326 displaced muons. Not checked yet. CMSSW_20_1_0_pre5.')
json.dump({'title':'muhlt displaced design 2026-12-17-v3-draft','order':['displaced','track']},open(P+'deck.json','w'),indent=1)
