#!/bin/bash
# runs fwd_tracks.py on the 7 study B directories, side M, at most 3 at a time, 1 thread each
cd /ceph/users/yagil/hltmenu/demo-dev/CMSSW_20_1_0_pre5/src && source /cvmfs/cms.cern.ch/cmsset_default.sh >/dev/null && eval $(scram runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
D=~/csa28/exchange/muhlt/studies/menu/2026-12-23-pf-iso
ls -d /ceph/users/yagil/muhlt/studyB-5744401/*_* | xargs -P 3 -I{} sh -c 'b=$(basename {}); nice -n 19 python3 '$D'/code/fwd_tracks.py {} '$D'/out/fwd/${b}.json > '$D'/logs/fwd_${b}.log 2>&1; echo "$b rc=$?"'
echo "$(date) ALL END"
