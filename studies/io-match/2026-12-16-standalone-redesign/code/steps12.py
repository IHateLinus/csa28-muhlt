"""Steps 1 and 2. NOT CHECKED. usage: steps12.py <dir> <half> <reference setup> <setup> ...   All segments and pT > 3, then the free segments (name_f1) and pT > 3, 5, 10. Paired against the reference."""
from ana import *
d,half,ref=sys.argv[1:4]; S=sys.argv[3:]; B,Z,M=[load(d,s) for s in('BsToMuMu','ZMM','MinBias')]; R=M['real']; print(half,'events',B['n'],Z['n'],M['n'])
if 'c|base_old2' in B or 'c|base' in B:
    ex={'even':(2827,157,46,18,569),'odd':(2869,133,52,12,613)}[half]; rb=list(csv.DictReader(open(H+'/../../2026-12-16-standalone-chi2/out/barrel20.csv'))); k=0
    for nm,form,pt,e in(('base','all',3,ex[:2]),('base_old2','free',5,ex[2:4])):
        if 'c|'+nm not in B: continue
        c=cand(B,nm,pt); F=hit(B['mu'],c,.2); x=cand(M,nm,pt); fk=~hit(x,R,.2)
        if form=='free': F&=~hit(B['mu'],B['trk'][B['trk'][:,6]>=2],.05)
        for g in range(-1,3):
            r=[r for r in rb if r['half']==half and r['segments']==form and r['region']==(RG[g] if g>=0 else 'all') and r['sample']=='BsToMuMu'][0]; a=lambda e:(reg(e)==g)|(g<0); v=(int(F[a(B['mu'][:,1])].sum()),int(fk[a(x[:,1])].sum())); assert v==(int(r['found barrel 20']),int(r['fakes barrel 20'])),(nm,g,v,r); k+=2
    print('equal to barrel20.csv:',k,'numbers')
print('segments of true muons with a time, inside +-12.5 ns, true without time, all usable segments, without time, kept:',[(s,C['tseg'].tolist()) for s,C in(('BsToMuMu',B),('ZMM',Z),('MinBias',M))])
def table(sf,pt,tracks):
    print(f'\n{half}, {"free segments, new claim rule" if sf else "all segments"}, pT > {pt}'+(', muons added to the tracks' if tracks else '')); print('setup | muons all (b/o/e) | gained, lost | error | ZMM | real | fakes all (b/o/e) | fake diff +- err | fakes near muon of other crossing | candidates')
    k0=None
    for s in S:
        if 'c|'+s+sf not in B: continue
        F=[]
        for C in(B,Z): h=hit(C['mu'],cand(C,s+sf,pt),.2); F.append(h&~hit(C['mu'],C['trk'][C['trk'][:,5]>0],.05) if tracks else h)
        x=cand(M,s+sf,pt); fk=~hit(x,R,.2); oth=fk&hit(x,M['other'],.2); r=reg(B['mu'][:,1]); rf=reg(x[:,1]); k0=(F[0],x[fk,0]) if k0 is None else k0; g,l=(F[0]&~k0[0]).sum(),(k0[0]&~F[0]).sum()
        print(s,f'{F[0].sum()} ('+'/'.join(str((F[0]&(r==q)).sum()) for q in range(3))+')',f'{g}, {l}','%+d +- %.1f'%(g-l,np.sqrt(g+l)),F[1].sum(),(~fk).sum(),f'{fk.sum()} ('+'/'.join(str((fk&(rf==q)).sum()) for q in range(3))+')','%+d +- %.1f'%(fk.sum()-len(k0[1]),err(M,x[fk,0],k0[1])),oth.sum(),len(x),sep=' | ')
table('',3,False); table('',5,False); [table('_f1',p,True) for p in(3,5,10)]
