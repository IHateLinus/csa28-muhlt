# PF test of MuhltGlobalFit V6 (release R03 isolation), 23 Dec 2026. Study B side M again (pset_studyB.py, unchanged, executed here)
# with these additions:
#   HM_MUHLTISO=1: muhltGlobalMuons.fillIsolation = True (his "yes, release isolation, no cut on pileup muons." 06:45 PT, relayed by hltmenu).
#   Output keeps every collection made by a module the threads added to the menu, in this test only as a trial (his "but in general, keeop
#   all the collections we make persistent" 06:57 PT, then "muon aplies it just here as a test so we can check." 06:58 PT, relayed by hltmenu): every producer or filter whose label is not a module of the release menu
#   (CMSSW_RELEASE_BASE HLTrigger/Configuration/python/HLT_75e33/modules), plus the beam spot and the release vertex collections.
#   FIXME: a release-labelled module that a thread changed in place (same label, our settings) is kept only if the study B list keeps it.
import os, glob
exec(open("/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-22-l3-gaps/code/pset_studyB.py").read())
if os.environ.get("HM_MUHLTISO") == "1":
    process.muhltGlobalMuons.fillIsolation = cms.bool(True)
print("muhlt isotest: muhltGlobalMuons.fillIsolation =", process.muhltGlobalMuons.fillIsolation.value())
_rel = set(os.path.basename(f)[:-len("_cfi.py")] for f in glob.glob(os.environ["CMSSW_RELEASE_BASE"] + "/src/HLTrigger/Configuration/python/HLT_75e33/modules/*_cfi.py"))
_gen = {"genParticles", "genParticlesForJetsNoNu", "ak4GenJetsNoNu", "genCandidatesForMET", "genParticlesForMETAllVisible", "genMetTrue"}
# Only HLT-side labels (hlt*, muhlt*, hgcal*): leaves out the L1 menu emulation (l1tGT*, seed conditions), generator jets, mix and the
# SerialSync clones (GPU-validation copies of release modules, not thread modules).
_ours = sorted(l for l in list(process.producers_().keys()) + list(process.filters_().keys())
               if l not in _rel and l not in _gen and (l.startswith("hlt") or l.startswith("muhlt") or l.startswith("hgcal")) and not l.endswith("SerialSync"))
for l in _ours + ["hltOnlineBeamSpot", "hltOfflinePrimaryVertices", "hltGoodOfflinePrimaryVertices"]:
    process.cmpOut.outputCommands.append("keep *_%s_*_*" % l)
print("muhlt isotest: kept thread-made module outputs", len(_ours), _ours)
