"""load stage 1 output, build the muon lists per event"""
import numpy as np,glob
W='/ceph/users/yagil/muhlt/blind-2026-12-17-timecut-pairs/'
SAMP=['BsToMuMu','ZMM','MinBias']; RN=['barrel','overlap','endcap','all']
def region(eta): return np.digitize(np.abs(eta),[0.83,1.24])
def dR(e1,p1,e2,p2):
    d=np.abs(np.subtract.outer(p1,p2))%(2*np.pi); d=np.minimum(d,2*np.pi-d)
    return np.hypot(np.subtract.outer(e1,e2),d)
def load(sample,ver='fast',l1cut=0.025):
    """list of event dicts. muon list = array columns pt eta phi q dz l1 (0/1) trackindex"""
    M=np.load(W+f'inputs/stored_muons_{sample}.npz')['M']; A={}
    for r in M: A.setdefault((int(r[0]),int(r[1]),int(r[2])),[]).append(r[3:8])
    ev=[]
    for f in sorted(glob.glob(W+f'check/work/{ver}/{sample}_*.npz')):
        d=np.load(f); d={k:d[k] for k in d.files if k!='seg'}; o={p:np.r_[0,np.cumsum(d['n_'+p])] for p in('trk','l1tkfix','tp','pumu')}
        for i in range(len(d['evt'])):
            s={p:slice(o[p][i],o[p][i+1]) for p in o}
            e={'key':(int(d['run'][i]),int(d['lumi'][i]),int(d['evt'][i])),'file':f}; e['odd']=e['key'][2]%2==1
            t=np.stack([d[k][s['trk']] for k in('trk_pt','trk_eta','trk_phi','trk_q','trk_dz')],1)
            l=d['l1tkfix_pt'][s['l1tkfix']]>2
            le,lp=d['l1tkfix_eta'][s['l1tkfix']][l],d['l1tkfix_phi'][s['l1tkfix']][l]
            l1=(dR(t[:,1],t[:,2],le,lp)<l1cut).any(1) if len(le) else np.zeros(len(t),bool)
            ns=d['st'][:,s['trk']].sum(2); e['st']=d['st'][:,s['trk']]
            t=np.column_stack([t,l1,np.arange(len(t))]); need=np.array([1,1,2])[region(t[:,1])]
            for w,nm in ((0,''),(1,'W')):
                U=ns[w]>=need; V=ns[w]>=2
                for k,x in (('M1',U&l1),('M2',(U&l1)|V),('M3',U),('M4',V)): e[k+nm]=t[x]
            a=np.array(A.get(e['key'],np.zeros((0,5)))); a=a[a[:,0]>3]
            e['A']=np.column_stack([a,np.ones(len(a)),np.arange(len(a))])
            e['nA']=len(A.get(e['key'],[])); e['trk']=t
            g=lambda p,ks:np.stack([d[k][s[p]] for k in ks],1)
            e['tp']=g('tp',('tp_pt','tp_eta','tp_phi','tp_q','tp_vx','tp_vy'))
            e['pu']=g('pumu',('pumu_pt','pumu_eta','pumu_phi','pumu_bx','pumu_r')); ev.append(e)
    return ev,A
def truemu(e):
    t=e['tp']; return t[(t[:,0]>3)&(np.abs(t[:,1])<2.4)&(np.hypot(t[:,4],t[:,5])<1)]
