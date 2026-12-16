"""Reruns the global tracking of the release HLT on our gun files and keeps the steps. usage: cmsRun trk_steps_cfg.py <digi.root> <out.root>"""
import sys; sys.path.insert(0,'/ceph/users/yagil/muhlt/displaced-gun-50cm')
import FWCore.ParameterSet.Config as cms, digi_cfg
process=digi_cfg.process; inp,out=[a for a in sys.argv if a.endswith('.root')][-2:]
process.setName_('TRKSTEP')
process.source=cms.Source('PoolSource',fileNames=cms.untracked.vstring('file:'+inp),inputCommands=cms.untracked.vstring('keep *','drop *_hlt*_*_*'),dropDescendantsOfDroppedBranches=cms.untracked.bool(False))
process.maxEvents.input=-1; process.options.numberOfThreads=1
process.pT=cms.Path(process.HLTBeginSequence+process.HLTTrackingSequence)
process.oT=cms.OutputModule('PoolOutputModule',fileName=cms.untracked.string(out),outputCommands=cms.untracked.vstring('drop *','keep *_hltInitialStepTracks_*_TRKSTEP','keep *_hltGeneralTracks_*_TRKSTEP','keep *_hltPhase2PixelTracks_*_TRKSTEP','keep *_hltInitialStepTrajectorySeedsLST_*_TRKSTEP','keep *_genParticles_*_*','keep *_hltInitialStepTrackTorchClassifierOutput_*_TRKSTEP'))
process.eT=cms.EndPath(process.oT); process.schedule=cms.Schedule(process.pT,process.eT)
