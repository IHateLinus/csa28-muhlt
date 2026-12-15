# Claim 2: ntuple l1tkfix_* == l1t::TrackerMuon "l1tTkMuonsGmtFix"::L1TEST object by object.
# Control: ntuple l1tk_* vs released collections l1tTkMuonsGmt (HLT and L1TEST).
import math, uproot, numpy as np
import ROOT
ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable()
from DataFormats.FWLite import Events, Handle
EDM="/ceph/users/yagil/muhlt/l1test/out/SingleMuPt100-f1-100.root"
NT="/ceph/users/yagil/muhlt/probe-v13-pilot/v13-smu100-02de6b58-n100_numEvent100.root"
F=["pt","eta","phi","q","z0","d0","qual","nst"]
def obj(m): return [m.phPt(),m.phEta(),m.phPhi(),m.phCharge(),m.phZ0(),m.phD0(),m.hwQual(),m.numberOfStations()]
labels=[("l1tTkMuonsGmtFix","","L1TEST"),("l1tTkMuonsGmt","","L1TEST"),("l1tTkMuonsGmt","","HLT")]
edm={l:{} for l in labels}
hs={l:Handle("std::vector<l1t::io_v1::TrackerMuon>") for l in labels}
ev=Events(EDM); nedm=0
for e in ev:
    nedm+=1; a=e.eventAuxiliary(); key=(a.run(),a.luminosityBlock(),a.event())
    for l in labels:
        e.getByLabel(l,hs[l]); edm[l][key]=[obj(m) for m in hs[l].product()] if hs[l].isValid() else None
print(f"EDM events={nedm}")
t=uproot.open(NT)["probe/t"]
ids=list(zip(t["run"].array(library='np').tolist(),t["lumi"].array(library='np').tolist(),t["evt"].array(library='np').tolist()))
def cmp(prefix,l):
    nt={f:t[prefix+f].array(library='np') for f in F}
    tyfloat={f:t[prefix+f].typename for f in F}
    common=[k for k in ids if k in edm[l]]
    print(f"=== ntuple {prefix}* vs EDM {l}: ntuple events={len(ids)} EDM events={len(edm[l])} common={len(common)}")
    nobj=0; nlenbad=0; eqc={f:0 for f in F}; maxd={f:0.0 for f in F}; eqf32={f:0 for f in F}; ex=[]
    for k in common:
        i=ids.index(k); E=edm[l][k]
        if E is None: print(" invalid handle", k); continue
        n=len(nt["pt"][i])
        if n!=len(E): nlenbad+=1; ex.append((k,n,len(E))); continue
        for j in range(n):
            nobj+=1
            for fi,f in enumerate(F):
                v=nt[f][i][j]; r=E[j][fi]
                if float(v)==float(r): eqc[f]+=1
                if np.float32(v)==np.float32(r): eqf32[f]+=1
                d=abs(float(v)-float(r)); maxd[f]=max(maxd[f],d) if not math.isnan(d) else float('nan')
    print(f" events with different object count={nlenbad} {ex[:5]}")
    print(f" objects compared={nobj}")
    for f in F: print(f"  {f:5s} ({tyfloat[f]}): equal as double={eqc[f]}/{nobj}  equal after float32 cast={eqf32[f]}/{nobj}  max|diff|={maxd[f]:.3g}")
    tot=sum(len(E) for k,E in edm[l].items() if E is not None); totnt=sum(len(x) for x in nt["pt"])
    print(f" total objects EDM={tot} ntuple={totnt}")
    # first event with objects, raw print
    for k in common:
        i=ids.index(k)
        if len(edm[l][k])>0:
            print(f" example {k}: EDM {edm[l][k][0]}  ntuple {[nt[f][i][0] for f in F]}"); break
cmp("l1tkfix_",("l1tTkMuonsGmtFix","","L1TEST"))
cmp("l1tk_",("l1tTkMuonsGmt","","HLT"))
cmp("l1tk_",("l1tTkMuonsGmt","","L1TEST"))
cmp("l1tkfix_",("l1tTkMuonsGmt","","HLT"))
