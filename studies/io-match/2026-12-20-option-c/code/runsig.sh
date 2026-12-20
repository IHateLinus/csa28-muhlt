#!/bin/bash
# Tracker track search for the BsToMuMu and ZMM displaced candidates of sigev.py, as runmb.sh of 2026-12-17-displaced-track. 2 threads each.
# usage: runsig.sh   (runs the 8 lists in parallel, 16 threads, then waits)
source /cvmfs/cms.cern.ch/cmsset_default.sh; D=/ceph/users/yagil/muhlt/kfseg-v1; C=~/csa28/exchange/muhlt/studies/io-match/2026-12-17-displaced-track/code; cd $D/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=; O=/ceph/users/yagil/muhlt/displaced-track-v1/sig
for s in BsToMuMu ZMM; do for i in 0 1 2 3; do
  ( nice -n 19 cmsRun $C/disptrk_cfg.py $O/$s$i.txt $O/$s$i 2 $O/$s$i-ev.txt $(cat $O/$s$i-files.txt) > $O/$s$i.log 2>&1; rc=$?; echo "$(date +%H:%M:%S) $s$i rc=$rc tracks $(wc -l < $O/$s$i-tracks.txt)" ) &
done; done
wait; echo "$(date +%H:%M:%S) all done"
