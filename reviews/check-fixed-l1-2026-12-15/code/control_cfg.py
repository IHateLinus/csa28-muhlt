"""Control added by the checker: remake the L1 tracker muons with the SAME code but WITHOUT the fix (barrelTpsEtaFromZ False) and with it,
and keep the stored l1tTkMuonsGmt next to them. If the remake without the fix equals the stored one, the fix is the only L1 change.
usage: cmsRun control_cfg.py <input.root> <ntuple.root> <out.root>"""
import sys, uproot
import FWCore.ParameterSet.Config as cms
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9
IN,NT,OUT=sys.argv[-3:]
process = cms.Process('MUCTRL', Phase2C26I13M9)
process.load('Configuration.StandardSequences.Services_cff')
process.load('Configuration.Geometry.GeometryExtendedRun4D128Reco_cff')
process.load('Configuration.StandardSequences.MagneticField_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, 'auto:phase2_realistic_T35', '')
a = uproot.open(NT)['probe/t'].arrays(['run', 'lumi', 'evt'], library='np')
odd = [f'{r}:{l}:{e}' for r, l, e in zip(a['run'], a['lumi'], a['evt']) if e % 2 == 1]
process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring('file:'+IN), eventsToProcess=cms.untracked.VEventRange(*[f'{x}-{x}' for x in odd]))
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(-1))
process.options.numberOfThreads = 1; process.options.numberOfStreams = 1; process.options.accelerators = ['cpu']
from L1Trigger.Phase2L1GMT.gmt_cfi import gmtStubs, gmtTkMuons
process.ctrlStubsOff = gmtStubs.clone(barrelTpsEtaFromZ=cms.bool(False)); process.ctrlTkMuOff = gmtTkMuons.clone(srcStubs=cms.InputTag('ctrlStubsOff', 'tps', 'MUCTRL'))
process.ctrlStubsOn = gmtStubs.clone(barrelTpsEtaFromZ=cms.bool(True)); process.ctrlTkMuOn = gmtTkMuons.clone(srcStubs=cms.InputTag('ctrlStubsOn', 'tps', 'MUCTRL'))
process.p = cms.Path(process.ctrlStubsOff + process.ctrlTkMuOff + process.ctrlStubsOn + process.ctrlTkMuOn)
process.out = cms.OutputModule('PoolOutputModule', fileName=cms.untracked.string(OUT), outputCommands=cms.untracked.vstring('drop *', 'keep *_ctrlTkMuOff_*_*', 'keep *_ctrlTkMuOn_*_*', 'keep *_l1tTkMuonsGmt_*_*'))
process.e = cms.EndPath(process.out)
