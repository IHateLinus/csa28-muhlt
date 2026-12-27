"""Test of l1Matched (26 Dec 2026) on the stored 23 Dec ours-fixL1 outputs: the muon chain of the six paths from the config of that run, remade twice,
as it was and after Muhlt.PromptMuons.l1Matched.apply (labels + 'S'). Known answer: 'as it was' gives the stored decisions; with l1Matched only accepts
that rely on type 4 or type 2 go. The tau legs of IsoMu20+tau are not remade: its stored decision is combined with the muon leg in legs_compare.py.
usage: cmsRun legs_cfg.py inputFiles=file:<out.root> rootOut=<file> maxEvents=-1"""
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
from FWCore.ParameterSet.MassReplace import massSearchReplaceAnyInputTag
S, T = VarParsing.multiplicity.singleton, VarParsing.varType.string
o = VarParsing('analysis'); o.register('rootOut', 'legs.root', S, T, 'output'); o.register('mode', 'legs', S, T, 'legs = l1Matched, seed = l1Matched and own L1 muon fired the seed, all = seed and oneMuonPerL1, dup = oneMuonPerL1 only'); o.parseArguments()
assert o.mode in ('legs', 'seed', 'all', 'dup'), o.mode
g = {'cms': cms}
exec(open('/ceph/users/yagil/hltmenu/muon-default-2026-12-23-v1/gate0/dump_ours-fixL1.py').read().split('import FWCore.ParameterSet.Config as cms\n', 1)[1], g); q = g['process']
p = cms.Process('LEG')
STORED = ('hltGeneralTracks', 'hltDt4DSegments', 'hltCscSegments', 'muhltTkMuonsGmtFix', 'l1tGTAlgoBlockProducer', 'l1tGTProducer', 'hltOnlineBeamSpot', 'TriggerResults', 'muhltL3Muons',
          'hltTriggerSummaryAOD')
p.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(o.inputFiles), dropDescendantsOfDroppedBranches=cms.untracked.bool(False),
    inputCommands=cms.untracked.vstring('drop *', *['keep *_%s_*_HLTX' % l for l in STORED], 'keep *_l1tSAMuonsGmt_*_*', 'keep *_genParticles_*_*'))
p.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(o.maxEvents))
p.options = cms.untracked.PSet(numberOfThreads=cms.untracked.uint32(1), numberOfStreams=cms.untracked.uint32(1), wantSummary=cms.untracked.bool(True))
p.load('FWCore.MessageService.MessageLogger_cfi'); p.MessageLogger.cerr.FwkReport.reportEvery = 500
IN = ['muhltL3Muons', 'muhltIso025', 'muhltIso040']
CH = {'IsoMu24': ['hltSingleTkMuon22L1TkMuonFilter', 'muhltL3Muons', 'muhltL3fL1TkSingleMu22L3Filtered24Q', 'muhltIso025', 'muhltL3crIsoL1TkSingleMu22L3f24QTrkIso0p25'],
      'Mu50': ['hltSingleTkMuon22L1TkMuonFilter', 'muhltL3Muons', 'muhltL3fL1TkSingleMu22L3Filtered50Q'],
      'Mu37Mu27': ['hltDoubleMuon7DZ1p0', 'muhltL3Muons', 'muhltL3fL1DoubleMu155fPreFiltered27', 'muhltL3fL1DoubleMu155fFiltered37'],
      'Mu17Mu8': ['hltDoubleTkMuon157L1TkMuonFilter', 'hltDoubleMuon7DZ1p0', 'muhltL3Muons', 'muhltL3fL1DoubleMu155fPreFiltered8', 'muhltL3fL1DoubleMu155fFiltered17', 'muhltIso040',
                  'muhltDiMuon178RelTrkIsoFiltered0p4', 'muhltDiMuon178RelTrkIsoFiltered0p4DzFiltered0p2'],
      'TriMu': ['hltTripleMuon3DZ1p0', 'hltTripleMuon3DR0', 'muhltL3Muons', 'muhltL3fL1TkTripleMu533PreFiltered555', 'muhltL3fL1TkTripleMu533L3Filtered1055', 'muhltL3fL1TkTripleMu533L31055DZFiltered0p2'],
      'IsoMu20leg': ['hltPuppiTauTkMuon4218L1TkFilter', 'muhltL3Muons', 'muhltL3fL1TkSingleMu18Filtered20', 'muhltIso025', 'muhltL3crIsoL1TkSingleMu18f20TrkIso0p25']}
ALL = sorted({m for v in CH.values() for m in v}); OWN = [m for m in ALL if m.startswith('muhlt')]
for m in ALL: setattr(p, m, getattr(q, m).clone())
from Muhlt.PromptMuons import l1Matched
if o.mode == 'legs': l1Matched.apply(q)
if o.mode in ('seed', 'all'): l1Matched.seedMatched(q)
if o.mode in ('all', 'dup'): q.muhltL3Muons.oneMuonPerL1 = cms.bool(True)
for m in OWN: setattr(p, m + 'S', getattr(q, m).clone())
sall = None
for m in OWN: sall = getattr(p, m + 'S') if sall is None else sall + getattr(p, m + 'S')
sall = cms.Sequence(sall)
for m in OWN: massSearchReplaceAnyInputTag(sall, cms.InputTag(m), cms.InputTag(m + 'S'), moduleLabelOnly=True)
for k, v in CH.items():
    for suf in ('', 'S'):
        seq = None
        for m in v:
            x = getattr(p, m + suf if m in OWN else m); seq = x if seq is None else seq + x
        setattr(p, k + ('was' if suf == '' else 'new'), cms.Path(seq))
if o.mode == 'seed': print('seed filter', p.muhltL3fL1TkSingleMu22L3Filtered24QS.dumpPython())
print('checked tags', p.muhltL3fL1TkSingleMu22L3Filtered24QS.inputCandCollection, p.muhltIso025S.candidates, p.muhltIso040S.candidates, p.muhltL3fL1TkTripleMu533L31055DZFiltered0p2S.originTag1,
      p.muhltDiMuon178RelTrkIsoFiltered0p4S.PreviousCandTag, p.muhltDiMuon178RelTrkIsoFiltered0p4S.DepTag, p.muhltL3fL1TkSingleMu22L3Filtered24Q.inputCandCollection)
p.out = cms.OutputModule('PoolOutputModule', fileName=cms.untracked.string(o.rootOut), outputCommands=cms.untracked.vstring('drop *', 'keep edmTriggerResults_*_*_*', 'keep *_muhltL3Muons*_*_*',
    'keep *_muhltIso0*_*_LEG', 'keep *_hltTriggerSummaryAOD_*_*', 'keep *_genParticles_*_*'))
p.e = cms.EndPath(p.out)
process = p   # cmsRun looks for this name
