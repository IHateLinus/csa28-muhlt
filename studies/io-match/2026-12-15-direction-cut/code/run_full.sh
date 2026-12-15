#!/bin/bash
# wait for the v14 production to end, then run the direction cut on all good files (1 thread)
cd /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-direction-cut
O=/ceph/users/yagil/muhlt/probe-v14-prod-v1
until grep -q 'PRODUCTION END' $O.runner.log; do sleep 30; done
grep 'PRODUCTION END\|WARNING' $O.runner.log
awk '{n=split($2,p,"/"); print $1, p[n-1]"/"p[n]}' ../2026-12-15-overall-eff-coord2/out/run-20261215-0853/file_list.txt | while read l r; do grep -q 'RUN END rc=0' $O/${r%.root}.log && echo "$l $O/$r"; done > out/full-list.txt
wc -l out/full-list.txt
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/v14/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh); cd - >/dev/null
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 code/dir_scan.py out/full out/full-list.txt; echo "DIRCUT END rc=$?"
