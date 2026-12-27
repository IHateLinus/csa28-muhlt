"""Menu version 1, check 2 job (20 Dec 2026). NOT CHECKED.
Base: cmsDriver step2 -s L1P2GT,HLT:75e33 (CMSSW_20_1_0_pre5, era Phase2C26I13M9, D128, auto:phase2_realistic_T35, process MUHLT), in
/ceph/users/yagil/muhlt/menu-v1/cfg/driver_l1p2gt_hlt_aging1000.py, with
--customise SLHCUpgradeSimulations/Configuration/aging.customise_aging_1000 as the relval HLT step that made the samples (provenance: es_hardcode
iLumi 1000, ECAL TL1000 tags; found 20 Dec 12:35 PT when HCAL rechits of the rerun without aging were 0.7 GeV per channel above the stored ones).
The L1 Global Trigger and the HLT are run again from the stored L1 objects.
A. Yagil 20 Dec about 12:09 PT, "1. A / 2. agree / skip pilot":
  fixL1=1: the GMT tracker muons are made again with the barrel stub eta fix (as studies/io-match/2026-12-15-release-fixed-l1), and the
           GT and every HLT module that reads l1tTkMuonsGmt read them instead. Release and ours see the same fixed L1.
  fixL1=0: as stored. Used to show that the rerun reproduces the stored GT and HLT decisions.
  Our three paths are added side by side, MUHLT_<release path name>, with our modules under our own labels (muhltL3Muons, muhltIso025,
  muhltIso040) and the release filters cloned and pointed at them. The release paths are not changed.
Paths run: the GT seeds, the three release paths, our three, nothing else.
usage: cmsRun menu_cfg.py inputFiles=file:a.root maxEvents=-1 fixL1=1 rootOut=out.root"""
import sys
sys.path.insert(0, '/ceph/users/yagil/muhlt/menu-v1/cfg')
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
S, I, T = VarParsing.multiplicity.singleton, VarParsing.varType.int, VarParsing.varType.string
opts = VarParsing('analysis')
opts.register('fixL1', 1, S, I, '1 = GT and HLT read the fixed GMT tracker muons')
opts.register('rootOut', 'out.root', S, T, 'small output')
opts.register('testDepthIso', 0, S, I, '1 = test of MuhltHgcalDepthIso: run it on the release ECAL PF clusters and release muon candidates, cone as the release ECAL isolation, to compare with it')
opts.register('skipEvents', 0, S, I, 'events to skip at the start of the input (chunked jobs)')
opts.register('rho', 1, S, I, '1 = HGCAL tower rho and rho-subtracted depth isolation, default since A. Yagil 21 Dec 2026 ("1. yes"); 0 = no rho')
opts.register('rhoHgcal', 1, S, I, '1 (with rho=1) = take the tower rho from hgcal (RecoTICL.LayerClustering, build menu-v1-v3rho), exclude empty (A. Yagil 21 Dec 2026)')
opts.register('rhoAll', 0, S, I, '1 (with rho=1) = tower rho with exclude empty, on its own path that runs in every event (identity test for hgcal, 21 Dec 2026)')
opts.register('keepTopclus', 0, S, I, '1 = also keep the TOPCLUS per-depth clusters (EM1, EM2, HAD1, HAD2) for the isolation study')
opts.register('debugKeep', 0, S, I, '1 = also keep the HCAL rechits, PF clusters and release isolation maps (reproduction debugging)')
opts.register('lostFixes', 1, S, I, '1 = the three lost-muon fixes for L1-matched tracks, default since A. Yagil 22 Dec 2026 ~05:54 PT "b and review later on bigger sample and later w new tracking": wheel-gap cuts x1.25 at 0.15 <= |eta| < 0.30, chi2/ndof < 2.6 (one CSC station rule left out, his "leave it out" ~06:05 PT); 0 = V1 rule')
opts.register('fixVariants', 0, S, I, '1 = also run the loosened clones of muhltL3Muons (gap, chi2, one CSC station) side by side, in every event, for the fake cost (A. Yagil 21 Dec "go, run the QCD and MinBias side by side")')
opts.register('type2', 0, S, I, '1 = type 2 muons (L1 standalone, our standalone with the beam spot, HLT track), MuhltPromptMuons V3, plan studies/menu/2026-12-22-type2/PLAN.md agreed by A. Yagil 22 Dec 18:22 PT; 0 = V2')
opts.register('type2All', 0, S, I, '1 = also run muhltL3Muons on its own path in every event (for the type 2 check against the python, which uses every event)')
opts.register('type2Dump', '', S, T, 'file for the type-2 standalone dump (check against the python)')
opts.register('morePaths', 0, S, I, '1 = also the release paths Mu50, TriMu_10_5_5_DZ and IsoMu20+tau, and ours (MUHLT_), plus the IsoMu20 muon leg alone for both (L3 gaps plan 22 Dec, A. Yagil "yes, check and PF end to end" 21:19 PT via the HLT menu session)')
opts.parseArguments()
sys.argv = sys.argv[:1]   # the driver file parses nothing, keep it from seeing our options
from driver_l1p2gt_hlt_aging1000 import process

