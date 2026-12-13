# Truth muons (prompt, pT>2) in endcap/overlap and whether a prompt L1 SA muon is within dR<0.1 of the truth mean sim-hit position at CSC station 2 (or 1).
import uproot, numpy as np, awkward as ak, sys
P='/ceph/users/yagil/muhlt/probe-v7/'
files={'f1':P+'singlemupt10-pre5-pu200-d128-f1/probe_numEvent100.root','f2to5':P+'singlemupt10-pre5-pu200-d128-f2to5/probe_numEvent400.root'}
def dphi(a,b): return (a-b+np.pi)%(2*np.pi)-np.pi
rows=[]
for tag,fn in files.items():
    t=uproot.open(fn)['probe/t']
    a=t.arrays(['run','lumi','evt']+[k for k in t.keys() if k.startswith('tp_') or k.startswith('l1sa_')],library='ak')
    for i in range(len(a)):
        e=a[i]
        for j in range(len(e.tp_pt)):
            pt=e.tp_pt[j]; eta=e.tp_eta[j]
            if not (np.hypot(e.tp_vx[j],e.tp_vy[j])<1 and pt>2 and abs(e.tp_motherId[j])>=0): continue
            ae=abs(eta)
            reg='endcap' if 1.24<=ae<2.4 else ('overlap' if 0.83<=ae<1.24 else None)
            if reg is None: continue
            r=dict(file=tag,run=int(e.run),lumi=int(e.lumi),evt=int(e.evt),itp=j,reg=reg,pt=float(pt),eta=float(eta),phi=float(e.tp_phi[j]),q=int(e.tp_q[j]),
                   c1eta=float(e.tp_csc1_eta[j]),c1phi=float(e.tp_csc1_phi[j]),c2eta=float(e.tp_csc2_eta[j]),c2phi=float(e.tp_csc2_phi[j]),
                   d1eta=float(e.tp_dt1_eta[j]),d1phi=float(e.tp_dt1_phi[j]),d2eta=float(e.tp_dt2_eta[j]),d2phi=float(e.tp_dt2_phi[j]),
                   ncsc=int(e.tp_ncsc[j]),nstcsc=int(e.tp_nst_csc[j]),ndt=int(e.tp_ndt[j]),nrpc=int(e.tp_nrpc[j]),ngem=int(e.tp_ngem[j]))
            best=(9,None)
            for s in [2,1]:
                te,tph=(r['c2eta'],r['c2phi']) if s==2 else (r['c1eta'],r['c1phi'])
                if te<-900: continue
                for k in range(len(e.l1sa_pt)):
                    if e.l1sa_kind[k]!=0: continue
                    dr=np.hypot(e.l1sa_eta[k]-te,dphi(e.l1sa_phi[k],tph))
                    if dr<best[0]: best=(dr,k,s)
                break
            r['ref_st']=best[2] if best[1] is not None else (2 if r['c2eta']>-900 else (1 if r['c1eta']>-900 else 0))
            r['sa_dr']=float(best[0]) if best[1] is not None else 9.
            k=best[1]
            r['sa_pt']=float(e.l1sa_pt[k]) if k is not None else -1; r['sa_eta']=float(e.l1sa_eta[k]) if k is not None else -9
            r['sa_phi']=float(e.l1sa_phi[k]) if k is not None else -9; r['sa_tf']=int(e.l1sa_tf[k]) if k is not None else -1
            r['sa_qual']=int(e.l1sa_qual[k]) if k is not None else -1
            r['nsa_prompt']=int(np.sum(np.asarray(e.l1sa_kind)==0))
            rows.append(r)
import pandas as pd
df=pd.DataFrame(rows)
df.to_csv(sys.argv[1],index=False)
for tag in ['f1','f2to5']:
  for reg in ['endcap','overlap']:
    d=df[(df.file==tag)&(df.reg==reg)]
    c2=d[d.c2eta>-900]
    print(tag,reg,'n',len(d),'with csc2',len(c2),'unmatched(dR<0.1 at csc2)',int((c2.sa_dr>=0.1).sum()),'with any csc hits',int((d.ncsc>0).sum()))
