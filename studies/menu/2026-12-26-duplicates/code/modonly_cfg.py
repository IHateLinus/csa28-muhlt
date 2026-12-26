"""Duplicate fix test (26 Dec 2026): run only MuhltPromptMuons, option oneMuonPerL1 off and on, on stored outputs that keep every input of it,
and the muon filters of Mu50, Mu37_Mu27 and TriMu on both collections. Nothing else of the HLT is rerun.
Module and filter settings are taken from the dump of the full S7 menu; type 2 is on as in the 23 Dec ours-fixL1 runs.
usage: cmsRun modonly_cfg.py inputFiles=file:<out.root> proc=HLTX rootOut=<file> maxEvents=-1"""
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
S, T = VarParsing.multiplicity.singleton, VarParsing.varType.string
o = VarParsing('analysis'); o.register('proc', 'HLTX', S, T, 'process of the stored products'); o.register('rootOut', 'dup.root', S, T, 'output'); o.parseArguments()
g = {'cms': cms}; exec(open('/home/users/yagil/csa28/hltmenu/rates-2026-12-26/dump_S7-v2.py').read().split('import FWCore.ParameterSet.Config as cms\n', 1)[1], g); q = g['process']
X = o.proc
p = cms.Process('DUP')
p.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(o.inputFiles),
    inputCommands=cms.untracked.vstring('drop *', *['keep *_%s_*_%s' % (l, X) for l in ('hltGeneralTracks', 'hltDt4DSegments', 'hltCscSegments', 'muhltTkMuonsGmtFix', 'muhltL3Muons',
        'l1tGTAlgoBlockProducer', 'l1tGTProducer', 'TriggerResults')], 'keep *_l1tSAMuonsGmt_*_*', 'keep *_genParticles_*_*'),
    dropDescendantsOfDroppedBranches=cms.untracked.bool(False))
p.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(o.maxEvents))
p.options = cms.untracked.PSet(numberOfThreads=cms.untracked.uint32(1), numberOfStreams=cms.untracked.uint32(1), wantSummary=cms.untracked.bool(True),
                               TryToContinue=cms.untracked.vstring('ProductNotFound'))   # events where the paths never made tracks have no inputs
p.load('FWCore.MessageService.MessageLogger_cfi'); p.MessageLogger.cerr.FwkReport.reportEvery = 500
st = lambda lab, inst='': cms.InputTag(lab, inst, X)
base = q.muhltL3Muons.clone(tracks=st('hltGeneralTracks'), dtSegments=st('hltDt4DSegments'), cscSegments=st('hltCscSegments'), l1TkMuons=st('muhltTkMuonsGmtFix'),
    tables='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-16-z-table/out/tables-scale0.95.txt')
base.type2 = cms.bool(True); base.type2Tables = cms.string('/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-22-type2/out/type2_tables.txt')
base.l1SaMuons = cms.VInputTag(cms.InputTag('l1tSAMuonsGmt', 'prompt'), cms.InputTag('l1tSAMuonsGmt', 'displaced'))
p.dupOff = base.clone(); p.dupOn = base.clone(oneMuonPerL1=cms.bool(True), debug=cms.bool(True))
def l1f(name):
    m = getattr(q, name).clone()
    for a in ('l1GTAlgoBlockTag',):
        setattr(m, a, st('l1tGTAlgoBlockProducer'))
    for a in ('originTag1', 'originTag2'):
        if hasattr(m, a): setattr(m, a, cms.VInputTag(st('l1tGTProducer', 'GMTTkMuons')))
    return m
p.s50 = l1f('hltSingleTkMuon22L1TkMuonFilter'); p.s37 = l1f('hltDoubleMuon7DZ1p0'); p.s3a = l1f('hltTripleMuon3DZ1p0'); p.s3b = l1f('hltTripleMuon3DR0')
for k in ('Off', 'On'):
    c = cms.InputTag('dup' + k); f = lambda n: getattr(q, n).clone(inputMuonCollection=c, inputCandCollection=c, l1GTAlgoBlockTag=st('l1tGTAlgoBlockProducer'))
    setattr(p, 'f50' + k, f('hltL3fL1TkSingleMu22L3Filtered50Q')); setattr(p, 'f27' + k, f('hltL3fL1DoubleMu155fPreFiltered27')); setattr(p, 'f37' + k, f('hltL3fL1DoubleMu155fFiltered37'))
    setattr(p, 'f5' + k, f('hltL3fL1TkTripleMu533PreFiltered555')); setattr(p, 'f10' + k, f('hltL3fL1TkTripleMu533L3Filtered1055'))
    setattr(p, 'fdz' + k, q.hltL3fL1TkTripleMu533L31055DZFiltered0p2.clone(inputTag1='f5' + k, inputTag2='f5' + k, originTag1=cms.VInputTag(c), originTag2=cms.VInputTag(c)))
    g_ = lambda n: getattr(p, n + k)
    setattr(p, 'mu50' + k, cms.Path(p.s50 + g_('dup') + g_('f50'))); setattr(p, 'mu37' + k, cms.Path(p.s37 + g_('dup') + g_('f27') + g_('f37')))
    setattr(p, 'trimu' + k, cms.Path(p.s3a + p.s3b + g_('dup') + g_('f5') + g_('f10') + g_('fdz')))
    setattr(p, 'all' + k, cms.Path(g_('dup')))
p.out = cms.OutputModule('PoolOutputModule', SelectEvents=cms.untracked.PSet(SelectEvents=cms.vstring('allOff')),   # only events that have the inputs
    fileName=cms.untracked.string(o.rootOut), outputCommands=cms.untracked.vstring('drop *', 'keep *_*_*_DUP',
    'keep *_muhltL3Muons_*_*', 'keep edmTriggerResults_*_*_*', 'keep *_genParticles_*_*', 'keep recoTracks_hltGeneralTracks_*_*', 'keep *_muhltTkMuonsGmtFix_*_*'))
p.e = cms.EndPath(p.out)
process = p   # cmsRun looks for this name