process.source.fileNames = cms.untracked.vstring(opts.inputFiles)
process.source.inputCommands = cms.untracked.vstring('keep *', 'drop *_hlt*_*_HLT', 'drop *_l1tGTProducer_*_HLT', 'drop *_l1tGTAlgoBlockProducer_*_HLT')
process.source.dropDescendantsOfDroppedBranches = cms.untracked.bool(False)
process.maxEvents.input = opts.maxEvents
if opts.skipEvents > 0:
    process.source.skipEvents = cms.untracked.uint32(opts.skipEvents)
process.options.numberOfThreads = 1
process.options.numberOfStreams = 1
process.options.accelerators = ['cpu']

REL = ['HLT_IsoMu24_FromL1TkMuon', 'HLT_Mu37_Mu27_FromL1TkMuon', 'HLT_Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon']

# fixed L1, copied from studies/io-match/2026-12-15-release-fixed-l1/code/release_cfg.py
from L1Trigger.Phase2L1GMT.gmt_cfi import gmtStubs, gmtTkMuons
process.muhltStubsGmtFix = gmtStubs.clone(barrelTpsEtaFromZ=cms.bool(True))
process.muhltTkMuonsGmtFix = gmtTkMuons.clone(srcStubs=cms.InputTag('muhltStubsGmtFix', 'tps', 'MUHLT'))
L1 = cms.InputTag('muhltTkMuonsGmtFix', '', 'MUHLT') if opts.fixL1 == 1 else cms.InputTag('l1tTkMuonsGmt')


def repoint(pset, where, n):
    for k in pset.parameterNames_():
        v = getattr(pset, k)
        if isinstance(v, cms.PSet):
            repoint(v, where + k + '.', n)
        elif isinstance(v, cms.VPSet):
            for i, q in enumerate(v):
                repoint(q, f'{where}{k}[{i}].', n)
        elif isinstance(v, cms.VInputTag):
            if any('l1tTkMuonsGmt' in str(t) for t in v):
                raise RuntimeError('VInputTag with l1tTkMuonsGmt, not handled: ' + where + k)
        elif 'l1tTkMuonsGmt' in str(v):
            if not isinstance(v, cms.InputTag) or v.getModuleLabel() != 'l1tTkMuonsGmt':
                raise RuntimeError('not handled: ' + where + k)
            setattr(pset, k, L1); n.append(where + k)


# our modules
process.muhltL3Muons = cms.EDProducer('MuhltPromptMuons', tracks=cms.InputTag('hltGeneralTracks'), dtSegments=cms.InputTag('hltDt4DSegments'),
    cscSegments=cms.InputTag('hltCscSegments'), l1TkMuons=L1, ptMin=cms.double(3.0), l1PtMin=cms.double(2.0), l1DR=cms.double(0.025),
    timeWindow=cms.double(12.5), timeOffsetDT=cms.double(-0.014), timeOffsetCSC=cms.double(-0.174), maxChi2=cms.double(2.04), chi2PtMax=cms.double(200.),
    tables=cms.string('/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-16-z-table/out/tables-scale0.95.txt'))
FIXES = dict(gapScale=1.25, gapEtaMin=0.15, gapEtaMax=0.30, maxChi2L1=2.6)   # lostFixes, his "b" 22 Dec ~05:54 PT; one-station rule left out, his "leave it out" ~06:05 PT
if opts.type2 == 1:   # V3
    process.muhltL3Muons.type2 = cms.bool(True)
    process.muhltL3Muons.type2Tables = cms.string('/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-22-type2/out/type2_tables.txt')
    process.muhltL3Muons.l1SaMuons = cms.VInputTag(cms.InputTag('l1tSAMuonsGmt', 'prompt'), cms.InputTag('l1tSAMuonsGmt', 'displaced'))   # as stored, as the probe ntuples the python read
    process.muhltL3Muons.type2Dump = cms.string(opts.type2Dump)
