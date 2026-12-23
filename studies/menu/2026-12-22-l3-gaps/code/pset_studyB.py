# Study B (PF end to end on our muons), 22 Dec 2026. A copy of the HLT menu session's ~/csa28/hltmenu/muhlt/pset_muka2.py (hltmenu commit c8a9bfa),
# which runs their pset_menu_cmp.py (MENU=switch, menu_switch_cfg.py, read only, not copied). Settings come from the environment, as theirs:
#   side R: MENU=switch, HM_MUHLT unset (release muons everywhere)
#   side M: MENU=switch HM_MUHLT=switch HM_MUHLTM1=1 HM_MUHLTPF=1 (our muons in the paths, PF reads muhltGlobalMuons)
# L1: HM_FIXL1=1 on both sides (master decision MD-4, 22 Dec 21:58 PT), the fixed GMT as in our menu_cfg checks; set by run_studyB.sh. Added here: generator particles, generator jets and generator MET made in
# the job (the RAW files carry only the HepMC record), and the keep list for the study.
exec(open("/home/users/yagil/csa28/hltmenu/switch/pset_menu_cmp.py").read())
for k in ("keep *_hltHgcalTowerRho_*_*", "keep *_muhltL3Muons_*_*", "keep *_muhltIso025_*_*", "keep *_muhltIso040_*_*", "keep *_muhltHgcalIso_*_*", "keep *_hltGeneralTracks_*_*", "keep *_hltOnlineBeamSpot_*_*", "keep *_hltDt4DSegments_*_*", "keep *_hltCscSegments_*_*"):
    process.cmpOut.outputCommands.append(k)
# --- muhlt additions ---
process.load("PhysicsTools.HepMCCandAlgos.genParticles_cfi")
process.load("RecoJets.Configuration.GenJetParticles_cff")
process.load("RecoJets.Configuration.RecoGenJets_cff")
process.load("RecoMET.Configuration.GenMETParticles_cff")
process.load("RecoMET.Configuration.RecoGenMET_cff")
process.genParticles.src = "generatorSmeared"
process.muhltGenTask = cms.Task(process.genParticles, process.genParticlesForJetsNoNu, process.ak4GenJetsNoNu, process.genCandidatesForMET, process.genParticlesForMETAllVisible, process.genMetTrue)   # genMetTrue = minus the sum of visible generator particles
process.cmpOutPath.associate(process.muhltGenTask)
for k in ("keep *_genParticles_*_*", "keep *_ak4GenJetsNoNu_*_*", "keep *_genMetTrue_*_*",
          "keep *_hltPhase2L3Muons_*_*", "keep *_muhltGlobalMuons_*_*",
          "keep *_hltHpsPFTauProducer_*_*", "keep *_hltHpsPFTauDeepTauProducer_*_*", "keep *_hltHpsSelectedPFTauLooseTauWPDeepTau_*_*",
          "keep *_hltPFPuppiMHT_*_*", "keep *_hltPFPuppiHT_*_*"):
    process.cmpOut.outputCommands.append(k)
for _l in ("hltPhase2L3Muons", "hltHpsPFTauProducer", "hltHpsSelectedPFTauLooseTauWPDeepTau"):
    assert hasattr(process, _l), _l
import os
if os.environ.get("HM_MUHLTPF") == "1":
    assert hasattr(process, "muhltGlobalMuons")
# Every event, both sides (the HLT menu session, 22 Dec 21:59 PT: in the menu paths PF runs only where the path's L1 seed passes).
# muhltEveryEvent: all modules of the PUPPI MET path, the AK4 PUPPI jet path and the IsoMu20 + tau path, in path order. Filters run with their
# decision ignored (cms.ignore), since some filters make products the PF chain reads (hltGoodOfflinePrimaryVertices).
# On side M these paths carry our muons (HM_MUHLT=switch), so muhltL3Muons and muhltGlobalMuons come before PF as in the menu.
class _Collect(object):
    def __init__(self): self.mods = []; self.task = 0
    def enter(self, v):
        if isinstance(v, cms.Task): self.task += 1   # modules of tasks stay unscheduled, as in the menu
        elif self.task == 0 and isinstance(v, (cms.EDProducer, cms.EDFilter)) and v.label_() not in [m.label_() for m in self.mods]: self.mods.append(v)
    def leave(self, v):
        if isinstance(v, cms.Task): self.task -= 1
_c = _Collect()
for _p in ("HLT_IsoMu20_eta2p1_LooseDeepTauPFTauHPS27_eta2p1_CrossL1", "HLT_PFPuppiMETTypeOne140_PFPuppiMHT140", "HLT_AK4PFPuppiJet520"):
    getattr(process, _p).visit(_c)
if os.environ.get("HM_MUHLTPF") == "1":
    for _l in ("muhltL3Muons", "muhltGlobalMuons"):
        assert _l in [m.label_() for m in _c.mods], _l + " not in the every-event path"
_w = [cms.ignore(m) if isinstance(m, cms.EDFilter) else m for m in _c.mods]
_seq = _w[0]
for _m in _w[1:]: _seq = _seq + _m
process.muhltEveryEvent = cms.Path(_seq)
process.schedule.insert(len(process.schedule) - 1, process.muhltEveryEvent)
print("muhltEveryEvent modules", len(_c.mods), "filters ignored", sum(isinstance(m, cms.EDFilter) for m in _c.mods), [m.label_() for m in _c.mods if 'muhlt' in m.label_() or 'Puppi' in m.label_() or 'Tau' in m.label_()][:12])
