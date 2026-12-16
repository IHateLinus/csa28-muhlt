"""Pilot check: the job with the L1 as released (fix0) against the stored l3_* of the ntuple, and the pilot fix1 against the production npz.
Also: l1tk_* against l1tkfix_* by region over all ntuples (is the L1 change confined to the barrel?)."""
import numpy as np, uproot, glob, os
P='/ceph/users/yagil/muhlt/release-fixed-l1-v1/'; NT='/ceph/users/yagil/muhlt/probe-v14-prod-v1/'
def srt(x): return x[np.lexsort(x.T[::-1])] if len(x) else x
for f in sorted(glob.glob(P+'pilot/fix0/*/*.npz')):
    ds=f.split('/')[-2]; base=os.path.basename(f)[:-4]; z=np.load(f)
    a=uproot.open(NT+ds+'/'+base+'.root')['probe/t'].arrays(['run','lumi','evt','l3_pt','l3_eta','l3_phi','l1tkfix_pt','l1tkfix_eta','l1tkfix_phi'],library='np')
    odd=np.where(a['evt'].astype(np.int64)%2==1)[0]; ev=np.stack([a[x][odd].astype(np.int64) for x in('run','lumi','evt')],1)
    print(ds,base,'events npz',len(z['ev']),'odd ntuple',len(odd),'same list',z['ev'].shape==ev.shape and bool((z['ev']==ev).all()))
    nn=0;nz=0;bad=0;mx=0.;exact=0
    for j,ie in enumerate(odd):
        n=np.stack([a['l3_'+x][ie].astype(float) for x in('pt','eta','phi')],1); r=z['l3'][z['l3'][:,0]==j][:,1:]
        nn+=len(n); nz+=len(r)
        if len(n)!=len(r): bad+=1; continue
        if len(n):
            d=np.abs(srt(n)-srt(r)).max(); mx=max(mx,d); bad+= d>1e-5; exact+= d==0
    print('   fix0 L3 muons: ntuple',nn,'job',nz,'events that differ',bad,'max abs diff in events with equal count',mx)
    z1=np.load(f.replace('fix0','fix1')); zp=np.load(P+'prod/'+ds+'/'+base+'.npz')
    print('   pilot fix1 equals production npz:',all(z1[k].shape==zp[k].shape and bool((z1[k]==zp[k]).all()) for k in('ev','l3','fix')),'L3 muons fix1',len(z1['l3']),'fix0',len(z['l3']))
    print('   fix0 job fix array equals fix1 job fix array:',z['fix'].shape==z1['fix'].shape and bool((z['fix']==z1['fix']).all()))
# l1tk vs l1tkfix by region, odd events, pt>2
def reg(eta): a=np.abs(eta); return np.where(a<0.83,0,np.where(a<1.24,1,2))
def dphi(a,b): return (a-b+np.pi)%(2*np.pi)-np.pi
for ds in ['RelValBsToMuMu_14TeV','RelValZMM_14','RelValMinBias_14TeV']:
    c=np.zeros((3,4),int)  # region: n released, n fixed, released with identical fixed, fixed with identical released
    for f in sorted(glob.glob(NT+ds+'/*.root')):
        a=uproot.open(f)['probe/t'].arrays(['evt','l1tk_pt','l1tk_eta','l1tk_phi','l1tkfix_pt','l1tkfix_eta','l1tkfix_phi'],library='np')
        for ie in np.where(a['evt'].astype(np.int64)%2==1)[0]:
            r=np.stack([a['l1tk_'+x][ie] for x in('pt','eta','phi')],1); x=np.stack([a['l1tkfix_'+x][ie] for x in('pt','eta','phi')],1)
            r=r[r[:,0]>2]; x=x[x[:,0]>2]; rs=set(map(tuple,r.tolist())); xs=set(map(tuple,x.tolist()))
            for i in range(3):
                c[i,0]+=(reg(r[:,1])==i).sum(); c[i,1]+=(reg(x[:,1])==i).sum()
                c[i,2]+=sum(tuple(t) in xs for t in r[reg(r[:,1])==i].tolist()); c[i,3]+=sum(tuple(t) in rs for t in x[reg(x[:,1])==i].tolist())
    for i,n in enumerate(['barrel','overlap','endcap']): print(ds,n,'L1 tracker muons pt>2: released',c[i,0],'fixed',c[i,1],'released also in fixed (identical)',c[i,2],'fixed also in released',c[i,3])