if opts.lostFixes in (0, 1):   # 0 = the V1 cuts, named since 26 Dec 2026 because the module no longer has defaults for them
    for x, y in (FIXES if opts.lostFixes == 1 else dict(gapScale=1.0, gapEtaMin=0.0, gapEtaMax=0.0, maxChi2L1=2.04)).items():
        setattr(process.muhltL3Muons, x, cms.double(y))
iso = dict(candidates=cms.InputTag('muhltL3Muons'), tracks=cms.InputTag('hltGeneralTracks'), coneDR=cms.double(0.3), trackPtMin=cms.double(0.8), maxDz=cms.double(0.05))
process.muhltIso025 = cms.EDProducer('MuhltTrackIso', cut=cms.double(0.25), **iso)
if opts.rho == 1:   # endcap rule, A. Yagil 21 Dec 2026 "agree": |eta| >= 1.5 track < 0.15 and rho-subtracted HGCAL / pT < 0.738; barrel stays 0.25
    process.muhltIso025.hgcal = cms.InputTag('muhltHgcalIso', 'sumSub')
    process.muhltIso025.endcapEtaMin = cms.double(1.5); process.muhltIso025.endcapCut = cms.double(0.15); process.muhltIso025.hgcalCut = cms.double(0.738)
process.muhltIso040 = cms.EDProducer('MuhltTrackIso', cut=cms.double(0.40), **iso)
OURS = cms.InputTag('muhltL3Muons')


def l3(name):
    return getattr(process, name).clone(inputMuonCollection=OURS, inputCandCollection=OURS)


process.muhltL3fL1TkSingleMu22L3Filtered24Q = l3('hltL3fL1TkSingleMu22L3Filtered24Q')
process.muhltL3crIsoL1TkSingleMu22L3f24QTrkIso0p25 = process.hltL3crIsoL1TkSingleMu22L3f24QL3trkIsoRegionalNewFiltered0p07EcalHcalHgcalTrk.clone(
    CandTag=OURS, DepTag=cms.VInputTag('muhltIso025'), PreviousCandTag='muhltL3fL1TkSingleMu22L3Filtered24Q')
process.muhltL3fL1DoubleMu155fPreFiltered27 = l3('hltL3fL1DoubleMu155fPreFiltered27')
process.muhltL3fL1DoubleMu155fFiltered37 = l3('hltL3fL1DoubleMu155fFiltered37')
process.muhltL3fL1DoubleMu155fPreFiltered8 = l3('hltL3fL1DoubleMu155fPreFiltered8')
process.muhltL3fL1DoubleMu155fFiltered17 = l3('hltL3fL1DoubleMu155fFiltered17')
process.muhltDiMuon178RelTrkIsoFiltered0p4 = process.hltDiMuon178RelTrkIsoFiltered0p4.clone(
    CandTag=OURS, DepTag=cms.VInputTag('muhltIso040'), PreviousCandTag='muhltL3fL1DoubleMu155fPreFiltered8')
process.muhltDiMuon178RelTrkIsoFiltered0p4DzFiltered0p2 = process.hltDiMuon178RelTrkIsoFiltered0p4DzFiltered0p2.clone(
    inputTag1='muhltDiMuon178RelTrkIsoFiltered0p4', inputTag2='muhltDiMuon178RelTrkIsoFiltered0p4', originTag1=cms.VInputTag(OURS), originTag2=cms.VInputTag(OURS))

