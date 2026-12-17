from guns import *
for s in('GUN1','GUN2'):
    t,M=muons(s); ev=ntuple(s)['ev']; o=objects(s,ev); H=t['evt']%2==1
    for c in(.5,1.0):
        F={m:np.nan_to_num(match(t,o[m],len(ev),c)['hi'])>20 for m in 'ABD'}
        for a,b in((5,10),(10,20),(20,30),(30,100)):
            w=H&(t['pt']>=a)&(t['pt']<b); print(s,c,a,b,w.sum(),{m:int(F[m][w].sum()) for m in 'ABD'},*['%s-%s %+d+-%.1f'%(x,y,F[x][w].sum()-F[y][w].sum(),np.sqrt((F[x]^F[y])[w].sum())) for x,y in('BA','DA','DB')])
