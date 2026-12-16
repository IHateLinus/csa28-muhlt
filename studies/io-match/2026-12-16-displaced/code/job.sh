#!/bin/bash
# usage: job.sh <name> <ptmin> <ptmax> <seed> <events>. gun, simulation, digitization with L1 and HLT, our ntuple v15
n=$1; D=/ceph/users/yagil/muhlt/displaced-gun-50cm; source $D/setup.sh; mkdir -p $D/$n; cd $D/$n
cat $D/gs_cfg.py > gs.py; cat >> gs.py <<X
process.maxEvents.input = $5
process.generator.PGunParameters.MinPt = $2
process.generator.PGunParameters.MaxPt = $3
process.source.firstLuminosityBlock = cms.untracked.uint32($4)
process.RandomNumberGeneratorService.generator.initialSeed = 1000+$4
process.RandomNumberGeneratorService.VtxSmeared.initialSeed = 2000+$4
process.RandomNumberGeneratorService.g4SimHits.initialSeed = 3000+$4
process.options.numberOfThreads = 1
X
cat $D/digi_cfg.py > digi.py; cat >> digi.py <<X
process.maxEvents.input = -1
process.options.numberOfThreads = 1
X
for s in gs digi; do echo "$(date) START $s"; /usr/bin/time -f "%E %M kB" nice -n 19 cmsRun $s.py > $s.log 2>&1; echo "$s rc=$?"; tail -1 $s.log; done
( cd /ceph/users/yagil/muhlt/v15/CMSSW_20_1_0_pre5/src; eval $(scramv1 runtime -sh); cd $D/$n; /usr/bin/time -f "%E %M kB" nice -n 19 cmsRun ~/csa28/exchange/muhlt/code/probe-v15/Muhlt/Probe/test/probe_cfg.py inputFiles=file:$D/$n/digi.root maxEvents=-1 outputFile=$D/$n/probe.root nThreads=1 > probe.log 2>&1; echo "probe rc=$?"; tail -1 probe.log )
ls -la; echo JOBDONE