# HLTRawToDigiSequence as in the release muon paths, so our paths stand alone (until 13:25 PT they used the digis made by the release paths)
reco = process.HLTRawToDigiSequence + process.HLTMuonlocalrecoSequence + process.HLTTrackingSequence + process.muhltL3Muons
# HGCAL isolation in four TOPCLUS depths (A. Yagil 12:44 PT "add such a producer"). TOPCLUS from the hgcal package
# /ceph/users/yagil/shared/topclus/v1-b17cfb1a28b (README there), built into our area. Values only, no cut.
# Cone values are placeholders (0.3 as our track isolation, no veto, no cluster threshold, ET), to be chosen from data.
process.load('RecoTICL.LayerClustering.topclusClusters_cff')
# depth split as the menu (A. Yagil to the HLT menu session 20 Dec, "ok w depth of 8. can fine tune later if needed"): hadronic 2 from
# CE-H layer 8. The hgcal package v1-b17cfb1a28b sets 13; check 2 (13:41 PT) and the 13:34 checks ran with 13.
process.hltHgcalTowerMapESProducer.had2FirstLayer = 8
process.muhltHgcalIso = cms.EDProducer('MuhltHgcalDepthIso', candidates=cms.InputTag('muhltL3Muons'), useEt=cms.bool(True),
    clusters=cms.VInputTag(*[cms.InputTag('hltTopclusPFClusters', d) for d in ('EM1', 'EM2', 'HAD1', 'HAD2')]),
    names=cms.vstring('em1', 'em2', 'had1', 'had2'), drVeto=cms.vdouble(0., 0., 0., 0.), drMax=cms.vdouble(0.3, 0.3, 0.3, 0.3),
    minEnergy=cms.vdouble(-1., -1., -1., -1.), rho=cms.string(''), rhoNames=cms.vstring('EM1', 'EM2', 'HAD1', 'HAD2'),
    rhoScale=cms.vdouble(1., 1., 1., 1.))
hgcIso = process.hltHGCalUncalibRecHit + process.hltHGCalRecHit + process.hltHgcalRecHitTowers + process.hltTopclusPFClusters + process.muhltHgcalIso
if opts.rho == 1:
    # A. Yagil 20 Dec 2026 "go into v1 but make it its own producer". Scales: average pileup-cone ET over tower prediction per depth, even
    # events (studies/iso/2026-12-20-hgcal-depth-iso/out/rho_check.txt).
    if opts.rhoHgcal == 1:
        # hgcal owns the shared tower rho (A. Yagil 21 Dec 2026, "keep pf rho, use muhly tower rho, hgcal owner drop unused calo rho"); exclude empty
        process.load('RecoTICL.LayerClustering.hgcalTowerRho_cfi')
        process.hltHgcalTowerRho = process.hgcalTowerRho.clone()
    else:
        process.load('HLTPileup.TowerRho.hgcalTowerRho_cfi')
        process.hltHgcalTowerRho = process.hgcalTowerRho.clone(exclude=cms.VInputTag('muhltL3Muons'))
    process.muhltHgcalIso.rho = 'hltHgcalTowerRho'
    process.muhltHgcalIso.rhoScale = [1.05, 1.03, 1.11, 1.11]
    hgcIso = process.hltHGCalUncalibRecHit + process.hltHGCalRecHit + process.hltHgcalRecHitTowers + process.hltTopclusPFClusters + process.hltHgcalTowerRho + process.muhltHgcalIso
p = process
p.MUHLT_HLT_IsoMu24_FromL1TkMuon = cms.Path(p.HLTBeginSequence + p.hltSingleTkMuon22L1TkMuonFilter + reco + p.muhltL3fL1TkSingleMu22L3Filtered24Q
    + hgcIso + p.muhltIso025 + p.muhltL3crIsoL1TkSingleMu22L3f24QTrkIso0p25 + p.HLTEndSequence)
p.MUHLT_HLT_Mu37_Mu27_FromL1TkMuon = cms.Path(p.HLTBeginSequence + p.hltDoubleMuon7DZ1p0 + reco + p.muhltL3fL1DoubleMu155fPreFiltered27
    + p.muhltL3fL1DoubleMu155fFiltered37 + p.HLTEndSequence)
p.MUHLT_HLT_Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon = cms.Path(p.HLTBeginSequence + p.hltDoubleTkMuon157L1TkMuonFilter + p.hltDoubleMuon7DZ1p0 + reco
    + p.muhltL3fL1DoubleMu155fPreFiltered8 + p.muhltL3fL1DoubleMu155fFiltered17 + p.muhltIso040 + p.muhltDiMuon178RelTrkIsoFiltered0p4
    + p.muhltDiMuon178RelTrkIsoFiltered0p4DzFiltered0p2 + p.HLTEndSequence)
