"""v5 draft, 19 Dec 2026, from v4 with the last two grey numbers checked blind (reviews/check-grey2-2026-12-19) and the displaced kpt > 3 cut on slide 4 (A. Yagil 19 Dec 12:33 PT, "yes, run the blind check of the last two grey numbers"). v4 was from v3 with the fresh reader fixes B to K A. Yagil agreed 19 Dec 12:19 PT ("yes, make v4"). v3 was from v2 with the fixes A. Yagil agreed 19 Dec 12:02 PT ("3. OK"). Five slides, the whole muon design. ID, isolation, impact parameter from studies/id/2026-12-18-bdt-ttbar/out and studies/iso/2026-12-19-iso-cut-0.25/out. Prompt numbers from studies/io-match/2026-12-17-prompt-no-l1/out (bypt.csv, nol1.csv). Displaced muons. pT from studies/io-match/2026-12-17-displaced-track/out/gun.npz. Numbers from studies/io-match/2026-12-17-offline-with-inout/out/compare.csv and release.csv of this folder. usage: build.py, then render.py <firefox profile>"""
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
_g=np.load(H+'/../../../studies/io-match/2026-12-17-displaced-track/out/gun.npz')['R']; _d=(_g[:,4]>3); L1SA=np.array([(_d&(_g[:,2]>=lo)&(_g[:,2]<hi)).sum() for lo,hi in((0,5),(5,20),(20,50),(0,50))])   # Kalman pT > 3, as the blind check
V=[('Release\nHLT','#2a78d6','o',su(Q,'release')),('New, with\nL1 standalone','#7a1f5c','d',L1SA),('New,\nno L1','#7a1f5c','D',su(F,'ours all')),('Offline,\nno L1','#444444','s',su(F,'off all'))]
fig,ax=plt.subplots(figsize=(16.8,3.75)); fig.subplots_adjust(left=.075,right=.44,top=.88,bottom=.2)
for j,(l,c,m,v) in enumerate(V): e=v/n; ax.errorbar(np.arange(4)+(j-1.5)*.17,100*e,yerr=100*np.sqrt(e*(1-e)/n),fmt=m,color=c,mfc='white' if m=='d' else c,mew=2.6,ms=11,lw=2.6)
ax.set_xticks(range(4)); ax.set_xticklabels(['0-5','5-20','20-50','all']); ax.legend([plt.Line2D([],[],ls='',marker=m,color=c,mfc='white' if m=='d' else c,mew=2.6,ms=11) for l,c,m,v in V],[l.replace(chr(10),' ') for l,c,m,v in V],loc='lower left',bbox_to_anchor=(0,.12),ncol=2,frameon=False,fontsize=18,handletextpad=.05,columnspacing=.4); ax.set_xlim(-.5,3.5); ax.axvline(2.5,color='#999'); ax.set_ylim(-4,106); ax.grid(axis='y',color='#e4e4e4'); ax.set_axisbelow(True); ax.set_xlabel('distance to the beam line dxy [cm]',labelpad=2); ax.set_ylabel('found [%]'); ax.set_title('Displaced muon gun, no pileup, pT > 3 GeV, |η| < 2.4',pad=8)
X=[.462,.578,.665,.77,.865,.945]; y=.8
for x,t,c in zip(X,['dxy','N']+[v[0] for v in V],['#000','#000']+[v[1] for v in V]): fig.text(x,y,t,ha='left' if x==X[0] else 'center',va='center',fontsize=18,fontweight='bold',color=c)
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
DISP=[(['Segments left over'],['not matched to','any HLT track']),(['Two standalone fits'],['1. to the beam line, 2 stations','2. on segments left by 1,','any direction, 3 stations']),(['L1 standalone muon'],['within ΔR 0.6, then an HLT','Kalman fit for pT,','no beam spot']),(['Displaced muon'],['tracker track when found,','dropped within ΔR 0.3 of','a muon with a track'])]
X1=[(0,330),(370,430),(840,430),(1310,370)]
svg='<svg width="1680" height="150" viewBox="-3 -3 1686 150" font-family="Arial, Helvetica, sans-serif"><defs><marker id="a" markerWidth="9" markerHeight="8" refX="8" refY="4" orient="auto"><path d="M0,0 L9,4 L0,8 z"/></marker></defs>'
for q,(t,u) in enumerate(DISP): x,w=X1[q]; svg+=box(x,0,w,140,t,u,O1)+(ar(x+w,70,X1[q+1][0]-4,70) if q<3 else '')
svg+='</svg>'
txt=lambda b,t:f'<p style="margin:0 0 2px;font-size:26px;line-height:36px"><b>{b}</b> {t}</p>'
body=svg+'<img src="assets/found.png" style="width:1680px;display:block;margin:0 0 2px">'+txt('','In 5500 MinBias events, both halves, 1 has a displaced muon above 20 GeV with the L1 standalone muon, 24 without L1.')+txt('','A tracker track is found for 41% of our muons, 45% above 10 GeV. It improves the pT, next slide.')+txt('','Muon ID and isolation of displaced muons come last.')
def slide(i,n,topic,ti,body,src): open(f'{P}slides/{i}.html','w').write(f'<section id="{i}">\n<p class="topic">{topic}</p>\n<h2>{ti}</h2>\n{body}\n<p class="source">{src}</p>\n<p class="pg">{n}</p>\n</section>')
slide('displaced',3,'Displaced muons at the HLT','Requiring L1 standalone, we find 66% of muons displaced up to 50 cm.',body,'Found within ΔR 1.0 of the true muon. The release starts from L1 tracker muons. Segments within 12.5 ns. MinBias at PU200. Checked by a blind recompute. CMSSW_20_1_0_pre5.')

