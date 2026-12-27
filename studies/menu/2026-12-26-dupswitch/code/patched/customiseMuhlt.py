"""HLT menu session, 22 Dec 2026. muhlt's muon chain (its replacement for today's L3 muons) in the menu.
A. Yagil 21 Dec 13:3x "a" to merging muhlt's chain into the menu (the menu session does it); 22 Dec ~06:25 PT "go w muhlt".
Muon settings as decided 22 Dec: lostFixes=1 (gapScale 1.25 at 0.15 <= |eta| < 0.30, maxChi2L1 2.6, one-station rule left out,
his "b" ~05:54 and "leave it out" ~06:05), rho=1 (endcap rule with the rho-subtracted HGCAL isolation), fixL1=0 (L1 as stored).
Code: Muhlt/PromptMuons, Muhlt/TrackIso from csa28-muhlt c4416d2 (demo-dev branch hltmenu-muhlt), Muhlt/HgcalDepthIso already in the area
(identical to c4416d2). Modules and paths copied from muhlt's studies/menu/2026-12-20-v1/code/menu_cfg.py at c4416d2.

Shared menu modules reused (not defined again here): hltHgcalRecHitTowers and its tower map (had2FirstLayer 8, as menu_cfg.py sets),
hltTopclusPFClusters (iso/customiseDepthIso.py, same settings as hgcal's topclusClusters_cff.py), hltHgcalTowerRho (customiseDepthIsoRho,
hgcal's hgcalTowerRho_cfi, exclude empty, as menu_cfg.py with rhoHgcal=1). So HM_ISO and HM_ISORHO must be on, else this stops.
New modules: muhltL3Muons, muhltIso025, muhltIso040, muhltHgcalIso (muhltHgcalIso reads muhltL3Muons; the menu's muhltHgcalDepthIso on
today's muon candidates stays as it is) and the seven cloned filters below.

mode "add": the three MUHLT_<release path> paths are added at the end of the schedule beside the release paths, which are unchanged.
mode "switch": the three release paths get the module sequence of the MUHLT_ paths under their own names (no MUHLT_ paths).
Nothing else in the menu changes: other paths, PF, PUPPI and the other readers of today's L3 muons keep today's chain."""
import os
import FWCore.ParameterSet.Config as cms

REL = ['HLT_IsoMu24_FromL1TkMuon', 'HLT_Mu37_Mu27_FromL1TkMuon', 'HLT_Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon']
# FIXME: the momentum-scale tables live in the muhlt thread's exchange area (another thread's area); kept as menu_cfg.py has it.
TABLES = '/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-16-z-table/out/tables-scale0.95.txt'
# 26 Dec 2026 (interface check L7, muhlt ffb6fe4): areas with muhlt's ffb6fe4 library (demo-int) carry a byte copy (sha256 664d3265) in the
# package and read it as a FileInPath. Older areas (demo-dev) read only an absolute path, so the package path is used only where the file exists.
_TABLES_PKG = 'Muhlt/PromptMuons/data/tables-scale0.95.txt'
if os.path.exists(os.path.join(os.environ.get('CMSSW_BASE', ''), 'src', _TABLES_PKG)):
    TABLES = _TABLES_PKG
print('customiseMuhlt: tables %s' % TABLES)
FIXES = dict(gapScale=1.25, gapEtaMin=0.15, gapEtaMax=0.30, maxChi2L1=2.6)   # lostFixes=1
OURS = cms.InputTag('muhltL3Muons')
REL_M1 = ['HLT_Mu50_FromL1TkMuon', 'HLT_TriMu_10_5_5_DZ_FromL1TkMuon', 'HLT_IsoMu20_eta2p1_LooseDeepTauPFTauHPS27_eta2p1_CrossL1']
# PF muon inputs (muon readers list, muhlt/l3-readers-v1.md, PF_ENTRY lines): module, parameter path
PF_INPUTS = [('hltPfTrack', 'MuColl'), ('hltParticleFlowBlock', 'elementImporters[1].muonSrc'), ('hltParticleFlowTmpBarrel', 'muons'),
             ('hltPfTICL', 'muonSrc'), ('hltTiclCandidate', 'muons'), ('hltTopclusCharged', 'muons'), ('hltTopclusSubtractTracks', 'muons')]