if opts.morePaths == 1:
    # L3 gaps plan (studies/menu/2026-12-22-l3-gaps/PLAN.md). Type 1 serves every L3 filter (each matches an L1 tracker muon of its seed).
    # The release filters are cloned and pointed at our muons, as for the three paths above. Mu50 and TriMu are muon filters only.
    # IsoMu20 muon leg: our track isolation 0.25 with the HGCAL depth rule (muhltIso025, as our IsoMu24), the release ECAL and HCAL
    # isolation filters left out as in IsoMu24 (A. Yagil 20 Dec, "agree"). The pT 20 and |eta| < 2.1 cuts stay the release filter's.
    # FIXME: the tau leg of MUHLT_ IsoMu20 still runs the release PF, which reads the release L3 muons. Study B (PF on our muons) changes that.
    REL += ['HLT_Mu50_FromL1TkMuon', 'HLT_TriMu_10_5_5_DZ_FromL1TkMuon', 'HLT_IsoMu20_eta2p1_LooseDeepTauPFTauHPS27_eta2p1_CrossL1']
    p.muhltL3fL1TkSingleMu22L3Filtered50Q = l3('hltL3fL1TkSingleMu22L3Filtered50Q')
    p.muhltL3fL1TkTripleMu533PreFiltered555 = l3('hltL3fL1TkTripleMu533PreFiltered555')
    p.muhltL3fL1TkTripleMu533L3Filtered1055 = l3('hltL3fL1TkTripleMu533L3Filtered1055')
    p.muhltL3fL1TkTripleMu533L31055DZFiltered0p2 = p.hltL3fL1TkTripleMu533L31055DZFiltered0p2.clone(   # inputs as the release: the 5,5,5 filter
        inputTag1='muhltL3fL1TkTripleMu533PreFiltered555', inputTag2='muhltL3fL1TkTripleMu533PreFiltered555', originTag1=cms.VInputTag(OURS), originTag2=cms.VInputTag(OURS))
    p.muhltL3fL1TkSingleMu18Filtered20 = l3('hltL3fL1TkSingleMu18Filtered20')
    p.muhltL3crIsoL1TkSingleMu18f20TrkIso0p25 = p.hltL3crIsoL1TkSingleMu22TrkIsoRegionalNewFiltered0p07EcalHcalHgcalTrk.clone(
        CandTag=OURS, DepTag=cms.VInputTag('muhltIso025'), PreviousCandTag='muhltL3fL1TkSingleMu18Filtered20')
    p.MUHLT_HLT_Mu50_FromL1TkMuon = cms.Path(p.HLTBeginSequence + p.hltSingleTkMuon22L1TkMuonFilter + reco + p.muhltL3fL1TkSingleMu22L3Filtered50Q + p.HLTEndSequence)
    p.MUHLT_HLT_TriMu_10_5_5_DZ_FromL1TkMuon = cms.Path(p.HLTBeginSequence + p.hltTripleMuon3DZ1p0 + p.hltTripleMuon3DR0 + reco
        + p.muhltL3fL1TkTripleMu533PreFiltered555 + p.muhltL3fL1TkTripleMu533L3Filtered1055 + p.muhltL3fL1TkTripleMu533L31055DZFiltered0p2 + p.HLTEndSequence)
    leg = p.muhltL3fL1TkSingleMu18Filtered20 + hgcIso + p.muhltIso025 + p.muhltL3crIsoL1TkSingleMu18f20TrkIso0p25
    tau = (p.HLTLocalrecoSequence + p.HLTTICLLocalRecoSequence + p.HLTMuonsSequence + p.HLTParticleFlowSequence + p.HLTAK4PFJetsReconstruction
        + p.hltAK4PFJetsForTaus + p.HLTPFTauHPS + p.HLTHPSDeepTauPFTauSequence + p.hltHpsSelectedPFTauLooseTauWPDeepTau + p.hltHpsPFTau27LooseTauWPDeepTau)
    p.MUHLT_HLT_IsoMu20_eta2p1_LooseDeepTauPFTauHPS27_eta2p1_CrossL1 = cms.Path(p.HLTBeginSequence + p.hltPuppiTauTkMuon4218L1TkFilter + reco + leg + tau + p.HLTEndSequence)
    # the muon leg alone, release and ours, so the leg is compared without the tau leg (the release one is the release path cut before the taus)
    p.LEG_HLT_IsoMu20 = cms.Path(p.HLTBeginSequence + p.hltPuppiTauTkMuon4218L1TkFilter + p.HLTRawToDigiSequence + p.HLTLocalrecoSequence
        + p.HLTTICLLocalRecoSequence + p.HLTTrackingSequence + p.HLTMuonsSequence + p.HLTParticleFlowSequence + p.hltParticleFlowRecHitECALUnseeded
        + p.hltParticleFlowClusterECALUncorrectedUnseeded + p.hltParticleFlowClusterECALUnseeded + p.hltFixedGridRhoFastjetAllCaloForEGamma
        + p.hltPhase2L3MuonCandidates + p.hltPhase2L3MuonsEcalIsodR0p3dRVeto0p000 + p.hltPhase2L3MuonsHcalIsodR0p3dRVeto0p000
        + p.hltPhase2L3MuonsHgcalLCIsodR0p2dRVetoEM0p00dRVetoHad0p02minEEM0p00minEHad0p00 + p.hltL3fL1TkSingleMu18Filtered20
        + p.hltL3crIsoL1TkSingleMu22EcalIso0p41 + p.hltL3crIsoL1TkSingleMu22HcalIso0p40 + p.hltL3crIsoL1TkSingleMu22HgcalIso4p70
        + p.HLTPhase2L3MuonGeneralTracksSequence + p.hltPhase2L3MuonsTrkIsoRegionalNewdR0p3dRVeto0p005dz0p25dr0p20ChisqInfPtMin0p0Cut0p07
        + p.hltL3crIsoL1TkSingleMu22TrkIsoRegionalNewFiltered0p07EcalHcalHgcalTrk + p.HLTEndSequence)
    p.MUHLT_LEG_HLT_IsoMu20 = cms.Path(p.HLTBeginSequence + p.hltPuppiTauTkMuon4218L1TkFilter + reco + leg + p.HLTEndSequence)
