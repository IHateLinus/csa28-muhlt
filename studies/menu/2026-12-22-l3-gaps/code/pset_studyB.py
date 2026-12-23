# Study B (PF end to end on our muons), 22 Dec 2026. A copy of the HLT menu session's ~/csa28/hltmenu/muhlt/pset_muka2.py (hltmenu commit c8a9bfa),
# which runs their pset_menu_cmp.py (MENU=switch, menu_switch_cfg.py, read only, not copied). Settings come from the environment, as theirs:
#   side R: MENU=switch, HM_MUHLT unset (release muons everywhere)
#   side M: MENU=switch HM_MUHLT=switch HM_MUHLTM1=1 HM_MUHLTPF=1 (our muons in the paths, PF reads muhltGlobalMuons)
# L1 as stored (their menu; our menu_cfg checks used the fixed GMT). Added here: generator particles, generator jets and generator MET made in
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
process.muhltGenTask = cms.Task(process.genParticles, process.genParticlesForJetsNoNu, process.ak4GenJetsNoNu, process.genCandidatesForMET, process.genMetTrue)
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
