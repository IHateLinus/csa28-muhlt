"""Extra slide checks from the ntuples: objects beyond |eta| 2.4, barrel muons below 4 GeV that reach two stations, L1 counts of slide 12."""
import glob, numpy as np, uproot
P='/ceph/users/yagil/muhlt/check-fixed-l1/perfile/'; NT='/ceph/users/yagil/muhlt/probe-v14-prod-v1/'
ob=np.vstack([np.load(f)['ob'] for f in sorted(glob.glob(P+'RelValMinBias_14TeV__*.npz'))])
for s,n in enumerate(['A1','A2','B0','B1','B2']):
    k=ob[:,1]==s; print(n,'MinBias objects',int(k.sum()),'with |eta|>2.4:',int((k&(np.abs(ob[:,3])>2.4)).sum()),'of them fakes',int((k&(np.abs(ob[:,3])>2.4)&(ob[:,5]==0)).sum()),'max |eta|',np.abs(ob[k,3]).max())
def dphi(a,b): return (a-b+np.pi)%(2*np.pi)-np.pi
def near(e1,p1,e2,p2,c):
    if len(e2)==0: return np.zeros(len(e1),bool)
    return (np.hypot(e1[:,None]-e2[None,:],dphi(p1[:,None],p2[None,:]))<c).any(1)
B=['evt','tp_pt','tp_eta','tp_phi','tp_vx','tp_vy','tp_nst_dt','tp_nst_csc','tp_nl1trk','l1tk_pt','l1tk_eta','l1tk_phi','l1tkfix_pt','l1tkfix_eta','l1tkfix_phi','l1tk_tp','l1tkfix_tp']
c={}
def add(k,v): c[k]=c.get(k,0)+int(v)
for f in sorted(glob.glob(NT+'RelValBsToMuMu_14TeV/*.root')):
    a=uproot.open(f)['probe/t'].arrays(B,library='np')
    for ie in range(len(a['evt'])):
        o='odd' if int(a['evt'][ie])%2==1 else 'even'; x={b:a[b][ie] for b in B}
        pr=np.hypot(x['tp_vx'],x['tp_vy'])<1; e=x['tp_eta'].astype(float); p=x['tp_phi'].astype(float); bar=np.abs(e)<0.83
        k=pr&bar&(x['tp_pt']>3)&(x['tp_pt']<4); add(('b34',o),k.sum()); add(('b34_2st',o),(k&(x['tp_nst_dt']+x['tp_nst_csc']>=2)).sum()); add(('b34_2dt',o),(k&(x['tp_nst_dt']>=2)).sum())
        for sel,tag in((pr&bar&(x['tp_pt']>2),'prompt'),(bar&(x['tp_pt']>2),'any vertex')):
            add(('n',tag,o),sel.sum())
            for L in('l1tk','l1tkfix'):
                for cut in(0.,2.):
                    g=x[L+'_pt']>cut
                    for dr in(0.05,0.1,0.2): add((L,tag,o,cut,dr),near(e[sel],p[sel],x[L+'_eta'][g].astype(float),x[L+'_phi'][g].astype(float),dr).sum())
                idx=np.where(sel)[0]; add((L,tag,o,'by tp index'),np.isin(idx,x[L+'_tp']).sum())
for k in sorted(c,key=str): print(k,c[k])
