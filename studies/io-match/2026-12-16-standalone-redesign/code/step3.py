"""Step 3: tracks alone and tracks plus standalone. NOT CHECKED. usage: step3.py <dir> <half> <standalone setup prefix> ...
Track found 0.05, standalone 0.2, the track comes first, the standalone adds a muon only if the tracks of that row do not find it. Fake rules as in ana.py. Tracks always pT > 3, the threshold is on the standalone.
rule  station = 1 station barrel and overlap, 2 endcap. two = 2 stations everywhere. Claiming follows the same rule (forms free1, free2). Claim by tracks that also match the L1 = freeL, extra.
form  no L1 = no L1 condition. trigger = track matched to the fixed L1 (0.025) and standalone matched to it (0.2), L1 above 2 GeV.
class of a muon the tracks do not find: no track = no global track above 3 GeV within 0.05. no segment near = track, no segment in its path (geometry and 50 cm). segment fails = segments in its path, none passes the cuts, with and without an own segment among them.
 1 station = endcap (or two-station rule) with one station only. L1 = station rule met, no L1 match within 0.025."""
from ana import *
d,half=sys.argv[1:3]; SET=sys.argv[3:]; B,Z,M=[load(d,s) for s in('BsToMuMu','ZMM','MinBias')]; R=M['real']; ev0={}; CL=['no global track','no segment near','segments near, none own','own segment fails a cut','one station only','not matched to L1']; PT=[(3,4),(4,5),(5,10),(10,1e9)]
f1=open(OUT+f'step3_{half}.csv','w'); w=csv.writer(f1); hd='half,rule,form,standalone,pT cut,region,Bs muons,tracks,added,lost against first,ZMM tracks,ZMM added,track fakes,fakes added,error,added at true 3-4,4-5,5-10,>10'.split(','); w.writerow(hd); f2=open(OUT+f'classes_{half}.csv','w'); w2=csv.writer(f2); h2=['half','rule','form','standalone','pT cut','region','what']+CL+['sum']; w2.writerow(h2)
def tracks(C,rule,trig):
    t=C['trk']; k=(t[:,5]>0) if rule=='station' else (t[:,4]>=2); k=k&(t[:,3]>3); return t[k&(t[:,7]>0)] if trig else t[k]
def sa(C,nm,pt,trig): x=cand(C,nm,pt); return x[hit(x,C['l1'],.2)] if trig else x
def cls(mu,rule,trig):
    has,ns,anyp,same=mu[:,4]>0,mu[:,5],mu[:,8],mu[:,9]; ok=(mu[:,6]>0) if rule=='station' else ns>=2
    return np.select([~has,ok,ns>=1,anyp==0,same==0],[0,5,4,1,2],3)
