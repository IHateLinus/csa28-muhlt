#!/bin/bash
# Muon local reco timing, 15 Dec 2026 (A. Yagil go 12:05 PT "yes to the 2-4 jobs proposed").
# usage: bash run_timing.sh <tag> <maxEvents> <file1> [file2 ...]   (one 1-thread job; outputs in out/<tag>/)
set -u
TAG=$1; N=$2; shift 2
H=/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-muon-localreco
O=$H/out/$TAG; mkdir -p $O
IN=$(printf 'file:%s,' "$@"); IN=${IN%,}
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd $O
echo "$(date) host $(hostname) cpu: $(grep -m1 'model name' /proc/cpuinfo) load: $(cat /proc/loadavg)"
echo "inputs: $*"
/usr/bin/time -v cmsRun $H/code/time_muon_localreco_cfg.py inputFiles=$IN maxEvents=$N jsonOut=$O/timing.json
echo "$(date) RUN END rc=$? load: $(cat /proc/loadavg)"
