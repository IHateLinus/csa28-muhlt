# Second pass: every module (muhlt ones included) that reads any collection of today's muon chain, upstream ones included,
# with the paths that run it (scheduled, or via the path's tasks), and the full path list of the chain producers.
import sys, re, importlib.util
import FWCore.ParameterSet.Config as cms
exec(open(sys.argv[0].replace("readers2.py", "readers.py")).read().split("seed = set")[0])
pat = re.compile(sys.argv[2])
chainmods = sorted(l for l in mods if pat.search(l))
def pathmods(pa):
    s = set(pa.moduleNames())
    for t in getattr(pa, "_tasks", []): 
        try: s |= set(t.moduleNames())
        except Exception: pass
    return s
pm = {}
for pn, pa in list(p.paths_().items()) + list(p.endpaths_().items()):
    for l in pathmods(pa): pm.setdefault(l, []).append(pn)
print("CHAIN MODULES (label matches %s):" % sys.argv[2], len(chainmods))
for l in chainmods: print("  PRODUCED", l, mods[l].type_(), "| paths(%d):" % len(pm.get(l, [])), " ".join(sorted(pm.get(l, []))))
print("READERS outside the chain:")
for l, ts in sorted(reads.items()):
    if l in chainmods: continue
    hit = [t for t in ts if t[1] in chainmods]
    if hit: print("  READER", l, mods[l].type_(), "|", "; ".join("%s=%s" % (t[0], t[2]) for t in hit), "| paths(%d):" % len(pm.get(l, [])), " ".join(sorted(pm.get(l, []))))
for n, es in list(p.es_producers_().items()):
    hit = [t for t in tags(es) if t[1] in chainmods]
    if hit: print("  ESREADER", n, hit)
