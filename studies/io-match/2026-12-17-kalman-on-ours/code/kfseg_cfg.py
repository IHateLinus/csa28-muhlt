"""Kalman fit on the segments of our candidates. usage: cmsRun kfseg_cfg.py <candidates.txt> <out.txt> <iterations> <start pT, 0 = our fit> <start error of q/pT, 0 = 100%> <digi.root> ..."""
import sys, FWCore.ParameterSet.Config as cms
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9
A=[a for a in sys.argv if not a.endswith('.py') and not a.endswith('cmsRun')]
process=cms.Process('KFSEG',Phase2C26I13M9)
for x in ('Services_cff','MagneticField_cff','Reconstruction_cff','FrontierConditions_GlobalTag_cff'): process.load('Configuration.StandardSequences.'+x)
process.load('FWCore.MessageService.MessageLogger_cfi'); process.load('Configuration.Geometry.GeometryExtendedRun4D128Reco_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag=GlobalTag(process.GlobalTag,'auto:phase2_realistic_T35','')
process.source=cms.Source('PoolSource',fileNames=cms.untracked.vstring(*['file:'+i for i in A[5:]]),duplicateCheckMode=cms.untracked.string('noDuplicateCheck'))
process.maxEvents.input=-1; process.options.numberOfThreads=1; process.MessageLogger.cerr.FwkReport.reportEvery=500
process.kf=cms.EDAnalyzer('MuhltKFSeg',dtSegments=cms.InputTag('hltDt4DSegments'),cscSegments=cms.InputTag('hltCscSegments'),beamSpot=cms.InputTag('offlineBeamSpot'),propagator=cms.string('SteppingHelixPropagatorAny'),nIter=cms.int32(int(A[2])),startPt=cms.double(float(A[3])),sigmaK=cms.double(float(A[4])),candidates=cms.string(A[0]),output=cms.string(A[1]))
process.p=cms.Path(process.offlineBeamSpot+process.kf)
