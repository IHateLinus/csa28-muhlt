# Every module of HLTMuonsSequence, and every module outside it that reads one of its products, with how many paths run the reader.
import sys, importlib.util
import FWCore.ParameterSet.Config as cms
exec(open(sys.argv[0].replace("seq_readers.py", "readers.py")).read().split("seed = set")[0])
seq = set(p.sequences_()["HLTMuonsSequence"].moduleNames())
print("HLTMuonsSequence modules:", len(seq), " ".join(sorted(seq)))
pm = {}
for pn, pa in p.paths_().items():
    s = set(pa.moduleNames())
    for t in getattr(pa, "_tasks", []): s |= set(t.moduleNames())
    for l in s: pm.setdefault(l, []).append(pn)
for l, ts in sorted(reads.items()):
    if l in seq: continue
    hit = [t for t in ts if t[1] in seq]
    if hit: print("READER", l, "paths", len(pm.get(l, [])), "|", "; ".join("%s=%s" % (t[0], t[2]) for t in hit))
print("muhlt modules on AK4 path:", len([l for l in pm if l.startswith("muhlt") and "HLT_AK4PFPuppiJet520" in pm[l]]))
for n, t in p.tasks_().items():
    mn = t.moduleNames()
    if any(x.startswith("muhlt") for x in mn): print("TASK with muhlt", n, len(mn))
print("schedule tasks:", [str(t.label_()) if hasattr(t,'label_') else t for t in (p.schedule._tasks if p.schedule is not None else [])][:5])