MINE = ['MUHLT_' + x for x in REL]

# schedule: the GT paths of the driver (Phase2L1GT* and the p* seeds), the release paths, ours
keep = [x for x in process.schedule if x.label_().startswith('Phase2L1GT') or (x.label_().startswith('p') and not x.label_().startswith('pathN'))]
p.muhltFixL1 = cms.Path(p.muhltStubsGmtFix + p.muhltTkMuonsGmtFix)
if opts.rho == 1 and opts.rhoAll == 1:
    # identity test for hgcal (HLT menu session request, 21 Dec 2026 07:3x PT): path-independent rho, run in every event
    process.hltHgcalTowerRho.exclude = cms.VInputTag()
    p.muhltRhoAll = cms.Path(p.HLTBeginSequence + p.hltHgcalDigis + p.hltHGCalUncalibRecHit + p.hltHGCalRecHit + p.hltHgcalRecHitTowers + p.hltTopclusPFClusters + p.hltHgcalTowerRho)
    keep = keep + [p.muhltRhoAll]
if opts.fixVariants == 1:   # 21 Dec 2026, fake cost of the lost-muon fixes. Values to scan, his to choose: gap scale at 0.15 <= |eta| < 0.30, chi2 for L1-matched, one station with L1 above |eta|
    V = dict(fxBase={}, fxGap125=dict(gapScale=1.25), fxGap150=dict(gapScale=1.5), fxChi26=dict(maxChi2L1=2.6), fxChi30=dict(maxChi2L1=3.0),
             fxOne124=dict(oneStationL1EtaMin=1.24), fxOne21=dict(oneStationL1EtaMin=2.1), fxAll=dict(gapScale=1.25, maxChi2L1=2.6, oneStationL1EtaMin=1.24))
    for k, v in V.items():
        m = process.muhltL3Muons.clone(**{x: cms.double(y) for x, y in {**dict(gapScale=1.0, gapEtaMin=0.0, gapEtaMax=0.0, maxChi2L1=2.04, oneStationL1EtaMin=99.0), **v}.items()})   # each version from the V1 rule, whatever lostFixes is
        if 'gapScale' in v:
            m.gapEtaMin = cms.double(0.15); m.gapEtaMax = cms.double(0.30)
        setattr(process, k, m)
    fx = cms.Sequence(process.fxBase)
    for k in list(V)[1:]:
        fx += getattr(process, k)
    process.muhltFixVariants = cms.Path(process.HLTRawToDigiSequence + process.HLTMuonlocalrecoSequence + process.HLTTrackingSequence + fx)