print(half,'| rule | form | standalone | pT cut | region | muons | tracks | added (chance, phi +90 deg) | ZMM tracks, added | track fakes | fakes added | candidates within 0.2 of a kept track: MinBias, Bs | added by true pT 3-4 4-5 5-10 >10')
anch={'even':{'station':(2950,180)},'odd':{'station':(2981,167)}}[half]
for rule,form in(('station','free1'),('two','free2'),('station, claim needs L1','freeL')):
    for trig in(False,True):
        if form=='freeL' and not trig: continue
        ru=rule.split(',')[0]; t=tracks(B,ru,trig); F=hit(B['mu'],t,.05); tz=tracks(Z,ru,trig); FZ=hit(Z['mu'],tz,.05); tm=tracks(M,ru,trig); ft=~hit(tm,R,.05); r=reg(B['mu'][:,1]); rt=reg(tm[:,1]); pm=B['mu'][:,3]; ty='trigger' if trig else 'no L1'
        if form=='free1' and trig: assert (F.sum(),ft.sum())==anch['station'],(F.sum(),ft.sum()); print('tracks alone equal to 2026-12-16-z-table',F.sum(),ft.sum())
        for s in SET:
            for pt in(3,5,10):
                if 'c|'+s+'_'+form not in B: continue
                x=sa(B,s+'_'+form,pt,trig); A=hit(B['mu'],x,.2)&~F; rot=B['mu'].copy(); rot[:,2]=(rot[:,2]+np.pi/2+np.pi)%(2*np.pi)-np.pi; ch=(hit(rot,x,.2)&~F).sum(); AZ=hit(Z['mu'],sa(Z,s+'_'+form,pt,trig),.2)&~FZ; y=sa(M,s+'_'+form,pt,trig); fy=~hit(y,R,.2); ry=reg(y[:,1]); K=(ru,form,trig,pt); A0=ev0.setdefault(K,A)
                for g in range(-1,3):
                    h=(r==g)|(g<0); q=(ry==g)|(g<0); qt=(rt==g)|(g<0); rz=(reg(Z['mu'][:,1])==g)|(g<0); pb=[int((A&h&(pm>=a)&(pm<b)).sum()) for a,b in PT]; e=err(M,y[fy&q,0],np.zeros(0)); row=[half,rule,ty,s,pt,RG[g] if g>=0 else 'all',h.sum(),(F&h).sum(),(A&h).sum(),(A0&~A&h).sum(),(FZ&rz).sum(),(AZ&rz).sum(),(ft&qt).sum(),(fy&q).sum(),'%.1f'%e,*pb]; w.writerow(row)
                    if g<0 or s==SET[-1]: print(rule,ty,s,pt,row[5],h.sum(),(F&h).sum(),f'+{(A&h).sum()}'+(f' ({ch})' if g<0 else ''),f'{(FZ&rz).sum()} +{(AZ&rz).sum()}',(ft&qt).sum(),f'+{(fy&q).sum()} +- {e:.1f}',f'{hit(y,tm,.2).sum()} of {len(y)}, {hit(x,t,.2).sum()} of {len(x)}' if g<0 else '',*pb,sep=' | ')
                    c=cls(B['mu'],ru,trig)
                    for nm,k in(('added',A),('missed by both',~F&~A)): w2.writerow([half,rule,ty,s,pt,row[5],nm]+[int((k&h&(c==v)).sum()) for v in range(6)]+[int((k&h).sum())])
print('\nrule | form | standalone | pT cut | region | what | '+' | '.join(CL)+' | sum')
f1.close(); f2.close()
for L in csv.reader(open(OUT+f'classes_{half}.csv')):
    if L[3]==SET[-1] and L[4] in('3','5'): print(*L[1:],sep=' | ')
# of the muons missed by both with the last setup, station rule, no L1 and trigger, pT > 5 and > 3: what the simulation says of their own segments
for trig in(False,True):
    F=hit(B['mu'],tracks(B,'station',trig),.05)
    for pt in(3,5): A=hit(B['mu'],sa(B,SET[-1]+'_free1',pt,trig),.2)&~F; k=~F&~A; print('trigger' if trig else 'no L1','pT >',pt,'missed by both',k.sum(),'| with no own segment linked, 1 station, 2 or more:',[int((k&(B['mu'][:,10]==0)).sum()),int((k&(B['mu'][:,10]==1)).sum()),int((k&(B['mu'][:,10]>1)).sum())],'| true pT 3-4 4-5 5-10 >10',[int((k&(B['mu'][:,3]>=a)&(B['mu'][:,3]<b)).sum()) for a,b in PT])
# quality of the standalone pT, all segments
for s in SET:
    if 'c|'+s+'_all' not in B: continue
    x=cand(B,s+'_all',3); i,dd=nearest(B['mu'][:,:3],x[:,:3]); k=dd<.2
    for g in range(3): h=k&(reg(B['mu'][:,1])==g); v=B['mu'][h,3]/x[i[h],3]; a,b,c=np.percentile(v,[16,50,84]); print('pT quality, all segments',s,RG[g],h.sum(),'true/reco: median %.3f, half width %.3f, off by more than 50%% %.1f%%'%(b,(c-a)/2,100*(np.abs(v-1)>.5).mean()))
print('END ok')
