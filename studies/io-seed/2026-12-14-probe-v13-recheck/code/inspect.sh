#!/bin/bash
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /ceph/users/yagil/muhlt/v13/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
edmDumpEventContent /ceph/users/yagil/muhlt/l1test/out/SingleMuPt100-f1-100.root
edmProvDump /ceph/users/yagil/muhlt/l1test/out/SingleMuPt100-f1-100.root 2>&1 | grep -iE "Processing History|^ *[A-Z0-9_]+ '" | head -20
python3 - <<'PY'
import uproot
for f in ["/ceph/users/yagil/muhlt/probe-v13-pilot/v13-smu100-02de6b58-n100_numEvent100.root","/ceph/users/yagil/muhlt/probe-v13-pilot/v12-smu100-02de6b58-n100_numEvent100.root"]:
    t=uproot.open(f)["probe/t"]; print(f, t.num_entries, len(t.keys()))
    print(sorted(t.keys()))
    for k in t.keys():
        if k.startswith("l1t") or k in ("run","lumi","event","evt","ls"): print(k, t[k].typename)
PY