def _modules(process, m1=False):
    p = process
    tm = p.es_producers_()['hltHgcalTowerMapESProducer']
    if tm.had2FirstLayer.value() != 8:
        raise RuntimeError('customiseMuhlt: tower map had2FirstLayer is %d, menu_cfg.py uses 8' % tm.had2FirstLayer.value())
    for need in ('hltHgcalRecHitTowers', 'hltTopclusPFClusters', 'hltHgcalTowerRho'):
        if not hasattr(p, need):
            raise RuntimeError('customiseMuhlt: needs the menu module %s (HM_ISO and HM_ISORHO on)' % need)
    # FIXME: fixL1=0, the L1 tracker muons as stored (l1tTkMuonsGmt). menu_cfg.py's fixL1=1 (GMT remade with the barrel stub eta fix,
    # L1Trigger/Phase2L1GMT in muhlt's build area) is not integrated.
    p.muhltL3Muons = cms.EDProducer('MuhltPromptMuons', tracks=cms.InputTag('hltGeneralTracks'), dtSegments=cms.InputTag('hltDt4DSegments'),
        cscSegments=cms.InputTag('hltCscSegments'), l1TkMuons=cms.InputTag('l1tTkMuonsGmt'), ptMin=cms.double(3.0), l1PtMin=cms.double(2.0),
        l1DR=cms.double(0.025), timeWindow=cms.double(12.5), timeOffsetDT=cms.double(-0.014), timeOffsetCSC=cms.double(-0.174),
        maxChi2=cms.double(2.04), chi2PtMax=cms.double(200.), tables=cms.string(TABLES))
    for x, y in FIXES.items():
        setattr(p.muhltL3Muons, x, cms.double(y))
    # 23 Dec 2026, his "lets test and compare w earlier result" (11:1x PT): HM_MUHLTTYPE2=1 turns on type 2 (his 22 Dec 06:18 "I would keep it on
    # as it is meant as a recovery pass."). type2Tables and l1SaMuons (as stored, not repointed by HM_FIXL1) from muhltL3Muons_cfi. Off by default.
    if os.environ.get('HM_MUHLTTYPE2') == '1':
        from Muhlt.PromptMuons.muhltL3Muons_cfi import muhltL3Muons as _cfi
        p.muhltL3Muons.type2 = cms.bool(True)
        p.muhltL3Muons.type2Tables = cms.string(_cfi.type2Tables.value())
        p.muhltL3Muons.l1SaMuons = cms.VInputTag(*_cfi.l1SaMuons)
    # 26 Dec 2026 17:12, his "yes" to the duplicate link rule as a switch (his 15:59 "that is the best metric IMO"): HM_MUHLTONEPERL1=1 keeps one
    # muon per L1 tracker muon, the track with the better link to the muon segments, more hits only on a tie. Off by default.
    one = os.environ.get('HM_MUHLTONEPERL1', '0')
    if one not in ('', '0', '1'):
        raise RuntimeError('customiseMuhlt: HM_MUHLTONEPERL1 must be unset, 0 or 1, got %r' % one)
    if one == '1':
        from Muhlt.PromptMuons.muhltL3Muons_cfi import muhltL3Muons as _cfi1
        if not hasattr(_cfi1, 'oneMuonPerL1'):   # an older library would ignore the option without a message
            raise RuntimeError('customiseMuhlt: HM_MUHLTONEPERL1 needs the muhlt library of csa28-muhlt ffb6fe4, this area has an older one')
        p.muhltL3Muons.oneMuonPerL1 = cms.bool(True)
    iso = dict(candidates=OURS, tracks=cms.InputTag('hltGeneralTracks'), coneDR=cms.double(0.3), trackPtMin=cms.double(0.8), maxDz=cms.double(0.05))
    p.muhltIso025 = cms.EDProducer('MuhltTrackIso', cut=cms.double(0.25), **iso)
    # endcap rule (rho=1): |eta| >= 1.5 track < 0.15 and rho-subtracted HGCAL / pT < 0.738; barrel stays 0.25
    p.muhltIso025.hgcal = cms.InputTag('muhltHgcalIso', 'sumSub')
    p.muhltIso025.endcapEtaMin = cms.double(1.5)
    p.muhltIso025.endcapCut = cms.double(0.15)
    p.muhltIso025.hgcalCut = cms.double(0.738)
    p.muhltIso040 = cms.EDProducer('MuhltTrackIso', cut=cms.double(0.40), **iso)
    p.muhltHgcalIso = cms.EDProducer('MuhltHgcalDepthIso', candidates=OURS, useEt=cms.bool(True),
        clusters=cms.VInputTag(*[cms.InputTag('hltTopclusPFClusters', d) for d in ('EM1', 'EM2', 'HAD1', 'HAD2')]),
        names=cms.vstring('em1', 'em2', 'had1', 'had2'), drVeto=cms.vdouble(0., 0., 0., 0.), drMax=cms.vdouble(0.3, 0.3, 0.3, 0.3),
        minEnergy=cms.vdouble(-1., -1., -1., -1.), rho=cms.string('hltHgcalTowerRho'), rhoNames=cms.vstring('EM1', 'EM2', 'HAD1', 'HAD2'),
        rhoScale=cms.vdouble(1.05, 1.03, 1.11, 1.11))

    def l3(name):
        return getattr(p, name).clone(inputMuonCollection=OURS, inputCandCollection=OURS)

    p.muhltL3fL1TkSingleMu22L3Filtered24Q = l3('hltL3fL1TkSingleMu22L3Filtered24Q')
    p.muhltL3crIsoL1TkSingleMu22L3f24QTrkIso0p25 = p.hltL3crIsoL1TkSingleMu22L3f24QL3trkIsoRegionalNewFiltered0p07EcalHcalHgcalTrk.clone(
        CandTag=OURS, DepTag=cms.VInputTag('muhltIso025'), PreviousCandTag='muhltL3fL1TkSingleMu22L3Filtered24Q')
    p.muhltL3fL1DoubleMu155fPreFiltered27 = l3('hltL3fL1DoubleMu155fPreFiltered27')
    p.muhltL3fL1DoubleMu155fFiltered37 = l3('hltL3fL1DoubleMu155fFiltered37')
    p.muhltL3fL1DoubleMu155fPreFiltered8 = l3('hltL3fL1DoubleMu155fPreFiltered8')
    p.muhltL3fL1DoubleMu155fFiltered17 = l3('hltL3fL1DoubleMu155fFiltered17')
    p.muhltDiMuon178RelTrkIsoFiltered0p4 = p.hltDiMuon178RelTrkIsoFiltered0p4.clone(
        CandTag=OURS, DepTag=cms.VInputTag('muhltIso040'), PreviousCandTag='muhltL3fL1DoubleMu155fPreFiltered8')
    p.muhltDiMuon178RelTrkIsoFiltered0p4DzFiltered0p2 = p.hltDiMuon178RelTrkIsoFiltered0p4DzFiltered0p2.clone(
        inputTag1='muhltDiMuon178RelTrkIsoFiltered0p4', inputTag2='muhltDiMuon178RelTrkIsoFiltered0p4',
        originTag1=cms.VInputTag(OURS), originTag2=cms.VInputTag(OURS))

    # FIXME: the menu's own HLTRawToDigiSequence, HLTMuonlocalrecoSequence, HLTTrackingSequence and HGCAL rechits/towers (HLT:75e33_timing
    # base with the menu's customises); muhlt validated on its HLT:75e33 driver. Config check 22 Dec 06:4x: the 92 modules and sequences in
    # the MUHLT_ paths and the tower map dump to the same text as in muhlt's menu_cfg.py (fixL1=0, rho=1, lostFixes=1). Conditions and
    # ES producers other than the tower map were not compared. The known-answer run checks that they give the same muons.
    reco = p.HLTRawToDigiSequence + p.HLTMuonlocalrecoSequence + p.HLTTrackingSequence + p.muhltL3Muons
    hgcIso = p.hltHGCalUncalibRecHit + p.hltHGCalRecHit + p.hltHgcalRecHitTowers + p.hltTopclusPFClusters + p.hltHgcalTowerRho + p.muhltHgcalIso
    seqs = {}
    if m1:
        # M1, 22 Dec 2026 (A. Yagil "can we do M1 and then add caloiso?"). Copied from muhlt's menu_cfg.py morePaths=1 (csa28-muhlt acf01ba),
        # checked by muhlt on ZMM 82 and MinBias 100 events (Mu50 8 = 8, TriMu 0 = 0, IsoMu20 0 vs 1 from the missing calo isolation, NOT CHECKED
        # by a blind reader). IsoMu20 muon leg: track isolation 0.25 with the HGCAL depth rule, no ECAL/HCAL isolation (as IsoMu24, 20 Dec "agree").
        # FIXME: calo isolation comes back later (his "M2", 22 Dec 21:4x), design note in muhlt's studies/iso/2026-12-22-calo-iso-design.
        p.muhltL3fL1TkSingleMu22L3Filtered50Q = l3('hltL3fL1TkSingleMu22L3Filtered50Q')
        p.muhltL3fL1TkTripleMu533PreFiltered555 = l3('hltL3fL1TkTripleMu533PreFiltered555')
        p.muhltL3fL1TkTripleMu533L3Filtered1055 = l3('hltL3fL1TkTripleMu533L3Filtered1055')
        p.muhltL3fL1TkTripleMu533L31055DZFiltered0p2 = p.hltL3fL1TkTripleMu533L31055DZFiltered0p2.clone(
            inputTag1='muhltL3fL1TkTripleMu533PreFiltered555', inputTag2='muhltL3fL1TkTripleMu533PreFiltered555',
            originTag1=cms.VInputTag(OURS), originTag2=cms.VInputTag(OURS))
        p.muhltL3fL1TkSingleMu18Filtered20 = l3('hltL3fL1TkSingleMu18Filtered20')
        p.muhltL3crIsoL1TkSingleMu18f20TrkIso0p25 = p.hltL3crIsoL1TkSingleMu22TrkIsoRegionalNewFiltered0p07EcalHcalHgcalTrk.clone(
            CandTag=OURS, DepTag=cms.VInputTag('muhltIso025'), PreviousCandTag='muhltL3fL1TkSingleMu18Filtered20')
        tau = (p.HLTLocalrecoSequence + p.HLTTICLLocalRecoSequence + p.HLTMuonsSequence + p.HLTParticleFlowSequence + p.HLTAK4PFJetsReconstruction
            + p.hltAK4PFJetsForTaus + p.HLTPFTauHPS + p.HLTHPSDeepTauPFTauSequence + p.hltHpsSelectedPFTauLooseTauWPDeepTau + p.hltHpsPFTau27LooseTauWPDeepTau)
        seqs = {
            REL_M1[0]: p.HLTBeginSequence + p.hltSingleTkMuon22L1TkMuonFilter + reco + p.muhltL3fL1TkSingleMu22L3Filtered50Q + p.HLTEndSequence,
            REL_M1[1]: p.HLTBeginSequence + p.hltTripleMuon3DZ1p0 + p.hltTripleMuon3DR0 + reco + p.muhltL3fL1TkTripleMu533PreFiltered555
                + p.muhltL3fL1TkTripleMu533L3Filtered1055 + p.muhltL3fL1TkTripleMu533L31055DZFiltered0p2 + p.HLTEndSequence,
            REL_M1[2]: p.HLTBeginSequence + p.hltPuppiTauTkMuon4218L1TkFilter + reco + p.muhltL3fL1TkSingleMu18Filtered20 + hgcIso + p.muhltIso025
                + p.muhltL3crIsoL1TkSingleMu18f20TrkIso0p25 + tau + p.HLTEndSequence,
        }
    return {**seqs,
        REL[0]: p.HLTBeginSequence + p.hltSingleTkMuon22L1TkMuonFilter + reco + p.muhltL3fL1TkSingleMu22L3Filtered24Q
            + hgcIso + p.muhltIso025 + p.muhltL3crIsoL1TkSingleMu22L3f24QTrkIso0p25 + p.HLTEndSequence,
        REL[1]: p.HLTBeginSequence + p.hltDoubleMuon7DZ1p0 + reco + p.muhltL3fL1DoubleMu155fPreFiltered27
            + p.muhltL3fL1DoubleMu155fFiltered37 + p.HLTEndSequence,
        REL[2]: p.HLTBeginSequence + p.hltDoubleTkMuon157L1TkMuonFilter + p.hltDoubleMuon7DZ1p0 + reco
            + p.muhltL3fL1DoubleMu155fPreFiltered8 + p.muhltL3fL1DoubleMu155fFiltered17 + p.muhltIso040 + p.muhltDiMuon178RelTrkIsoFiltered0p4
            + p.muhltDiMuon178RelTrkIsoFiltered0p4DzFiltered0p2 + p.HLTEndSequence,
    }


