"""One slide, displaced muons. Numbers from studies/io-match/2026-12-17-offline-with-inout/out/compare.csv and release.csv of this folder. usage: build.py, then render.py <firefox profile>"""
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
B5=[(['Segments'],['not used by','prompt muons, 12.5 ns']),(['Standalone, step 1'],['pointing to the','beam line, 2 stations']),(['Standalone, step 2'],['on the rest, any','direction, 3 stations']),(['L1 standalone'],['muon within ΔR 0.6']),(['Kalman fit'],['pT without','the beam spot'])]
for q,(t,u) in enumerate(B5): svg+=box(q*346,5,296,150,t,u,O1)+(ar(q*346+296,80,q*346+343,80) if q<4 else '')
svg+='</svg>'
txt=lambda b,t:f'<p style="margin:0 0 2px;font-size:26px;line-height:36px"><b>{b}</b> {t}</p>'
body=svg+'<img src="assets/found.png" style="width:1680px;display:block;margin:0 0 2px">'+txt('','MinBias events with a muon above 20 GeV drop from 1.3% to 0.4% with three stations, and to 0.02% with the L1 muon.')+txt('','Our pT spread is 40%, offline has 22%. Offline also finds a tracker track for a quarter of these muons.')+txt('','The most we can get with L1 standalone is 68%, 85% in the barrel and 55% in the endcap.')+txt('','The tracker track, muon ID and isolation are still open.')
def slide(i,n,topic,ti,body,src): open(f'{P}slides/{i}.html','w').write(f'<section id="{i}">\n<p class="topic">{topic}</p>\n<h2>{ti}</h2>\n{body}\n<p class="source">{src}</p>\n<p class="pg">{n}</p>\n</section>')
slide('displaced',1,'Displaced muons at the HLT, where the design stands, 17 December 2026','With an L1 standalone muon we find 66% of displaced muons.',body,'Found within ΔR 1.0. L1 SA is L1 standalone. The release starts from L1 tracker muons. pT spread is half of the 16 to 84% range over true pT, above 10 GeV. MinBias, 5500 events at PU200. Release and L1 SA not checked yet. CMSSW_20_1_0_pre5.')
json.dump({'title':'muhlt displaced design 2026-12-17-v2-draft','order':['displaced']},open(P+'deck.json','w'),indent=1)