# slide 2, pT on the same muons
Z=np.load(H+'/../../../studies/io-match/2026-12-17-displaced-track/out/gun.npz')['R']; h=(Z[:,0]>10)&(Z[:,4]>3)&((Z[:,12]>0)|(Z[:,13]>0)); Z=Z[h]; q=Z[:,0]; et=abs(Z[:,1]); D=[('New, standalone pT','#c79bb5',Z[:,4]/q,'-'),('New, tracker track when found','#7a1f5c',np.where(Z[:,5]>0,Z[:,5],Z[:,4])/q,'-'),('Offline','#444444',np.where(Z[:,13]>0,Z[:,13],Z[:,12])/q,'--')]; sp=lambda v:100*np.diff(np.percentile(v,[16,84]))[0]/2
REG={}; fig,ax=plt.subplots(figsize=(16.8,5.25)); fig.subplots_adjust(left=.07,right=.47,top=.9,bottom=.155); E=np.r_[np.arange(0,2.501,.1),2.6]; top=0
for l,c,v,ls in D: H_=np.histogram(np.where(v>=2.5,2.55,v),E)[0]; assert H_.sum()==len(v); top=max(top,H_.max()); ax.stairs(H_,E,color=c,lw=3.2,ls=ls,label=l)
ax.set_xlim(0,2.6); ax.set_ylim(0,top*1.5); ax.axvline(2.5,ymax=.45,color='#999'); ax.set_xticks([0,.5,1,1.5,2,2.5]); ax.set_xticklabels(['0','0.5','1','1.5','2','> 2.5']); ax.set_xlabel('pT over true pT'); ax.set_ylabel('muons per 0.1'); ax.legend(frameon=False,loc='upper right',fontsize=19,borderaxespad=0); ax.set_title('Displaced muon gun, no pileup, true pT > 10 GeV, |η| < 2.4',pad=8,fontsize=20)
X=[.5,.605,.69,.785,.875,.96]; y=.83; fig.text(.875,y+.12,'pT spread',ha='center',va='center',fontsize=20,fontweight='bold')
for x,t,c in zip(X,['region','N','has a\ntrack','standalone','track if\nfound','offline'],['#000','#000','#7a1f5c','#a0688a','#7a1f5c','#444444']): fig.text(x,y-.02,t,ha='left' if x==X[0] else 'center',va='center',fontsize=20,fontweight='bold',color=c)
for i,(nm,lo,hi) in enumerate((('barrel',0,.83),('overlap',.83,1.24),('endcap',1.24,9),('all',0,9))):
    g=(et>=lo)&(et<hi)
    for j_,(x,t) in enumerate(zip(X,[nm,str(g.sum()),f'{100*(Z[g,5]>0).mean():.0f}%']+[f'{sp(v[g]):.0f}%' for _,_,v,_ in D])): fig.text(x,y-.19-i*.13,t,ha='left' if x==X[0] else 'center',va='center',fontsize=20,color='#000')
    print(nm,g.sum(),(Z[g,5]>0).sum(),[round(sp(v[g]),1) for _,_,v,_ in D]); REG[nm]=[sp(v[g]) for _,_,v,_ in D]