def _pf(process):
    """PF reads muhlt's global-fit muons (HM_MUHLTPF=1). 22 Dec 2026, A. Yagil "go with the integration build and study B with MET on QCD".
    muhltGlobalMuons: Muhlt/GlobalFit V5 cfi from csa28-muhlt 7e50429, the config of muhlt's full-ZMM PF test (barrel PF muon 701 = 701 of 845
    against the release, endcap 745 = 745 of 747, blind recompute 22 Dec 18:12). Both muhlt modules are put at the front of
    HLTParticleFlowSequence, so they run on the PF paths only (26 Dec 2026). The release L3 muons keep running for their other readers.
    Its effect on jets, MET and taus is study B (not measured yet)."""
    p = process
    from Muhlt.GlobalFit.muhltGlobalMuons_cfi import muhltGlobalMuons
    p.muhltGlobalMuons = muhltGlobalMuons.clone()
    # 23 Dec 2026 (his 07:40 "store it in the muon object so PF can use it", 09:00/09:01 calo compatibility on after the blind check): HM_MUHLTISO=1
    # fills the release R03 isolation (V6), HM_MUHLTCALO=1 the calo energy and compatibility (V7). Both off by default (= V5 output).
    p.muhltGlobalMuons.fillIsolation = cms.bool(os.environ.get('HM_MUHLTISO') == '1')
    p.muhltGlobalMuons.fillCaloCompatibility = cms.bool(os.environ.get('HM_MUHLTCALO') == '1')
    # 26 Dec 2026, interface check H6: both modules go to the front of HLTParticleFlowSequence, so they run only on paths that run PF. Before, they sat
    # after hltPhase2L3Muons in every sequence that holds it, which put them on the release TriMu and Mu50 paths too, without tracks or a reader.
    p.HLTParticleFlowSequence.insert(0, p.muhltL3Muons + p.muhltGlobalMuons)
    done = ['muhltL3Muons and muhltGlobalMuons at the front of HLTParticleFlowSequence']
    for mod, par in PF_INPUTS:
        if not hasattr(p, mod):
            if mod == 'hltTopclusSubtractTracks':   # S7 only
                continue
            raise RuntimeError('customiseMuhlt: PF module %s not in the menu' % mod)
        obj = getattr(p, mod)
        parts = par.replace(']', '').split('.')
        for x in parts[:-1]:
            if '[' in x:
                a, i = x.split('[')
                obj = getattr(obj, a)[int(i)]
            else:
                obj = getattr(obj, x)
        old = getattr(obj, parts[-1]).value()
        if old not in ('hltPhase2L3Muons', ):
            raise RuntimeError('customiseMuhlt: %s.%s reads %r, expected hltPhase2L3Muons' % (mod, par, old))
        setattr(obj, parts[-1], cms.InputTag('muhltGlobalMuons'))
        done.append('%s.%s: hltPhase2L3Muons -> muhltGlobalMuons' % (mod, par))
    return done


