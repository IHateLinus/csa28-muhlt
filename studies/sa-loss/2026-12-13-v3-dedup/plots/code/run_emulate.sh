#!/bin/bash
# gmt-dedup plots: run the cleaner emulation and tolerance scan for one sample. usage: run_emulate.sh <sample> <dedup tag> <ntuples...>
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5-gmtbypass/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
SD=$HOME/csa28/exchange/muhlt/studies/sa-loss/2026-12-13-v3-dedup
s=$1; t=$2; shift 2
cd $SD/plots && date && nice -n 19 python3 code/emulate_clean.py $s $SD $t csv/emul-$s "$@"; echo "END rc=$?"; date