save(fig,'track.png')
slide('track',4,'Displaced muons at the HLT, the tracker track','Tracker tracks cut our pT spread to 21%, close to offline overall.','<img src="assets/track.png" style="width:1680px;display:block;margin:14px 0 8px">'+txt('','By region we are worse than offline in the barrel and the overlap, and better in the endcap.')+txt('','We search for tracker hits from our standalone muon inwards, with the displaced tracking of the offline release.')+txt('','Track if found is the track pT when a track is found, else the standalone pT. In the barrel only 17% get a track.')+txt('','This gun has no pileup. With pileup the search can pick up a wrong track, which is not tested yet.'),'Same muons for the three, found by ours with L1 standalone and by offline without L1. pT spread is half of the 16 to 84% range of pT over true pT. The barrel ends at |η| 0.83, the endcap starts at 1.24. The release HLT finds 4 of 4326 displaced muons. All checked by a blind recompute. CMSSW_20_1_0_pre5.')

# slide 1, the design
ST=ROWS=[('#fdece4',[(['L1 tracker muon'],['above 2 GeV']),(['HLT track'],['above 3 GeV,','within ΔR 0.025']),(['Muon segments'],['1 station in barrel and overlap,','2 stations in the endcap']),(['Prompt muon'],['track pT'])]),
('#fdece4',[(['L1 standalone'],['muon system only']),(['Standalone fit'],['with the beam spot, on segments','not on a muon of row 1']),(['HLT track'],['same direction,','compatible pT']),(['Prompt muon'],['track pT, a standalone','without a track is not used'])]),
('#fdece4',[(['No L1'],['for PF, MET, b tagging,','and the 2nd muon of a pair']),(['HLT track'],['above 3 GeV']),(['Muon segments'],['2 stations everywhere']),(['Prompt muon'],['track pT'])]),
('#f3e6ef',DISP)]
svg='<svg width="1680" height="604" viewBox="-3 -3 1686 604" font-family="Arial, Helvetica, sans-serif"><defs><marker id="a" markerWidth="9" markerHeight="8" refX="8" refY="4" orient="auto"><path d="M0,0 L9,4 L0,8 z"/></marker></defs>'
for r,(c,B) in enumerate(ROWS):
    y=r*148
    hh=140 if r==3 else 122
    for q,(t,u) in enumerate(B): x,w=X1[q]; svg+=box(x,y,w,hh,t,u,c)+(ar(x+w,y+hh//2,X1[q+1][0]-4,y+hh//2) if q<3 else '')
svg+='</svg>'
slide('design',1,'Muons at the HLT, design as it is, 19 December 2026','One muon design serves prompt muons, other users and displaced muons.',svg+'<div style="height:8px"></div>'+txt('','Tracks need χ²/ndof below 2.04, except above 200 GeV. A muon found twice is counted once.')+txt('','A muon with an HLT track wins over a displaced muon within ΔR 0.3 of it.')+txt('','Prompt muons have an ID and an isolation, slide 5. GEM, timing, and ID and isolation of displaced muons come later.'),'ΔR is taken between the two objects named in each box. Segments count within 12.5 ns of the crossing. L1 emulator with the barrel bug fixed, for the release HLT too. CMSSW_20_1_0_pre5.')
# slide 2, prompt numbers
W_=H+'/../../../studies/io-match/2026-12-17-prompt-no-l1/out/'; Y={(r['sample'],r['pT']):r for r in csv.DictReader(open(W_+'bypt.csv')) if r['half']=='odd'}; U={(r['sample'],r['what']):r for r in csv.DictReader(open(W_+'nol1.csv')) if r['half']=='odd'}
RB={(r['sample'],r['pT']):r for r in csv.DictReader(open(H+'/../../../studies/io-match/2026-12-17-combined/out/ruleb.csv'))}
for kk in RB: Y[kk]={**Y[kk],**{c:RB[kk][c] for c in('L1_muons','with_no_L1','L1_muons_release_L1','with_no_L1_release_L1')}}
for s_,w_ in(('BsToMuMu','muons found'),('ZMM','muons found'),('MinBias','fakes')): U[s_,w_]={**U[s_,w_],**{c:RB[s_,'all'][c] for c in('L1_muons','with_no_L1','L1_muons_release_L1','with_no_L1_release_L1')}}
PB=['3-4','4-5','5-10','10-1e+09','all']; C=[('release','Release HLT','Release\nHLT','#2a78d6','o'),('L1_muons','New L1 only','New\nL1 only','#eb6834','s'),('with_no_L1','New all','New\nall','#7a1f5c','D'),('with_no_L1_release_L1','New all, L1 > 3.5','New all,\nL1 > 3.5','#2e8b57','^')]
fig,ax=plt.subplots(1,2,figsize=(16.8,7.5)); fig.subplots_adjust(left=.075,right=.985,top=.86,bottom=.575,wspace=.19)
for j,(k,l,sh,c,m) in enumerate(C):
    n_=np.array([int(Y['BsToMuMu',b]['N']) for b in PB]); e=np.array([int(Y['BsToMuMu',b][k]) for b in PB])/n_; ax[0].errorbar(np.arange(5)+(j-1.5)*.18,100*e,yerr=100*np.sqrt(e*(1-e)/n_),fmt=m,color=c,ms=10,lw=2.6,label=l)
    M_=int(Y['MinBias','all']['N']); u=np.array([int(Y['MinBias',b][k]) for b in PB]); x=np.arange(5)+(j-1.5)*.2; ax[1].bar(x,100*u/M_,.19,color=c); ax[1].errorbar(x,100*u/M_,yerr=100*np.sqrt(u)/M_,fmt='none',ecolor='#222',lw=2)
for a in ax: a.set_xticks(range(5)); a.set_xticklabels(['3-4','4-5','5-10','>10','all']); a.set_xlim(-.55,4.55); a.axvline(3.5,color='#999'); a.grid(axis='y',color='#e4e4e4'); a.set_axisbelow(True)
ax[0].set_ylim(0,106); ax[0].set_ylabel('found [%]'); ax[0].set_xlabel('true muon pT [GeV], >10 is the overflow',labelpad=2); ax[1].set_ylabel('fakes per event [%]'); ax[1].set_xlabel('HLT muon pT [GeV], >10 is the overflow',labelpad=2); ax[0].set_title('BsToMuMu, PU200, pT > 3, |η| < 2.4',pad=8); ax[1].set_title('Fakes per MinBias event, PU200',pad=8)
def table(x0,x1,head,rows):
    X=[x0]+list(np.linspace(x0+.17,x1-.045,5)); y=.435; dy=.0445
    for i,(t,c) in enumerate(zip(head,['#000','#000']+[q[3] for q in C])): fig.text(X[i],y,t,ha='left' if i==0 else 'center',va='center',fontsize=18,fontweight='bold',color=c)
    for r,(lab,q,d,chk) in enumerate(rows):
        n_=int(q['N'])
        for i,t in enumerate([lab,str(n_)]+[f"{100*int(q[k[0]])/n_:.{d}f}%" for k in C]): fig.text(X[i],y-(r+1.4)*dy,t,ha='left' if i==0 else 'center',va='center',fontsize=18,color='#000' if i<2 or chk[i-2] else GREY)
T_=['3-4 GeV','4-5 GeV','5-10 GeV','>10 GeV']
# checked by a blind recompute (DESIGN.md, 17 Dec 16:35 PT and 07:29 PT): the release column in every row except Z pairs, the New totals of muons and fakes. Not checked: New bins, New pairs, Z pairs, the release L1 column.
GREY='#9a9a9a'; BIN=(1,1,1,1); TOT=(1,1,1,1)   # all checked, reviews/check-grey-2026-12-19 (19 Dec 12:24 PT)
table(.0,.5,['Found','N']+[q[2] for q in C],[(t,Y['BsToMuMu',b],1,BIN if b!='all' else TOT) for t,b in zip(T_+['BsToMuMu muons'],PB)]+[('Z muons',Y['ZMM','all'],1,TOT),('BsToMuMu pairs',U['BsToMuMu','pairs'],1,BIN),('Z pairs',U['ZMM','pairs'],1,(1,1,1,1))])
table(.515,1.0,['Fakes','N']+[q[2] for q in C],[(t,Y['MinBias',b],1,BIN if b!='all' else TOT) for t,b in zip(T_+['all fakes'],PB)])
fig.text(.515,.435-6.6*.0445,'All numbers checked by a blind recompute.',fontsize=19,color='#000',va='center')
fig.legend(*ax[0].get_legend_handles_labels(),loc='upper center',ncol=4,frameon=False,bbox_to_anchor=(.5,1.01),handletextpad=.2,columnspacing=1.2); save(fig,'prompt.png')
pc=lambda s,w,k:f"{100*int(U[s,w][k])/int(U[s,w]['N']):.1f}%"; pc0=lambda s,w,k:float(pc(s,w,k)[:-1]); k='with_no_L1_release_L1'
slide('prompt',2,'Prompt muons at the HLT, all numbers',f"Same event L1 as the release, {pc0('BsToMuMu','muons found',k):.0f}% of muons against {pc0('BsToMuMu','muons found','release'):.0f}%, half the fakes.",'<img src="assets/prompt.png" style="width:1680px;margin-top:-24px">',"The release needs an L1 tracker muon above 3.5 GeV in the event. New all, L1 > 3.5 asks the same of ours. The other New columns ask for one above 2 GeV. A fake has no simulated muon above 2 GeV within ΔR 0.05, pileup muons count as real. No ID or isolation applied. Pairs have opposite charge, dz below 0.71 cm and L1 on at least one muon. CMSSW_20_1_0_pre5.")
# slide 5, ID, isolation, impact parameter of prompt muons
S_=H+'/../../../studies/'; WP={r['method']+'|'+r['threshold set at']:r for r in csv.DictReader(open(S_+'id/2026-12-18-bdt-ttbar/out/working_points.csv'))}
DX={r['quantity']+'|'+r['cut']+'|'+r['pT (GeV)']:r for r in csv.DictReader(open(S_+'id/2026-12-18-bdt-ttbar/out/dxy_eff.csv'))}; IS={r['class']:r for r in csv.DictReader(open(S_+'iso/2026-12-19-iso-cut-0.25/out/iso_0.25_odd.csv'))}
RW=[('W and Z samples','prompt W/Z','W/Z sample muons'),('ttbar, W','TTbar W','ttbar W muons'),('Upsilon','prompt Upsilon',None),('ttbar, b to μ X','TTbar b to mu X','ttbar b to mu X'),('ttbar, c to μ X','TTbar c to mu X','ttbar c to mu X'),
    ('ttbar, fakes','TTbar fakes','ttbar fakes'),('MinBias, fakes','MinBias fakes','MinBias fakes'),('ttbar, pileup muons','TTbar pileup muons','ttbar pileup muons'),('MinBias, pileup muons','MinBias pileup muons','MinBias pileup muons')]
kn=lambda c:tuple(int(x) for x in c.split(' = ')[0].split('/')); pct=lambda c:f'{100*kn(c)[0]/kn(c)[1]:.1f}%'
tr=''
for lab,ic,iso in RW:
    a=WP['BDT selected|W/Z 98%'][ic]; b=WP['chi2/ndof < 2.04 cut|cut'][ic]; d=DX["|dxy|/error' (beam width added)|< 3|all"][ic]; n=kn(a)[1]; assert kn(b)[1]==n==kn(d)[1]
    if iso: assert int(IS[iso]['N'])==n,(lab,IS[iso]['N'],n)
    ti=f"{100*int(IS[iso]['pass'])/n:.1f}%" if iso else 'not run'
    tr+=f'<tr><td>{lab}</td><td class="num">{n}</td><td class="num">{pct(a)}</td><td class="num">{pct(b)}</td><td class="num">{ti}</td><td class="num">{pct(d)}</td></tr>'
tab='<table class="small" style="margin-top:6px"><tr><th>Muons, odd events,<br>each cut alone</th><th class="num">N</th><th class="num">ID BDT, keeps<br>98% of W/Z</th><th class="num">track χ²/ndof<br>below 2.04</th><th class="num">isolation<br>below 0.25</th><th class="num">|dxy| below 3 errors,<br>beam width added</th></tr>'+tr+'</table>'
slide('idiso',5,'Prompt muons at the HLT, ID, isolation and impact parameter','The ID removes fakes. Isolation and the impact parameter remove b and c muons.',tab+'<div style="height:10px"></div>'+txt('','The ID keeps 91 to 93% of b and c muons, about as many as the 91% of Upsilon muons, which are prompt.')+txt('','How much isolation and impact parameter remove together is not measured yet.'),'PU200. Candidates are all HLT tracks above 3 GeV, |η| < 2.4, with segments in 1 station (2 in the endcap), no L1 and before the χ² cut. A fake has no simulated muon on its hits. BDT trained on even events. Isolation is the track pT sum in ΔR 0.3, tracks above 0.8 GeV within 0.05 cm in z, over the muon pT. A pileup muon is a track whose hits come from a muon of a pileup event. All checked by a blind recompute. CMSSW_20_1_0_pre5.')
json.dump({'title':'muhlt design 2026-12-19-v4-draft','order':['design','prompt','displaced','track','idiso']},open(P+'deck.json','w'),indent=1)