# 23 Dec 2026 11:49 PT, his "go w A" (remove the 39 unused modules of today's L3 muon chain, then a short run to check no path decision changes).
# HM_MUHLTDROPOLD=1 removes them from every path, end path, sequence and task. Off by default. List: muhlt's scan
# ~/csa28/exchange/muhlt/studies/menu/2026-12-23-switch-all/ANSWER.md section 4 (out/dead_t2off.txt, 39 UNREAD of HLTMuonsSequence's 47).
# The module definitions stay in the process (on no path, so they are not built). Needs mode switch, M1 and PF (else today's muons still have readers).
# FIXME open: muhltHgcalDepthIso (on no path) still reads hltPhase2L3MuonCandidates, left as it is (ANSWER.md section 5).
DROPOLD = ['hltPhase2L3Muons', 'hltIter2Phase2L3FromL1TkMuonPixelSeeds', 'hltIter0Phase2L3FromL1TkMuonPixelSeedsFromPixelTracks', 'hltIter2Phase2L3FromL1TkMuonPixelSeedsFiltered', 'hltIter0Phase2L3FromL1TkMuonTrackCutClassifier', 'hltIter2Phase2L3FromL1TkMuonTrackCutClassifier', 'hltPhase2L3GlbMuon', 'hltIter0Phase2L3FromL1TkMuonTrackSelectionHighPurity', 'hltIter0Phase2L3FromL1TkMuonCtfWithMaterialTracks', 'hltPhase2L3OIMuonTrackSelectionHighPurity', 'hltPhase2L3FromL1TkMuonPixelTracks', 'hltL2MuonsFromL1TkMuon', 'hltIter2Phase2L3FromL1TkMuonMerged', 'hltPhase2L3MuonCandidates', 'hltIter2Phase2L3FromL1TkMuonClustersRefRemoval', 'hltPhase2L3OISeedsFromL2Muons', 'hltPhase2L3OITrackCandidates', 'hltPhase2L3FromL1TkMuonPixelLayerQuadruplets', 'hltPhase2L3OIMuCtfWithMaterialTracks', 'hltIter2Phase2L3FromL1TkMuonPixelHitDoublets', 'hltPhase2L3FromL1TkMuonPixelTracksHitQuadruplets', 'hltPhase2L3MuonFilter', 'hltIter2Phase2L3FromL1TkMuonTrackSelectionHighPurity', 'hltPhase2L3FromL1TkMuonPixelTracksTrackingRegions', 'hltPhase2L3FromL1TkMuonPixelTracksHitDoublets', 'hltPhase2L3FromL1TkMuonPixelVertices', 'hltPhase2L3MuonsNoID', 'hltIter0Phase2L3FromL1TkMuonCkfTrackCandidates', 'hltPhase2L3MuonMerged', 'hltPhase2L3OIMuonTrackCutClassifier', 'hltIter2Phase2L3FromL1TkMuonPixelClusterCheck', 'hltIter2Phase2L3FromL1TkMuonCkfTrackCandidates', 'hltIter2Phase2L3FromL1TkMuonCtfWithMaterialTracks', 'hltPhase2L3FromL1TkMuonTrimmedPixelVertices', 'hltIter2Phase2L3FromL1TkMuonMaskedMeasurementTrackerEvent', 'hltIter2Phase2L3FromL1TkMuonPixelHitTriplets', 'hltL2MuonSeedsFromL1TkMuon', 'hltIter2Phase2L3FromL1TkMuonPixelLayerTriplets', 'hltRpcRecHits']


