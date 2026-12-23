# Which sequences/tasks bring today's muon chain into the 13 paths, and whether the muon-seeded tracking modules run anywhere.
import sys, re, importlib.util
import FWCore.ParameterSet.Config as cms
spec = importlib.util.spec_from_file_location("cfg", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
p = m.process
for kind, d in (("SEQ", p.sequences_()), ("TASK", p.tasks_())):
    for n, s in sorted(d.items()):
        try: mn = s.moduleNames()
        except Exception: continue
        if "hltPhase2L3Muons" in mn or "hltPhase2L3MuonPixelTracksAndHighPtTripletTrackingRegions" in mn:
            print(kind, n, "has L3Muons" if "hltPhase2L3Muons" in mn else "", "has MuonRegions" if "hltPhase2L3MuonPixelTracksAndHighPtTripletTrackingRegions" in mn else "", "| n modules", len(mn))
pa = p.paths_()["HLT_AK4PFPuppiJet520"]
print("AK4 path:", pa.dumpPython()[:1500])
for l in ("hltPhase2L3MuonPixelTracksAndHighPtTripletTrackingRegions", "hltPhase2L3MuonGeneralTracks", "hltPhase2L3Muons"):
    ps = []
    for pn, pp in p.paths_().items():
        s = set(pp.moduleNames())
        for t in getattr(pp, "_tasks", []): s |= set(t.moduleNames())
        if l in s: ps.append(pn)
    print("RUNS", l, len(ps))
