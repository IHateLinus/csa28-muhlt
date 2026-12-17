"""Offline standalone muons of the release on gun files with raw data. usage: cmsRun offline_cfg.py <out.root> <maxEvents> <digi.root> ...
standAloneMuons (Kalman fit, muon hits only), standAloneMuons:UpdatedAtVtx (the same with the beam spot added), displacedStandAloneMuons (cosmic type seeds, no beam spot). Release settings, nothing changed."""
import sys, FWCore.ParameterSet.Config as cms
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9
A=[a for a in sys.argv if not a.endswith('.py') and not a.endswith('cmsRun')]; out,N,inp=A[0],int(A[1]),A[2:]
process=cms.Process('OFFSA',Phase2C26I13M9)
for x in ('Services_cff','MagneticField_cff','RawToDigi_cff','Reconstruction_cff','FrontierConditions_GlobalTag_cff'): process.load('Configuration.StandardSequences.'+x)
process.load('FWCore.MessageService.MessageLogger_cfi'); process.load('Configuration.Geometry.GeometryExtendedRun4D128Reco_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag=GlobalTag(process.GlobalTag,'auto:phase2_realistic_T35','')
process.source=cms.Source('PoolSource',fileNames=cms.untracked.vstring(*['file:'+i for i in inp]),duplicateCheckMode=cms.untracked.string('noDuplicateCheck'))
process.maxEvents.input=N; process.options.numberOfThreads=4; process.options.numberOfStreams=4; process.MessageLogger.cerr.FwkReport.reportEvery=500
process.p=cms.Path(process.standAloneMuons+process.displacedStandAloneMuons,cms.Task(process.RawToDigiTask,process.localrecoTask,process.standalonemuontrackingTask,process.standAloneMuonSeedsTask,process.offlineBeamSpotTask if hasattr(process,'offlineBeamSpotTask') else cms.Task(process.offlineBeamSpot)))
process.o=cms.OutputModule('PoolOutputModule',fileName=cms.untracked.string(out),outputCommands=cms.untracked.vstring('drop *','keep recoTracks_standAloneMuons_*_OFFSA','keep recoTracks_displacedStandAloneMuons_*_OFFSA','keep *_genParticles_*_*'))
process.e=cms.EndPath(process.o); process.schedule=cms.Schedule(process.p,process.e)
