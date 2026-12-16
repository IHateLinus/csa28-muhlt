#!/bin/bash
# usage: run.sh <pT name> <skip> <events>. v15 ntuple on the no-pileup displaced muon gun
p=$1; k=$2; n=$3; O=/ceph/users/yagil/muhlt/probe-v15-displaced-nopu
A=$(ls -d /ceph/users/yagil/muhlt/v15/CMSSW_20_1_0_pre5* | head -1); cd $A/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval $(scramv1 runtime -sh)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=
F=$(ls /ceph/users/yagil/samples/displaced-gun-nopu/Pt-$p-*.root); cd $O
sed "s/^process.maxEvents/process.source.skipEvents=cms.untracked.uint32($k)\nprocess.maxEvents/" ~/csa28/exchange/muhlt/code/probe-v15/Muhlt/Probe/test/probe_cfg.py > cfg-$p-$k.py
echo "$(date) START $p $k $n"; /usr/bin/time -v nice -n 19 cmsRun cfg-$p-$k.py inputFiles=file:$F maxEvents=$n outputFile=$O/$p-$k.root nThreads=1; echo "RUN END rc=$?"
