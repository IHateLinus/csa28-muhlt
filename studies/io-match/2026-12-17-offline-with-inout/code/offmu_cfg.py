"""Full offline muons of the release on the gun files. usage: cmsRun offmu_cfg.py <out.root> <maxEvents> <digi.root> ...
Release settings. The modules run only when one of the kept products needs them. muons1stStep = tracker, global and standalone muons, displacedMuons = the displaced set."""
import sys, FWCore.ParameterSet.Config as cms
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9
A=[a for a in sys.argv if not a.endswith('.py') and not a.endswith('cmsRun')]; out,N,inp=A[0],int(A[1]),A[2:]
process=cms.Process('OFFMU',Phase2C26I13M9)
for x in ('Services_cff','MagneticField_cff','RawToDigi_cff','Reconstruction_cff','FrontierConditions_GlobalTag_cff'): process.load('Configuration.StandardSequences.'+x)
process.load('FWCore.MessageService.MessageLogger_cfi'); process.load('Configuration.Geometry.GeometryExtendedRun4D128Reco_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag=GlobalTag(process.GlobalTag,'auto:phase2_realistic_T35','')
process.source=cms.Source('PoolSource',fileNames=cms.untracked.vstring(*['file:'+i for i in inp]),duplicateCheckMode=cms.untracked.string('noDuplicateCheck'))
process.maxEvents.input=N; process.options.numberOfThreads=4; process.options.numberOfStreams=4; process.options.wantSummary=False; process.MessageLogger.cerr.FwkReport.reportEvery=100
K=['recoMuons_muons1stStep_*_OFFMU','recoMuons_displacedMuons1stStep_*_OFFMU','recoMuons_displacedMuons_*_OFFMU','recoTracks_generalTracks_*_OFFMU','recoTracks_standAloneMuons_*_OFFMU','recoTracks_globalMuons_*_OFFMU','recoTracks_displacedStandAloneMuons_*_OFFMU','recoTracks_displacedGlobalMuons_*_OFFMU','recoTracks_displacedTracks_*_OFFMU']
process.o=cms.OutputModule('PoolOutputModule',fileName=cms.untracked.string(out),outputCommands=cms.untracked.vstring('drop *',*['keep '+k for k in K]))
process.e=cms.EndPath(process.o,cms.Task(process.RawToDigiTask,process.reconstructionTask)); process.schedule=cms.Schedule(process.e)