if opts.type2All == 1:   # V3 check: muhltL3Muons in every event, not only behind the L1 seeds of the paths
    process.muhltAllEvents = cms.Path(process.HLTRawToDigiSequence + process.HLTMuonlocalrecoSequence + process.HLTTrackingSequence + process.muhltL3Muons)
process.out = cms.OutputModule('PoolOutputModule', fileName=cms.untracked.string(opts.rootOut), outputCommands=cms.untracked.vstring(
    'drop *', 'keep edmTriggerResults_*_*_*', 'keep *_l1tGTAlgoBlockProducer_*_*', 'keep *_muhltL3Muons_*_*', 'keep recoMuons_fx*_*_*', 'keep *_fx*_l1_*', 'keep *_muhltIso025_*_*',
    'keep *_muhltIso040_*_*', 'keep *_muhltHgcalIso_*_*', 'keep *_hltHgcalTowerRho_*_*', 'keep *_hltPhase2L3Muons_*_*', 'keep *_hltPhase2L3MuonCandidates_*_*', 'keep *_muhltTkMuonsGmtFix_*_*',
    'keep *_hltTriggerSummaryAOD_*_*', 'keep *_genParticles_*_*'))
if opts.keepTopclus == 1:
    process.out.outputCommands += ['keep recoPFClusters_hltTopclusPFClusters_EM1_*', 'keep recoPFClusters_hltTopclusPFClusters_EM2_*',
                                   'keep recoPFClusters_hltTopclusPFClusters_HAD1_*', 'keep recoPFClusters_hltTopclusPFClusters_HAD2_*']
if opts.debugKeep == 1:
    process.out.outputCommands += ['keep *_hltTopclusPFClusters_*_*', 'keep *_hltHbhereco_*_*', 'keep *_hltParticleFlowClusterHCAL_*_*', 'keep *_hltParticleFlowClusterHBHE_*_*',
                                   'keep *_hltPhase2L3MuonsHcalIso*_*_*', 'keep *_hltPhase2L3MuonsEcalIso*_*_*', 'keep *_hltParticleFlowRecHitHBHE_*_*']
if opts.testDepthIso == 1:   # producer runs in the release IsoMu24 path right after the release ECAL isolation; decisions unchanged
    process.muhltDepthIsoTest = cms.EDProducer('MuhltHgcalDepthIso', candidates=cms.InputTag('hltPhase2L3MuonCandidates'), useEt=cms.bool(True),
        clusters=cms.VInputTag('hltParticleFlowClusterECALUnseeded'), names=cms.vstring('ecal'), drVeto=cms.vdouble(0.), drMax=cms.vdouble(0.3), minEnergy=cms.vdouble(-1.), rho=cms.string(''))   # no rho subtraction in the test (parameter required since 20 Dec 18:06)
    process.HLT_IsoMu24_FromL1TkMuon.replace(process.hltPhase2L3MuonsEcalIsodR0p3dRVeto0p000, process.hltPhase2L3MuonsEcalIsodR0p3dRVeto0p000 + process.muhltDepthIsoTest)
    process.out.outputCommands += ['keep *_muhltDepthIsoTest_*_*', 'keep *_hltPhase2L3MuonsEcalIso*_*_*']
process.outPath = cms.EndPath(process.out)
process.schedule = cms.Schedule(*([p.muhltFixL1] + keep + [getattr(p, x) for x in REL] + [getattr(p, x) for x in MINE] + ([p.LEG_HLT_IsoMu20, p.MUHLT_LEG_HLT_IsoMu20] if opts.morePaths == 1 else []) + ([p.muhltFixVariants] if opts.fixVariants == 1 else []) + ([p.muhltAllEvents] if opts.type2All == 1 else []) + [p.outPath]))
# the GT emulation reads the GMT tracker muons; with fixL1=1 everything that names l1tTkMuonsGmt is pointed to the fixed ones
n = []
if opts.fixL1 == 1:
    for lab in list(process.producers_().keys()) + list(process.filters_().keys()):
        if lab.startswith('muhltStubsGmtFix') or lab.startswith('muhltTkMuonsGmtFix'):
            continue
        repoint(getattr(process, lab), lab + '.', n)
print('muhlt fixL1', opts.fixL1, 'repointed', len(n), ':', n)
process.options.wantSummary = True   # per-module pass counts in the log (TrigReport)
process.load('FWCore.MessageService.MessageLogger_cfi')
process.MessageLogger.cerr.FwkReport.reportEvery = 20
process.prune()
