#!/bin/bash
# usage: ./run.sh   (cmsenv python, CPU, about a minute)
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5-gmtbypass/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /home/users/yagil/csa28/exchange/muhlt/studies/sa-loss/2026-12-13-barrel-loss
nice -n 19 python3 barrel_loss.py SingleMuPt10 /home/users/yagil/csa28/exchange/muhlt/studies/sa-loss/2026-12-13-v2-bypass/tables/singlemu-500-v2.csv /ceph/users/yagil/muhlt/probe-v7/singlemupt10-pre5-pu200-d128-f1/probe_numEvent100.root /ceph/users/yagil/muhlt/probe-v7/singlemupt10-pre5-pu200-d128-f2to5/probe_numEvent400.root > out-singlemu.txt 2>&1
nice -n 19 python3 barrel_loss.py ZMM /home/users/yagil/csa28/exchange/muhlt/studies/sa-loss/2026-12-13-v2-bypass/tables/zmm-300-v2.csv /ceph/users/yagil/muhlt/probe-v7/zmm-pre5-pu200-d128-f1to3/probe_numEvent300.root > out-zmm.txt 2>&1
