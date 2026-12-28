# Reruns the isolation of ours on stored full_obj files (process HLTX) with option skipOtherMuons off and on, and behind it the release filters
# HLTMuonIsoFilter and HLT2MuonMuonDZ with the menu's settings (pre7-full-2026-12-27/cfg/final.pkl). Everything before the isolation is read from the file.
# Only events whose L1 seed fired and whose earlier filters ran (loose_ paths of the production) are used. Process ISOT, paths *_off and *_on.
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
from RecoMuon.MuonIsolationProducers.trackExtractorBlocks_cff import MIsoTrackExtractorBlock as _isoTrk
o = VarParsing("analysis"); o.register("threads", 4, VarParsing.multiplicity.singleton, VarParsing.varType.int)
o.register("loose", 1, VarParsing.multiplicity.singleton, VarParsing.varType.int)   # 0 = file without the loose_ paths, the L1 seed paths p* are used
o.parseArguments()
process = cms.Process("ISOT")
process.load("FWCore.MessageService.MessageLogger_cfi"); process.MessageLogger.cerr.FwkReport.reportEvery = 20000
process.source = cms.Source("PoolSource", fileNames=cms.untracked.vstring(o.inputFiles), duplicateCheckMode=cms.untracked.string("noDuplicateCheck"))
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(o.maxEvents))
process.options = cms.untracked.PSet(numberOfThreads=cms.untracked.uint32(o.threads), numberOfStreams=cms.untracked.uint32(o.threads), wantSummary=cms.untracked.bool(True))
CAND = cms.InputTag("muhltL3Muons", "l1Matched", "HLTX"); TRK = cms.InputTag("hltGeneralTracks", "", "HLTX")
SEED = lambda p: "loose_" + p if o.loose else L1P[p]
def seed(p): return cms.EDFilter("TriggerResultsFilter", hltResults=cms.InputTag("TriggerResults", "", "HLTX"), l1tResults=cms.InputTag(""), l1tIgnoreMaskAndPrescale=cms.bool(False), throw=cms.bool(True), triggerConditions=cms.vstring(SEED(p)))
M17, M24, MT = "HLT_Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon", "HLT_IsoMu24_FromL1TkMuon", "HLT_IsoMu20_eta2p1_LooseDeepTauPFTauHPS27_eta2p1_CrossL1"
L1P = {M17: "pDoubleTkMuon15_7", M24: "pSingleTkMuon22", MT: "pPuppiTauTkMuon42_18"}
process.seed17 = seed(M17); process.seed24 = seed(M24); process.seedT = seed(MT)
base = cms.EDProducer("MuhltTrackIso", candidates=CAND, tracks=TRK, coneDR=cms.double(0.3), trackPtMin=cms.double(0.8), maxDz=cms.double(0.05), cut=cms.double(0.4))
r03 = base.clone(cut=0.1); r03.releaseR03 = cms.bool(True)
r03.TrackExtractorPSet = _isoTrk.clone(inputTrackCollection=TRK, BeamSpotLabel=cms.InputTag("hltOnlineBeamSpot", "", "HLTX"))
def isof(dep, prev, n): return cms.EDFilter("HLTMuonIsoFilter", CandTag=CAND, DepTag=cms.VInputTag(dep), IsolatorPSet=cms.PSet(), MinN=cms.int32(n), PreviousCandTag=cms.InputTag(prev, "", "HLTX"), saveTags=cms.bool(True))
for v in ("off", "on"):
    a, b = base.clone(), r03.clone()
    if v == "on": a.skipOtherMuons = cms.bool(True); b.skipOtherMuons = cms.bool(True)
    setattr(process, "iso040" + v, a); setattr(process, "iso025" + v, b)
    f = isof("iso040" + v, "muhltL3fL1DoubleMu155fPreFiltered8", 2); setattr(process, "isoFil17" + v, f)
    z = cms.EDFilter("HLT2MuonMuonDZ", MaxDZ=cms.double(0.2), MinDR=cms.double(0.001), MinN=cms.int32(1), MinPixHitsForDZ=cms.int32(0), checkSC=cms.bool(False), inputTag1=cms.InputTag("isoFil17" + v), inputTag2=cms.InputTag("isoFil17" + v),
                     originTag1=cms.VInputTag(CAND), originTag2=cms.VInputTag(CAND), saveTags=cms.bool(True), triggerType1=cms.int32(83), triggerType2=cms.int32(83)); setattr(process, "dzFil17" + v, z)
    g = isof("iso025" + v, "muhltL3fL1TkSingleMu22L3Filtered24Q", 1); setattr(process, "isoFil24" + v, g)
    h = isof("iso025" + v, "muhltL3fL1TkSingleMu18Filtered20", 1); setattr(process, "isoFilT" + v, h)
    setattr(process, "pMu17Mu8_" + v, cms.Path(process.seed17 + a + f + z)); setattr(process, "pIsoMu24_" + v, cms.Path(process.seed24 + b + g)); setattr(process, "pIsoMu20leg_" + v, cms.Path(process.seedT + b + h))
process.out = cms.OutputModule("PoolOutputModule", fileName=cms.untracked.string(o.outputFile), SelectEvents=cms.untracked.PSet(SelectEvents=cms.vstring("rSeed")),
    outputCommands=cms.untracked.vstring("drop *", "keep *_TriggerResults_*_HLTX", "keep *_TriggerResults_*_ISOT", "keep *_hltTriggerSummaryAOD_*_HLTX", "keep *_generator_*_*", "keep *_genParticles_*_*", "keep *_muhltL3Muons_*_HLTX", "keep *_muhltIso*_*_HLTX",
        "keep *_iso*_*_ISOT", "keep *_muhltL3f*_*_HLTX", "keep *_hltHpsPFTauProducerTauL1_*_HLTX", "keep *_hltHpsPFTauDeepTauProducerTauL1_*_HLTX", "keep *_hltHpsPFTauDiscriminationByDecayModeFindingNewDMsTauL1_*_HLTX"))
process.seedAny = seed(M17); process.seedAny.triggerConditions = [SEED(x) for x in (M17, M24, MT)]
process.rSeed = cms.Path(process.seedAny)
process.e = cms.EndPath(process.out)
