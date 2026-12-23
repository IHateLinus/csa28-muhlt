# Config check of workingPointB (no cmsRun): load the integration dump, apply workingPointB from our repo copy, print every changed
# parameter of the isolation modules and which filters read them. usage: check_wpB.py <cfg dump> [keepHgcal]
import sys, importlib.util, copy
spec = importlib.util.spec_from_file_location("cfg", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
p = m.process
spec2 = importlib.util.spec_from_file_location("r03", "/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code/Muhlt/TrackIso/python/releaseR03.py")
r = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(r)
before = {n: getattr(p, n).dumpPython() for n in ("muhltIso025", "muhltIso040")}
pathsB = {pn for pn, pa in p.paths_().items() if "muhltHgcalIso" in pa.moduleNames()}
r.workingPointB(p, dropHgcal=not (len(sys.argv) > 2 and sys.argv[2] == "keepHgcal"))
print("paths with muhltHgcalIso before:", sorted(pathsB))
print("paths with muhltHgcalIso after:", sorted(pn for pn, pa in p.paths_().items() if "muhltHgcalIso" in pa.moduleNames()))
print("readers of muhltHgcalIso after:", [l for l, mo in list(p.producers_().items()) + list(p.filters_().items()) if "muhltHgcalIso" in mo.dumpPython() and l != "muhltHgcalIso"])
for n in ("muhltIso025", "muhltIso040"):
    a = getattr(p, n).dumpPython()
    print("=====", n, "unchanged" if a == before[n] else "CHANGED"); 
    if a != before[n]: print(a)
for l, f in p.filters_().items():
    if hasattr(f, "DepTag"): print("FILTER", l, "DepTag", [str(x) for x in f.DepTag], "paths", [pn for pn, pa in p.paths_().items() if l in pa.moduleNames()])
