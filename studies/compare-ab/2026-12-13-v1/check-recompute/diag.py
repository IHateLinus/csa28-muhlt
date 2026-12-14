# Diagnostic: for barrel denominator muons, nearest l3 object in dR, deta, dphi; and SA list sizes
import numpy as np, uproot, glob
for s in ["singlemupt100","zmm"]:
    dr=[];de=[];dp=[];nl3=[];nsa=0;nsb=0;nev=0
    for f in sorted(glob.glob(f"/ceph/users/yagil/muhlt/probe-v10/{s}-pre5-pu200-d128-*/probe.root")):
        a=uproot.open(f)["probe/t"].arrays(["tp_pt","tp_eta","tp_phi","tp_vx","tp_vy","l3_eta","l3_phi","l1sa_kind","l1sb_kind"],library="np")
        for i in range(len(a["tp_pt"])):
            nev+=1; nsa+=int((a["l1sa_kind"][i]==0).sum()); nsb+=int((a["l1sb_kind"][i]==0).sum())
            le=a["l3_eta"][i]; lp=a["l3_phi"][i]
            for t in range(len(a["tp_pt"][i])):
                e=a["tp_eta"][i][t]
                if not (np.hypot(a["tp_vx"][i][t],a["tp_vy"][i][t])<1 and a["tp_pt"][i][t]>2 and abs(e)<0.83): continue
                nl3.append(len(le))
                if len(le)==0: continue
                dpp=(lp-a["tp_phi"][i][t]+np.pi)%(2*np.pi)-np.pi; dee=le-e; d=np.hypot(dee,dpp); k=np.argmin(d)
                dr.append(d[k]); de.append(dee[k]); dp.append(dpp[k])
    dr=np.array(dr)
    print(s,"events",nev,"prompt SA list1",nsa,"list2",nsb)
    print(" barrel den",len(nl3),"with >=1 l3 in event",sum(1 for x in nl3 if x>0))
    print(" nearest dR quantiles 10/25/50/75/90:",np.round(np.quantile(dr,[.1,.25,.5,.75,.9]),4))
    print(" fraction nearest dR<0.05",np.mean(dr<0.05),"<0.1",np.mean(dr<0.1),"<0.3",np.mean(dr<0.3))
    m=(dr>0.05)&(dr<0.3); print(" for 0.05<dR<0.3: median |deta|",np.median(np.abs(np.array(de)[m])),"median |dphi|",np.median(np.abs(np.array(dp)[m])))
