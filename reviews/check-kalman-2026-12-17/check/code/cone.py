from guns import *
for s in('GUN1','GUN2'):
    t,M=muons(s); ev=ntuple(s)['ev']; o=objects(s,ev); H=t['evt']%2==1
    for c in(.5,.7,1.0,1.5):
        for nm,w in(('all',H),('pT>10',H&(t['pt']>10)),('pT 20-100',H&(t['pt']>=20)),('pT>10 dxy20-50',H&(t['pt']>10)&(t['dxy']>=20)),('>2 dxy20-50',H&(t['dxy']>=20))):
            F={m:match(t,o[m],len(ev),c) for m in 'ABD'}
            print(s,'cone',c,nm,w.sum(),'found',{m:int((F[m]['n'][w]>0).sum()) for m in 'ABD'},'>20',{m:int((F[m]['hi'][w]>20).sum()) for m in 'ABD'})
    dp=(o['A']['i'])
    # candidate minus muon position, nearest within 1.0
    F=match(t,o['A'],len(ev),1.0)
    for lo,hi in((2,5),(5,10),(10,20),(20,30),(30,100)):
        x=F['dr'][H&(t['pt']>=lo)&(t['pt']<hi)]; x=x[~np.isnan(x)]; print('  dR A, pT',lo,hi,'50/90/99%',np.percentile(x,[50,90,99]).round(3)) if len(x) else None
    for lo,hi in((0,5),(5,20),(20,50)):
        x=F['dr'][H&(t['dxy']>=lo)&(t['dxy']<hi)&(t['pt']>20)]; x=x[~np.isnan(x)]; print('  dR A, pT>20 dxy',lo,hi,np.percentile(x,[50,90,99]).round(3)) if len(x) else None
