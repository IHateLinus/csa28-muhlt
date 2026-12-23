# Filters of every path whose name has Mu or that runs a module of today's muon chain, from the dumped config.
import sys, re, importlib.util
import FWCore.ParameterSet.Config as cms
spec = importlib.util.spec_from_file_location("cfg", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
p = m.process
pat = re.compile(sys.argv[2])
for pn, pa in sorted(p.paths_().items()):
    names = pa.moduleNames()
    tl = set()
    for t in getattr(pa, "_tasks", []):
        try: tl |= set(t.moduleNames())
        except Exception: pass
    chain = sorted(l for l in names | tl if pat.search(l))
    if "Mu" in pn or chain:
        filt = [l for l in pa.expandAndClone().dumpPython().replace("+", ",").replace("process.", "").replace("cms.Path(", "").replace(")", "").replace("\n", "").split(",") if l.strip() in p.filters_()]
        print("PATH", pn, "| filters:", " ".join(f.strip() for f in filt), "| old-chain modules run:", len(chain), " ".join(c for c in chain if not c.startswith(("hltIter", "hltPhase2L3MuonInitial", "hltPhase2L3MuonHighPt", "hltPhase2L3MuonPixel"))))
