"""Release HLT muon chain of the menu HLT_75e33 (CMSSW_20_1_0_pre5), with the L1 tracker muons as released or with the barrel eta fix.
16 Dec 2026. NOT CHECKED. Copy of 2026-12-15-release-fixed-l1/code/release_cfg.py, changed in two places only: the chain stops after the release
standalone muon (hltL2MuonsFromL1TkMuon), and the output keeps that muon (both instances, with hits) and its seeds.
Same setup as studies/timing/2026-12-15-two-chains/code/today_cfg.py: modules of HLT_IsoMu24_FromL1TkMuon in the menu order, unchanged,
filters removed, stored hlt* products dropped on input and made again. The sequence stops after hltL2MuonsFromL1TkMuon.
fixL1=1: the L1 tracker muons with the barrel stub eta fix are made exactly as in code/probe-v14 probe_cfg.py (muhltStubsGmtFix,
muhltTkMuonsGmtFix), and every InputTag of the chain that names l1tTkMuonsGmt is pointed to them. Nothing else changes.
fixL1=0: the chain reads the stored released l1tTkMuonsGmt. The fixed L1 muons are made and written in both cases.
eventsFrom=<v14 ntuple>: run only the odd events of this file (the only ones compare.py counts). Empty: all events.
usage: release_cfg.py inputFiles=file:a.root maxEvents=-1 fixL1=1 rootOut=out.root [eventsFrom=ntuple.root]"""
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
from FWCore.ParameterSet.SequenceVisitors import ModuleNodeVisitor
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9

S, I, T = VarParsing.multiplicity.singleton, VarParsing.varType.int, VarParsing.varType.string
opts = VarParsing('analysis')
opts.register('fixL1', 1, S, I, '1 = chain reads the fixed L1 tracker muons')
opts.register('rootOut', 'out.root', S, T, 'small output')
opts.register('eventsFrom', '', S, T, 'v14 ntuple, run only its odd events')
opts.parseArguments()

process = cms.Process('MURELFIX', Phase2C26I13M9)
process.load('Configuration.StandardSequences.Services_cff')
process.load('Configuration.Geometry.GeometryExtendedRun4D128Reco_cff')
process.load('Configuration.StandardSequences.MagneticField_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, 'auto:phase2_realistic_T35', '')
process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(opts.inputFiles),
                            dropDescendantsOfDroppedBranches=cms.untracked.bool(False),
                            inputCommands=cms.untracked.vstring('keep *', 'drop *_hlt*_*_*'))
if opts.eventsFrom:
    import uproot
    a = uproot.open(opts.eventsFrom)['probe/t'].arrays(['run', 'lumi', 'evt'], library='np')
    odd = [f'{r}:{l}:{e}' for r, l, e in zip(a['run'], a['lumi'], a['evt']) if e % 2 == 1]
    print('muhlt odd events', len(odd), 'of', len(a['evt']))
    process.source.eventsToProcess = cms.untracked.VEventRange(*[f'{x}-{x}' for x in odd])
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(opts.maxEvents))
process.options.numberOfThreads = 1
process.options.numberOfStreams = 1
process.options.accelerators = ['cpu']
process.load('HLTrigger.Configuration.HLT_75e33_cff')

nodes = []
process.HLT_IsoMu24_FromL1TkMuon.visit(ModuleNodeVisitor(nodes))
labels = []
for m in nodes:
    if m.label_() not in labels and not isinstance(m, cms.EDFilter):
        labels.append(m.label_())
    if m.label_() == 'hltL2MuonsFromL1TkMuon':
        break

# the fix, copied from code/probe-v14/Muhlt/Probe/test/probe_cfg.py
from L1Trigger.Phase2L1GMT.gmt_cfi import gmtStubs, gmtTkMuons
process.muhltStubsGmtFix = gmtStubs.clone(barrelTpsEtaFromZ=cms.bool(True))
process.muhltTkMuonsGmtFix = gmtTkMuons.clone(srcStubs=cms.InputTag('muhltStubsGmtFix', 'tps', 'MURELFIX'))


def repoint(pset, where):
    for k in pset.parameterNames_():
        v = getattr(pset, k)  # parameters_() gives copies, a change in a nested PSet would be lost
        if isinstance(v, cms.PSet):
            repoint(v, where + k + '.')
        elif isinstance(v, cms.VPSet):
            for i, q in enumerate(v):
                repoint(q, f'{where}{k}[{i}].')
        elif isinstance(v, cms.VInputTag):
            if any('l1tTkMuonsGmt' in str(t) for t in v):
                raise RuntimeError('VInputTag with l1tTkMuonsGmt, not handled: ' + where + k)
        elif 'l1tTkMuonsGmt' in str(v):
            if not isinstance(v, cms.InputTag) or v.getModuleLabel() != 'l1tTkMuonsGmt':
                raise RuntimeError('not handled: ' + where + k)
            setattr(pset, k, cms.InputTag('muhltTkMuonsGmtFix', '', 'MURELFIX'))
            print('muhlt repointed', where + k)


if opts.fixL1 == 1:
    for l in labels:
        repoint(getattr(process, l), l + '.')
seq = process.muhltStubsGmtFix + process.muhltTkMuonsGmtFix
for l in labels:
    seq = seq + getattr(process, l)
process.muonChain = cms.Path(seq)
process.out = cms.OutputModule('PoolOutputModule', fileName=cms.untracked.string(opts.rootOut),
    outputCommands=cms.untracked.vstring('drop *', 'keep *_hltL2MuonsFromL1TkMuon_*_MURELFIX', 'keep *_hltL2MuonSeedsFromL1TkMuon_*_MURELFIX', 'keep *_muhltTkMuonsGmtFix_*_MURELFIX'))
process.outPath = cms.EndPath(process.out)
process.schedule = cms.Schedule(process.muonChain, process.outPath)
process.load('FWCore.MessageService.MessageLogger_cfi')
process.MessageLogger.cerr.FwkReport.reportEvery = 10
process.prune()
print('muhlt chain of', len(labels), 'modules, fixL1', opts.fixL1)
if opts.fixL1 == 1:
    left = [l for l in labels if hasattr(process, l) and 'l1tTkMuonsGmt' in getattr(process, l).dumpPython()]
    print('muhlt modules still reading l1tTkMuonsGmt:', left)
    if left:
        raise RuntimeError('released L1 still read')