def _dropold(process):
    p = process
    drop = [getattr(p, l) for l in DROPOLD if hasattr(p, l)]
    missing = [l for l in DROPOLD if not hasattr(p, l)]
    if missing:
        raise RuntimeError('customiseMuhlt: HM_MUHLTDROPOLD modules not in the menu: %s' % missing)
    holders = list(p.sequences_().values()) + list(p.paths_().values()) + list(p.endpaths_().values()) + list(p.tasks_().values())
    if hasattr(p, 'conditionaltasks_'):
        holders += list(p.conditionaltasks_().values())
    n = 0
    for h in holders:
        for m in drop:
            while h.remove(m):
                n += 1
    # check: none of them is left anywhere (visit sees through nested sequences and tasks)
    class _V(object):
        def __init__(self): self.hit = set()
        def enter(self, v):
            if hasattr(v, 'label_') and isinstance(v, (cms.EDProducer, cms.EDFilter)) and v.hasLabel_() and v.label_() in DROPOLD: self.hit.add(v.label_())
        def leave(self, v): pass
    v = _V()
    for h in holders:
        h.visit(v)
    if v.hit:
        raise RuntimeError('customiseMuhlt: HM_MUHLTDROPOLD left %s' % sorted(v.hit))
    return ['HM_MUHLTDROPOLD: %d of today\'s L3 muon modules removed, %d removals from paths, sequences and tasks' % (len(drop), n)]


