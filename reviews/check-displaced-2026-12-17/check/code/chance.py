"""MinBias: how often is an object called real by chance (true muons of the next event)."""
import sys; sys.argv=['x','main','']
exec(open('/ceph/users/yagil/muhlt/blind-2026-12-17-displaced/check/code/tables.py').read().split("if __name__")[0])
D=load('MinBias'); n=D['n']; tru=np.r_[D['tp'][D['tp'][:,1]>2][:,[0,1,2,3,4]],D['pumu'][:,[0,1,2,3,4]]]; sh=tru.copy(); sh[:,0]=(sh[:,0]+1)%n
print('true muons per event',len(tru)/n,'within |eta|<2.4',(np.abs(tru[:,2])<2.4).sum()/n)
for me in ('B2_first','B2_second','B3_first','B3_second','S0','S1','S2'):
    O=D[me]; O=O[O[:,1]>3]; q=O[:,[0,2,3]]; print(me,'objects pt>3',len(O),'real',int(near(q,tru,n,.5)[:,0].sum()),'real with the next event',int(near(q,sh,n,.5)[:,0].sum()))
