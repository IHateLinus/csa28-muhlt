"""Pull test, other readings, repeats in MinBias, thresholds at equal feed-up."""
from load import *
from guns import *
import csv, sys
np.set_printoptions(suppress=True,linewidth=170,precision=4)
W=csv.writer(open(OUT+'pull.csv','w',newline='')); W.writerow('sample,half,tp_pt,region,tail_cut,n,corr,corr_err,slope_B_on_A,slope_err,varB_over_varA,ratio_err,lambda,lambda_err,width_B,width_B_with_lambda_from_other_half'.split(','))
def lam(a,b): d=a-b; return -np.cov(b,d)[0,1]/d.var()
for s in('GUN1','GUN2'):
    t,M=muons(s); ok=(M['A']['n']>0)&(M['B']['n']>0)
    ra=M['A']['k']*t['q']*t['pt']-1; rb=M['B']['k']*t['q']*t['pt']-1; rd=M['D']['k']*t['q']*t['pt']-1
    for half in(1,0):
        for p,q in PT:
            for r in range(4):
                w0=ok&(t['pt']>=p)&(t['pt']<q)&((t['reg']==r)|(r==0))
                for cut in(1,2):
                    w=w0&(t['evt']%2==half)&(abs(ra)<cut)&(abs(rb)<cut); o=w0&(t['evt']%2!=half)&(abs(ra)<cut)&(abs(rb)<cut)
                    a,b=ra[w],rb[w]; n=len(a)
                    if n<30: continue
                    def st(a,b): v=np.cov(a,b); return np.array([v[0,1]/np.sqrt(v[0,0]*v[1,1]),v[0,1]/v[0,0],v[1,1]/v[0,0],lam(a,b)])
                    v=st(a,b); g=np.random.default_rng(2); e=np.std([st(a[i],b[i]) for i in(g.integers(0,n,n) for _ in range(300))],axis=0)
                    l=lam(ra[o],rb[o]); z=b+l*(a-b); hw=lambda x:(lambda u:(u[2]-u[0])/2)(q3(x))
                    W.writerow([s,'odd' if half else 'even','all>2' if q>1e8 else '%d-%d'%(p,q),REG[r],cut,n]+[round(x,3) for y in zip(v,e) for x in y]+[round(hw(b),4),round(hw(z),4)])
    print('==',s,'rows of B residual in bins of A residual, all muons pT>10, odd')
    w=ok&(t['pt']>10)&(t['evt']%2==1)
    ed=[-9,-1,-.6,-.3,-.1,.1,.3,.6,1,9]
    for lo,hi in zip(ed[:-1],ed[1:]):
        x=w&(ra>=lo)&(ra<hi); x2=x&(M['D']['n']>0); print('A resid %.1f..%.1f n %d med A %.3f med B %.3f med D %.3f  err B %.3f'%(lo,hi,x.sum(),np.median(ra[x]),np.median(rb[x]),np.median(rd[x2]),1.25*np.diff(q3(rb[x])[[0,2]])[0]/2/np.sqrt(x.sum())))
    D3=dict(ra=ra,rb=rb)
    if s=='GUN1':
        print('signed dxy test: k-k_true vs signed dxy, odd, |tp_pt|>5'); dk={m:M[m]['k']-t['q']/t['pt'] for m in 'ABD'}
        for r in range(4):
            w=ok&(M['D']['n']>0)&(t['pt']>5)&(t['evt']%2==1)&((t['reg']==r)|(r==0)); sd=t['sd'][w]
            out=[]
            for m in 'ABD':
                y=dk[m][w]; c=abs(y)<.06; f=lambda i:np.polyfit(sd[c][i],y[c][i],1)[0]; n=c.sum(); g=np.random.default_rng(3)
                out.append('%s slope %.2f +- %.2f e-4/cm'%(m,1e4*f(np.arange(n)),1e4*np.std([f(g.integers(0,n,n)) for _ in range(200)])))
            print(REG[r],w.sum(),'; '.join(out)); 
            for m in 'ABD': print('   ',m,'median dk x1e3 in sd bins -50,-20,-5,0,5,20,50:',[round(1e3*np.median(dk[m][w][(sd>=a)&(sd<b)]),2) for a,b in zip([-50,-20,-5,0,5,20],[-20,-5,0,5,20,50])])
    # readings
    H=t['evt']%2==1; print('readings',s,'odd, found / >20:')
    for m in 'ABD':
        F=M[m]; print(' ',m,'several objects',(F['n'][H]>1).sum(),'| >20 highest',(F['hi'][H]>20).sum(),'nearest',(F['near'][H]>20).sum(),'| dr median,99%',np.nanpercentile(F['dr'][H],[50,99]))
    o=objects(s,ntuple(s)['ev'])
    for cone in(.2,.3):
        print('  cone',cone,{m:((q:=match(t,o[m],len(ntuple(s)['ev']),cone))['n'][H]>0).sum() for m in 'ABD'},{m:(match(t,o[m],len(ntuple(s)['ev']),cone)['hi'][H]>20).sum() for m in 'ABD'})
    # equal feed-up: cut chosen on even so that muons with true pT 5-15 pass as often as A at 20
    lowm=(t['pt']>=5)&(t['pt']<15); hi={m:np.nan_to_num(M[m]['hi']) for m in 'ABD'}
    k=((hi['A']>20)&lowm&~H).sum(); cut={m:np.sort(hi[m][lowm&~H])[::-1][k]for m in 'ABD'}; print('equal feed-up cuts (even)',cut)
    for nm,w in(('true 5-15',lowm),('true 20-30',(t['pt']>=20)&(t['pt']<30)),('true 30-100',t['pt']>=30)):
        z={m:(hi[m]>cut[m])&w&H for m in 'ABD'}; print('  ',nm,(w&H).sum(),{m:z[m].sum() for m in z},*['%s-%s %+d+-%.1f'%(x,y,z[x].sum()-z[y].sum(),np.sqrt((z[x]^z[y]).sum())) for x,y in('BA','DA','DB')])
    bad=o['D']; T=np.load(IN+'stored_tracks_%s.npz'%s.lower())['T']; T=T[T[:,2]==2]; print('D nhits==0',(T[:,8]==0).sum(),'their pT pct',np.percentile(T[T[:,8]==0][:,3],[16,50,84]) if (T[:,8]==0).any() else '', 'pT>1000',(T[:,3]>1000).sum())
    z=T[:,8]>0; od={k:v[z] for k,v in o['D'].items()}; F=match(t,od,len(ntuple(s)['ev'])); print('D without nhits 0: found',(F['n'][H]>0).sum(),'>20',(F['hi'][H]>20).sum())
    nb=(M['A']['n']>0)&(M['B']['n']==0); print('found by A, no B:',(nb&H).sum(),'odd')
    for m in 'AB':
        x=M[m]['k']*t['q']*t['pt']; f=M[m]['n']>0; print(m,'share |x-1|>1 odd',round(np.mean(abs(x[f&H]-1)>1),4))
