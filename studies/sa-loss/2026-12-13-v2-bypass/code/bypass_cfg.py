# sa-loss gmtbypass: rerun the GMT forward translator and SA ghost cleaner (cloned in CMSSW_20_1_0_pre5-gmtbypass,
# Muhlt/GmtBypass) on the sa-loss rerun EDM files, in variants. Run from the gmtbypass area.
# Inputs (process SALOSS): simEmtfDigisPhase2, simOmtfPhase2Digis, l1tKMTFMuonsGmt; stored l1tStubsGmt:tps (HLT).
# Variants (name: translator emtfRelsMin, barrelStubEtaFromZ; cleaner omtfMinStubs):
#   rel  : 127, False, 2   (release settings; must equal SALOSS l1tSAMuonsGmt)
#   r0   : 0,   False, 2   (EMTF++ rels cut removed)
#   r120 : 120, False, 2
#   bz   : 127, True,  2   (barrel stubs get eta = asinh(z/R_station) in the OMTF stub association)
#   om0  : 127, False, 0   (no stub requirement for OMTF candidates in the cleaner)
#   r120bz : 120, True, 2
#   r0bz   : 0,   True, 2
# usage: cmsRun bypass_cfg.py inputFiles=file:rerun.root outputFile=bypass.root
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
opts = VarParsing('analysis'); opts.parseArguments()
process = cms.Process('BYPASS')
process.load('FWCore.MessageService.MessageLogger_cfi')
process.MessageLogger.cerr.FwkReport.reportEvery = 100
process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(opts.inputFiles))
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(opts.maxEvents))
process.options.numberOfThreads = 1
V = dict(rel=(127, False, 2), r0=(0, False, 2), r120=(120, False, 2), bz=(127, True, 2), om0=(127, False, 0),
         r120bz=(120, True, 2), r0bz=(0, True, 2))
task = cms.Task()
keep = ['drop *']
for name, (rels, bz, oms) in V.items():
    tr = cms.EDProducer('MuhltBypassFwdMuonTranslator',
                        stubs=cms.InputTag('l1tStubsGmt', 'tps', 'HLT'),
                        emtfTracks=cms.InputTag('simEmtfDigisPhase2', '', 'SALOSS'),
                        omtfConstrSAMs=cms.InputTag('simOmtfPhase2Digis', 'constrCands', 'SALOSS'),
                        omtfUnconstrSAMs=cms.InputTag('simOmtfPhase2Digis', 'unconstrCands', 'SALOSS'),
                        emtfRelsMin=cms.int32(rels), emtfQualityMin=cms.int32(4), barrelStubEtaFromZ=cms.bool(bz))
    cl = cms.EDProducer('MuhltBypassSAMuonGhostCleaner',
                        barrelPrompt=cms.InputTag('l1tKMTFMuonsGmt', 'prompt', 'SALOSS'),
                        barrelDisp=cms.InputTag('l1tKMTFMuonsGmt', 'displaced', 'SALOSS'),
                        forwardPrompt=cms.InputTag('fwd' + name, 'prompt'),
                        forwardDisp=cms.InputTag('fwd' + name, 'displaced'),
                        omtfMinStubs=cms.uint32(oms))
    setattr(process, 'fwd' + name, tr); setattr(process, 'sa' + name, cl)
    task.add(tr, cl)
    keep += ['keep *_sa%s_prompt_BYPASS' % name, 'keep *_fwd%s_prompt_BYPASS' % name]
keep += ['keep *_l1tSAMuonsGmt_prompt_*', 'keep *_l1tStubsGmt_*_HLT']
process.out = cms.OutputModule('PoolOutputModule', fileName=cms.untracked.string(opts.outputFile),
                               outputCommands=cms.untracked.vstring(*keep))
process.p = cms.Path(task)
process.e = cms.EndPath(process.out)