# 26 Dec 2026 16:0x, his "yes, put both into S7 and drop the modules" (muhlt 15:57 proposal): with HM_MUHLTR03 nothing in
# HLT_IsoMu24_FromL1TkMuon reads the HGCal modules that fed muhltHgcalIso, so they leave that path only. Other paths keep them.
# copyAndExclude leaves shared sequences untouched. Stops if any module left on the path still reads one of them.
ISOMU24_HGCAL_UNUSED = ['hltHGCalUncalibRecHit', 'hltHGCalRecHit', 'hltHgcalRecHitTowers', 'hltTopclusPFClusters', 'hltHgcalTowerRho']


def _reads(pset, labels):
    found = set()
    for name in pset.parameterNames_():
        v = getattr(pset, name)
        if isinstance(v, cms.InputTag):
            if v.getModuleLabel() in labels: found.add(v.getModuleLabel())
        elif isinstance(v, cms.VInputTag):
            for t in v:
                lab = t.getModuleLabel() if isinstance(t, cms.InputTag) else str(t).split(':')[0]
                if lab in labels: found.add(lab)
        elif isinstance(v, cms.string):
            if v.value() in labels: found.add(v.value())
        elif isinstance(v, cms.PSet):
            found |= _reads(v, labels)
        elif isinstance(v, cms.VPSet):
            for p in v: found |= _reads(p, labels)
    return found


