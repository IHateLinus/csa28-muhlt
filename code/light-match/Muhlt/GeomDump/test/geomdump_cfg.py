import FWCore.ParameterSet.Config as cms, sys
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9
process = cms.Process('GEOM', Phase2C26I13M9)
process.load('Configuration.Geometry.GeometryExtendedRun4D128Reco_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, 'auto:phase2_realistic_T35', '')
process.source = cms.Source('EmptySource'); process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(1))
process.d = cms.EDAnalyzer('MuhltGeomDump', out=cms.string('chambers.csv')); process.p = cms.Path(process.d)
