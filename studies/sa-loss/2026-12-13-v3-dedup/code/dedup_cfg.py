# gmt-dedup: rerun the gmtbypass translator and SA ghost cleaner for variant r120bz (emtfRelsMin 120, barrel stub eta from z,
# omtfMinStubs 2) with and without the position-based stub comparison in the inter-track-finder cleaning.
# Inputs: the sa-loss rerun EDM files (process SALOSS) and the stored l1tStubsGmt (HLT), as sa-loss code/bypass_cfg.py.
# Cleaner variants (all on the same translator output fwdr120bz):
#   r120bz     : new parameters absent (must equal the existing sa-loss r120bz output)
#   r120bzoff  : interStubDPhiMax = -1 given explicitly (must also equal it)
#   r120bzd1   : interStubDPhiMax = 0.001 rad, no eta/z requirement (same physical stub)
#   r120bzd30  : interStubDPhiMax = 0.03 rad, no eta/z requirement
#   r120bzd30e : interStubDPhiMax = 0.03 rad, endcap |deta| <= 0.01, barrel |dz| <= 5 cm
# usage: cmsRun dedup_cfg.py inputFiles=file:rerun.root outputFile=dedup.root
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
opts = VarParsing('analysis'); opts.parseArguments()
process = cms.Process('DEDUP')
process.load('FWCore.MessageService.MessageLogger_cfi')
process.MessageLogger.cerr.FwkReport.reportEvery = 100
process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(opts.inputFiles))
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(opts.maxEvents))
process.options.numberOfThreads = 1
task = cms.Task()
process.fwdr120bz = cms.EDProducer('MuhltBypassFwdMuonTranslator',
                                   stubs=cms.InputTag('l1tStubsGmt', 'tps', 'HLT'),
                                   emtfTracks=cms.InputTag('simEmtfDigisPhase2', '', 'SALOSS'),
                                   omtfConstrSAMs=cms.InputTag('simOmtfPhase2Digis', 'constrCands', 'SALOSS'),
                                   omtfUnconstrSAMs=cms.InputTag('simOmtfPhase2Digis', 'unconstrCands', 'SALOSS'),
                                   emtfRelsMin=cms.int32(120), emtfQualityMin=cms.int32(4), barrelStubEtaFromZ=cms.bool(True))
task.add(process.fwdr120bz)
V = {'r120bz': None, 'r120bzoff': (-1., -1., -1.), 'r120bzd1': (0.001, -1., -1.), 'r120bzd30': (0.03, -1., -1.),
     'r120bzd30e': (0.03, 0.01, 5.)}
keep = ['drop *', 'keep *_fwdr120bz_prompt_DEDUP', 'keep *_l1tKMTFMuonsGmt_prompt_SALOSS', 'keep *_l1tStubsGmt_*_HLT']
for name, p in V.items():
    cl = cms.EDProducer('MuhltBypassSAMuonGhostCleaner',
                        barrelPrompt=cms.InputTag('l1tKMTFMuonsGmt', 'prompt', 'SALOSS'),
                        barrelDisp=cms.InputTag('l1tKMTFMuonsGmt', 'displaced', 'SALOSS'),
                        forwardPrompt=cms.InputTag('fwdr120bz', 'prompt'),
                        forwardDisp=cms.InputTag('fwdr120bz', 'displaced'),
                        omtfMinStubs=cms.uint32(2))
    if p is not None:
        cl.interStubDPhiMax = cms.double(p[0]); cl.interStubDEtaMax = cms.double(p[1]); cl.interStubDZMax = cms.double(p[2])
    setattr(process, 'sa' + name, cl); task.add(cl)
    keep.append('keep *_sa%s_prompt_DEDUP' % name)
process.out = cms.OutputModule('PoolOutputModule', fileName=cms.untracked.string(opts.outputFile),
                               outputCommands=cms.untracked.vstring(*keep))
process.p = cms.Path(task)
process.e = cms.EndPath(process.out)