def _dropIsoMu24Hgcal(process):
    name = 'HLT_IsoMu24_FromL1TkMuon'
    old = getattr(process, name)
    present = [m for m in ISOMU24_HGCAL_UNUSED if m in old.moduleNames()]
    if present != ISOMU24_HGCAL_UNUSED:
        raise RuntimeError('customiseMuhlt: %s holds only %s of %s' % (name, present, ISOMU24_HGCAL_UNUSED))
    new = old.copyAndExclude([getattr(process, m) for m in ISOMU24_HGCAL_UNUSED])
    left = set(new.moduleNames()) & set(ISOMU24_HGCAL_UNUSED)
    readers = {m: _reads(getattr(process, m), ISOMU24_HGCAL_UNUSED) for m in new.moduleNames() if hasattr(process, m)}
    readers = {m: r for m, r in readers.items() if r}
    if left or readers:
        raise RuntimeError('customiseMuhlt: %s after the drop still has %s, readers %s' % (name, sorted(left), readers))
    idx = [i for i, p in enumerate(process.schedule) if p is old]
    setattr(process, name, new)
    for i in idx: process.schedule[i] = new
    return ['%s: %d HGCal modules with no reader left the path (HM_MUHLTR03)' % (name, len(ISOMU24_HGCAL_UNUSED))]


