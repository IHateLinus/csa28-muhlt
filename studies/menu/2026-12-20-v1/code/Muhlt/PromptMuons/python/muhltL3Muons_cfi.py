import FWCore.ParameterSet.Config as cms

# muhlt prompt muons (MuhltPromptMuons V3), for the HLT menu. 22 Dec 2026, step A of studies/menu/2026-12-22-l3-gaps/PLAN.md.
# Settings as menu_cfg.py (studies/menu/2026-12-20-v1/code) with the menu defaults decided by A. Yagil:
#   V1 rule plus the lost-muon fixes (lostFixes=1, his "b" 22 Dec ~05:54 PT, one-station rule left out, his "leave it out" ~06:05 PT).
#   l1TkMuons as stored (l1tTkMuonsGmt), as customiseMuhlt.py of the menu (fixL1=0 there).
# Type 2 (L1 standalone + our standalone fit + HLT track, his 22 Dec "add types 2 and 3 to the menu code") is OFF here.
#   Checked muon by muon against the python (176 of 176 standalones, 9 of 9 type 2 muons, 22 Dec, NOT CHECKED by a blind reader).
#   Its ZMM PF test is not done yet. Turn on with muhltL3Muons.type2 = True once he says so.
# FIXME: the two table files live in muhlt's exchange area; the menu reads them from there (as customiseMuhlt.py does for 'tables').
muhltL3Muons = cms.EDProducer('MuhltPromptMuons',
    tracks = cms.InputTag('hltGeneralTracks'),
    dtSegments = cms.InputTag('hltDt4DSegments'),
    cscSegments = cms.InputTag('hltCscSegments'),
    l1TkMuons = cms.InputTag('l1tTkMuonsGmt'),
    ptMin = cms.double(3.0),
    l1PtMin = cms.double(2.0),
    l1DR = cms.double(0.025),
    timeWindow = cms.double(12.5),
    timeOffsetDT = cms.double(-0.014),
    timeOffsetCSC = cms.double(-0.174),
    maxChi2 = cms.double(2.04),
    chi2PtMax = cms.double(200.),
    tables = cms.string('/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-16-z-table/out/tables-scale0.95.txt'),
    gapScale = cms.double(1.25),
    gapEtaMin = cms.double(0.15),
    gapEtaMax = cms.double(0.30),
    maxChi2L1 = cms.double(2.6),
    oneMuonPerL1 = cms.bool(False),   # V4, 26 Dec 2026: True = one muon per L1 tracker muon among those sharing a segment (TriMu duplicates), test in studies/menu/2026-12-26-duplicates
    l1Matched = cms.bool(False),   # V5, 26 Dec 2026: True = also write type 1 muons only, instance l1Matched, for the path filters, path isolation and DZ tags
    type2 = cms.bool(False),
    type2Tables = cms.string('/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-22-type2/out/type2_tables.txt'),
    l1SaMuons = cms.VInputTag(cms.InputTag('l1tSAMuonsGmt', 'prompt'), cms.InputTag('l1tSAMuonsGmt', 'displaced')),
)
