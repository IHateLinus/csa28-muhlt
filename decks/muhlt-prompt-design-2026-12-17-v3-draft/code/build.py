"""Two slides, the tentative design of the prompt muons. Numbers from studies/io-match/2026-12-17-sa-with-track/out/bybin_odd.csv. usage: build.py, then render.py <firefox profile>"""
import csv,os,json,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__)); P=H+'/../project/'; A=H+'/../assets/'; F={(r['sample'],r['region'],r['pT']):r for r in csv.DictReader(open(H+'/../../../studies/io-match/2026-12-17-sa-with-track/out/bybin_odd.csv'))}
MIN=17.5; plt.rcParams.update({'font.size':20,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#666','axes.titlesize':22,'axes.labelsize':21,'xtick.labelsize':20,'ytick.labelsize':20,'legend.fontsize':21})
def save(fig,name):
    L=[t for t in fig.findobj(matplotlib.text.Text) if t.get_text().strip() and t.get_visible()]; fig.canvas.draw(); R=fig.canvas.get_renderer(); W,Y=fig.canvas.get_width_height(); L=[(t.get_text(),t.get_fontsize(),t.get_window_extent(R)) for t in L]
    for i,(t,s,b) in enumerate(L):
        assert s>=MIN,(t,s); assert b.x0>=0 and b.y0>=0 and b.x1<=W+1 and b.y1<=Y+1,('cut',t)
        for u,_,c in L[i+1:]: assert not(b.x0<c.x1 and c.x0<b.x1 and b.y0+2<c.y1 and c.y0+2<b.y1),('overlap',t,u)
    fig.savefig(A+name,dpi=200); plt.close(fig)
PB=['3-4','4-5','5-10','10-1e+09','all']; TK=['3-4','4-5','5-10','>10','all']; C=[('release','Release HLT','Release\nHLT','#2a78d6','o',1),('same_start','New, L1 tracker > 3.5 GeV','New\nL1 > 3.5','#c4501f','s',0),('track_start','New, L1 tracker > 2 GeV','New\nL1 > 2','#eb6834','s',1),('both_starts','New, plus L1 standalone','New\n+ L1 SA','#7a1f5c','D',1)]
fig,ax=plt.subplots(1,2,figsize=(16.8,7.1)); fig.subplots_adjust(left=.075,right=.985,top=.84,bottom=.535,wspace=.19)
for j,(k,l,sh,c,m,full) in enumerate(C):
    n=np.array([int(F['BsToMuMu','all',b]['total']) for b in PB]); e=np.array([int(F['BsToMuMu','all',b][k]) for b in PB])/n; ax[0].errorbar(np.arange(5)+(j-1.5)*.18,100*e,yerr=100*np.sqrt(e*(1-e)/n),fmt=m,color=c,mfc=c if full else 'white',mew=2.6,ms=10,lw=2.6,label=l)
    N=int(F['MinBias','all','all']['total']); u=np.array([int(F['MinBias','all',b][k]) for b in PB]); x=np.arange(5)+(j-1.5)*.21; ax[1].bar(x,100*u/N,.19,color=c if full else 'white',edgecolor=c,lw=2.4); ax[1].errorbar(x,100*u/N,yerr=100*np.sqrt(u)/N,fmt='none',ecolor='#222',lw=2)
for a in ax: a.set_xticks(range(5)); a.set_xticklabels(TK); a.set_xlim(-.55,4.55); a.axvline(2.5,ls=':',color='#999'); a.axvline(3.5,ls='-',color='#999'); a.grid(axis='y',color='#e4e4e4'); a.set_axisbelow(True)
ax[0].set_ylim(0,106); ax[0].set_ylabel('found [%]'); ax[0].set_xlabel('true muon pT [GeV], >10 is the overflow',labelpad=2); ax[1].set_ylabel('fakes / events [%]'); ax[1].set_xlabel('HLT muon pT [GeV], >10 is the overflow',labelpad=2); ax[0].set_title('BsToMuMu, PU200, pT > 3, |η| < 2.4',pad=8); ax[1].set_title('Fakes per MinBias event, PU200',pad=8)
# tables, N in the first column and percentages of N in the others
def table(x0,x1,head,rows):
    X=[x0]+list(np.linspace(x0+.135,x1-.03,5)); y=.378; dy=.049
    for i,(t,c) in enumerate(zip(head,['#000','#000']+[q[3] for q in C])): fig.text(X[i],y,t,ha='left' if i==0 else 'center',va='center',fontsize=19,fontweight='bold',color=c)
    for r,(lab,smp,b) in enumerate(rows):
        q=F[smp,'all',b]; n=int(q['total'])
        for i,t in enumerate([lab,str(n)]+[f"{100*int(q[k[0]])/n:.1f}%" for k in C]): fig.text(X[i],y-(r+1.35)*dy,t,ha='left' if i==0 else 'center',va='center',fontsize=19)
T=['3-4 GeV','4-5 GeV','5-10 GeV','>10 GeV']
table(.02,.5,['Found','N']+[q[2] for q in C],[(t,'BsToMuMu',b) for t,b in zip(T+['BsToMuMu all'],PB)]+[('Z all','ZMM','all')])
table(.535,.995,['Fakes','N']+[q[2] for q in C],[(t,'MinBias',b) for t,b in zip(T+['all'],PB)])
fig.legend(*ax[0].get_legend_handles_labels(),loc='upper center',ncol=4,frameon=False,bbox_to_anchor=(.5,1.01),handletextpad=.2,columnspacing=1.2); save(fig,'found_fakes.png')
# slide 1, the diagram
def box(x,y,w,h,t,s=(),fill='#fff',c='#000'):
    o=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{c}" stroke-width="2.5"/>'; L=len(t)+len(s); y0=y+h/2-(len(t)*36+len(s)*32)/2+28
    for i,q in enumerate(t): o+=f'<text x="{x+w/2}" y="{y0+i*36}" font-size="30" font-weight="700" text-anchor="middle">{q}</text>'
    for i,q in enumerate(s): o+=f'<text x="{x+w/2}" y="{y0+len(t)*36+i*32-2}" font-size="26" text-anchor="middle">{q}</text>'
    return o
ar=lambda x1,y1,x2,y2:f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#000" stroke-width="3" marker-end="url(#a)"/>'
tx=lambda x,y,L,w=400:''.join(f'<text x="{x}" y="{y+i*34}" font-size="26" font-weight="{w}">{q}</text>' for i,q in enumerate(L))
O1,P1='#fdece4','#f3e6ef'
svg='<svg width="1680" height="700" viewBox="-3 -3 1686 706" font-family="Arial, Helvetica, sans-serif"><defs><marker id="a" markerWidth="9" markerHeight="8" refX="8" refY="4" orient="auto"><path d="M0,0 L9,4 L0,8 z"/></marker></defs>'
svg+=box(0,20,300,150,['L1 tracker muon'],['above 2 GeV'],O1)+ar(300,95,366,95)+box(370,20,370,150,['HLT track'],['above 3 GeV,','within ΔR 0.025 of it'],O1)+ar(740,95,806,95)+box(810,20,400,150,['Muon segments'],['1 station in barrel and overlap,','2 stations in the endcap'],O1)+ar(1210,95,1276,95)+box(1280,20,400,150,['Muon with track pT'],['pT spread 1%'],O1)
svg+=tx(0,212,['<tspan font-weight="700">Why L1 tracker muons.</tspan> The track gives the best pT. Alone they give us 80% of the BsToMuMu and 95% of the Z muons.'])
svg+=box(0,300,300,170,['L1 standalone','muon'],['muon system only'],P1)+ar(300,385,366,385)+box(370,300,370,170,['Standalone fit'],['with the beam spot, on the','segments not used above'],P1)+ar(740,385,806,385)+box(810,300,400,170,['Look for the HLT track'],['same direction,','compatible pT'],P1)+ar(1210,350,1276,335)+ar(1210,420,1276,437)+box(1280,290,400,90,['Found, track pT'],['pT spread 1%'],P1)+box(1280,392,400,90,['Not found, kept'],['pT spread 12%'],P1)
svg+=tx(0,532,['<tspan font-weight="700">Why add L1 standalone muons.</tspan> They bring 157 muons missed above. Of these, 131 have no L1 tracker muon.','<tspan font-weight="700">Why look for the track.</tspan> The HLT already has one for 147 of the 157, so no new tracking is needed. We find 140.','<tspan font-weight="700">Why keep the rest.</tspan> Dropping the other 17 would lose real muons. Only their pT is less precise.','<tspan font-weight="700">Still to settle.</tspan> Muon ID and isolation. The track fit χ² and the difference between the two pT values will be tested in the ID.']).replace('y="566"','y="572"').replace('y="600"','y="612"').replace('y="634"','y="652"')+'</svg>'
def slide(i,n,topic,ti,body,src): open(f'{P}slides/{i}.html','w').write(f'<section id="{i}">\n<p class="topic">{topic}</p>\n<h2>{ti}</h2>\n{body}\n<p class="source">{src}</p>\n<p class="pg">{n}</p>\n</section>')
slide('design',1,'Prompt muons at the HLT, tentative design, 17 December 2026','Prompt muons are built from L1 tracker muons and L1 standalone muons.',svg,'If a muon is still found twice, the track pT is kept. pT spread is the half width of measured over true pT. Segments count within 12.5 ns of the crossing. Counts are BsToMuMu and Z together, PU200, CMSSW_20_1_0_pre5, barrel L1 bug fixed. Numbers with L1 standalone muons not checked yet.')
g=lambda s,k:F[s,'all','all'][k]
slide('result',2,'Prompt muons at the HLT, bottom line, numbers with L1 standalone muons not checked yet','Adding L1 standalone muons gives 4% more muons and a fifth more fakes.','<img src="assets/found_fakes.png" style="width:1680px;margin-top:-18px">',"N is the true muons on the left and the events on the right. L1 > 3.5 means the event has an L1 tracker muon above 3.5 GeV, as the release requires. L1 > 2 takes every L1 tracker muon above 2 GeV. SA is standalone, added to L1 > 2. A fake has no true muon of the same crossing within ΔR 0.05, or 0.2 without a track.")
json.dump({'title':'muhlt prompt design 2026-12-17-v3-draft','order':['design','result']},open(P+'deck.json','w'),indent=1)
