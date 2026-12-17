"""Clusters only, for the barrel check, otherwise as disptrk_cfg.py. Tracker tracks from our displaced candidates, outside in. usage: cmsRun disptrk_cfg.py <candidates.txt> <out base> <threads> <events file or -> <digi.root> ...
Our candidates, Kalman fit as decided (one pass from our fit), then the displaced outside-in tracking of the offline release (DisplacedMuonSeededStep_cff), unchanged except its muon cut.
Offline asks pT > 10 of the standalone muon. Here pT > 3, because our standalone pT is uncertain by 40%."""
import sys, FWCore.ParameterSet.Config as cms
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9
A=[a for a in sys.argv if not a.endswith('clusters_cfg.py') and not a.endswith('cmsRun')]
process=cms.Process('DISPTRK',Phase2C26I13M9)
for x in ('Services_cff','MagneticField_cff','RawToDigi_cff','Reconstruction_cff','FrontierConditions_GlobalTag_cff'): process.load('Configuration.StandardSequences.'+x)
process.load('FWCore.MessageService.MessageLogger_cfi'); process.load('Configuration.Geometry.GeometryExtendedRun4D128Reco_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag=GlobalTag(process.GlobalTag,'auto:phase2_realistic_T35','')
process.source=cms.Source('PoolSource',fileNames=cms.untracked.vstring(*['file:'+i for i in A[4:]]),duplicateCheckMode=cms.untracked.string('noDuplicateCheck'))
if A[3]!='-': process.source.eventsToProcess=cms.untracked.VEventRange(*[l.strip() for l in open(A[3]) if l.strip()])
process.maxEvents.input=-1; process.options.numberOfThreads=int(A[2]); process.options.numberOfStreams=int(A[2]); process.options.wantSummary=True; process.MessageLogger.cerr.FwkReport.reportEvery=200
process.kft=cms.EDProducer('MuhltKFTrack',dtSegments=cms.InputTag('hltDt4DSegments'),cscSegments=cms.InputTag('hltCscSegments'),beamSpot=cms.InputTag('offlineBeamSpot'),propagator=cms.string('SteppingHelixPropagatorAny'),nIter=cms.int32(1),startPt=cms.double(0),sigmaK=cms.double(0),candidates=cms.string(A[0]),output=cms.string(A[1]+'-kf.txt'))
p={k:v for k,v in process.muonSeededSeedsOutInDisplaced.parameters_().items()}
process.oiseeds=cms.EDProducer('MuhltOutsideInSeeder',**p); process.oiseeds.src='kft'; process.oiseeds.cut='pt > 3'
process.oicand=process.muonSeededTrackCandidatesOutInDisplaced.clone(src='oiseeds')
process.oitracks=process.muonSeededTracksOutInDisplaced.clone(src='oicand')
process.dump=cms.EDAnalyzer('MuhltTrackDump',tracks=cms.InputTag('oitracks'),seeds=cms.InputTag('oiseeds'),trackCands=cms.InputTag('oicand'),seedRow=cms.InputTag('oiseeds','muon'),cand=cms.InputTag('kft','cand'),beamSpot=cms.InputTag('offlineBeamSpot'),output=cms.string(A[1]+'-tracks.txt'))
process.cl=cms.EDAnalyzer('MuhltClusterDump',clusters=cms.InputTag('siPhase2Clusters'),output=cms.string(A[1]+'-clusters.txt'))
process.e=cms.EndPath(process.cl,cms.Task(process.RawToDigiTask,process.reconstructionTask,process.kft,process.oiseeds,process.oicand,process.oitracks)); process.schedule=cms.Schedule(process.e)