def customiseMuhlt(process, mode, m1=False, pf=False):
    if mode not in ('add', 'switch'):
        raise RuntimeError('customiseMuhlt: mode must be add or switch, got %r' % mode)
    if os.environ.get('HM_MUHLTDROPOLD') == '1' and mode == 'add':
        raise RuntimeError('customiseMuhlt: HM_MUHLTDROPOLD needs mode switch')
    # 26 Dec 2026, interface check M7: mode add returns before the R03 block, so HM_MUHLTR03 was ignored without a message. Stop instead.
    if os.environ.get('HM_MUHLTR03') == '1' and mode == 'add':
        raise RuntimeError('customiseMuhlt: HM_MUHLTR03 needs mode switch')
    # 26 Dec 2026, his "yes to all five rows" (muon order: Mu50 now, then isolation, then the IsoMu20 leg, TriMu after muhlt's duplicate
    # fix). HM_MUHLTM1 picks the subset: 'mu50', 'mu50,isomu20', or '1' (all three). Unknown values stop.
    M1_SETS = {'mu50': [REL_M1[0]], 'mu50,isomu20': [REL_M1[0], REL_M1[2]], '1': list(REL_M1)}
    if m1 in (False, None, '', '0'):
        m1paths = []
    elif m1 is True:
        m1paths = list(REL_M1)
    elif m1 in M1_SETS:
        m1paths = M1_SETS[m1]
    else:
        raise RuntimeError('customiseMuhlt: HM_MUHLTM1 must be unset, 0, mu50, mu50,isomu20 or 1, got %r' % (m1,))
    m1 = bool(m1paths)
    rel = REL + m1paths
    for name in rel:
        if not hasattr(process, name):
            raise RuntimeError('customiseMuhlt: release path %s not in the menu' % name)
        # 26 Dec 2026, interface check H1: the path is rebuilt from the release tau modules, which would silently undo tauhlt's L1-seeded taus
        if mode == 'switch' and 'tauhltL1SeededPFJets' in getattr(process, name).moduleNames():
            raise RuntimeError('customiseMuhlt: %s already holds tauhltL1SeededPFJets, call customiseMuhlt before the L1-seeded taus' % name)
    if not pf and (os.environ.get('HM_MUHLTISO') == '1' or os.environ.get('HM_MUHLTCALO') == '1'):
        raise RuntimeError('customiseMuhlt: HM_MUHLTISO and HM_MUHLTCALO act on muhltGlobalMuons, which exists only with HM_MUHLTPF=1')
    seqs = _modules(process, m1)
    done = _pf(process) if pf else []
    done.append('muhltL3Muons type2 %s' % (process.muhltL3Muons.type2.value() if hasattr(process.muhltL3Muons, 'type2') else 'absent (off)'))
    done.append('muhltL3Muons oneMuonPerL1 %s' % (process.muhltL3Muons.oneMuonPerL1.value() if hasattr(process.muhltL3Muons, 'oneMuonPerL1') else 'absent (off)'))
    if pf:
        done.append('muhltGlobalMuons fillIsolation %s fillCaloCompatibility %s' % (process.muhltGlobalMuons.fillIsolation.value(), process.muhltGlobalMuons.fillCaloCompatibility.value()))
    # Path comparison step 1 (plans/pathcmp-redo-design-v1.md section 5, [MD-3] 22 Dec 21:5x): the trigger summary stores filters named hlt*
    # and l1t* only, so the muhlt filters were missing and the first round matched muon paths at L1. Add 'muhlt*'. Output content only.
    if hasattr(process, 'hltTriggerSummaryAOD') and 'muhlt*' not in process.hltTriggerSummaryAOD.moduleLabelPatternsToMatch:
        process.hltTriggerSummaryAOD.moduleLabelPatternsToMatch.append('muhlt*')
        done.append("hltTriggerSummaryAOD also stores 'muhlt*' filters")
    if mode == 'add':
        for name in rel:
            new = 'MUHLT_' + name
            setattr(process, new, cms.Path(seqs[name]))
            if process.schedule is not None:
                process.schedule.append(getattr(process, new))
            done.append('added path ' + new)
        return done
    # FIXME (choice not fixed by menu_cfg.py): "switch" gives each release path the whole MUHLT_ sequence. So today's L3 muon reco, the
    # ECAL, HCAL and HGCAL layer-cluster isolation, today's track isolation and the menu's muhltHgcalDepthIso on today's muons leave these
    # three paths. They still run in the other paths that have them (HLT_Mu50, HLT_TriMu, the IsoMu20 tau cross path).
    for name in rel:
        old = getattr(process, name)
        idx = None
        if process.schedule is not None:
            hits = [i for i, x in enumerate(process.schedule) if x is old]
            if len(hits) != 1:
                raise RuntimeError('customiseMuhlt: %s found %d times in the schedule' % (name, len(hits)))
            idx = hits[0]
        setattr(process, name, cms.Path(seqs[name]))
        if idx is not None and process.schedule[idx] is not getattr(process, name):
            process.schedule[idx] = getattr(process, name)
        done.append('path %s now runs the muhlt sequence' % name)
    # CANDIDATE HOOK (design muon-default-design-fable-2026-12-23-v1.md): his 11:44 "good call", 11:51 "I'd go with .1 for both", 12:05 "y".
    # HM_MUHLTR03=1: muhltIso025 becomes the release R03 track sum / pT < 0.1 at all eta, HGCAL cut dropped (muhlt's workingPointB,
    # Muhlt/TrackIso/python/releaseR03.py in demo-dev 9514e16c0f8). After the paths are swapped, since it removes muhltHgcalIso from HLT_ paths.
    if os.environ.get('HM_MUHLTR03') == '1':
        from Muhlt.TrackIso.releaseR03 import workingPointB
        workingPointB(process)
        m = process.muhltIso025
        if not (m.releaseR03.value() and m.cut.value() == 0.1 and not hasattr(m, 'hgcal')):
            raise RuntimeError('customiseMuhlt: HM_MUHLTR03 did not give R03 < 0.1 track only')
        done.append('muhltIso025: release R03 track sum / pT < 0.1 at all eta, HGCAL cut dropped (HM_MUHLTR03)')
        done += _dropIsoMu24Hgcal(process)
    if os.environ.get('HM_MUHLTDROPOLD') == '1':
        if not (m1paths == list(REL_M1) and pf):
            raise RuntimeError('customiseMuhlt: HM_MUHLTDROPOLD needs HM_MUHLTM1=1 and HM_MUHLTPF=1')
        done += _dropold(process)
    return done
