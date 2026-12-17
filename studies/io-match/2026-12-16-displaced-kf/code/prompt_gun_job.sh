#!/bin/bash
# usage: job.sh <name> <ptmin> <ptmax> <seed> <events>. gun, simulation, digitization with L1 and HLT, our ntuple v15
n=$1; D=/ceph/users/yagil/muhlt/prompt-gun-2to40; source /ceph/users/yagil/muhlt/displaced-gun-50cm/setup.sh; mkdir -p $D/$n; cd $D/$n
cat $D/gs_cfg.py > gs.py; cat >> gs.py <<X
process.maxEvents.input = $5

process.generator=cms.EDProducer("FlatRandomPtGunProducer",PGunParameters=cms.PSet(PartID=cms.vint32(-13),MinPt=cms.double($2),MaxPt=cms.double($3),MinEta=cms.double(-2.5),MaxEta=cms.double(2.5),MinPhi=cms.double(-3.14159265359),MaxPhi=cms.double(3.14159265359)),Verbosity=cms.untracked.int32(0),psethack=cms.string("prompt muon"),AddAntiParticle=cms.bool(True),firstRun=cms.untracked.uint32(1))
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
