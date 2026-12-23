# Which modules of the integration config read today's L3 muon chain (hltPhase2L3Muons and everything made from it,
# outside the muhlt modules), and in which paths. For his 11:18 PT "switch all muon paths to ours". Reads the dumped config only.
import sys, importlib.util
import FWCore.ParameterSet.Config as cms
spec = importlib.util.spec_from_file_location("cfg", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
p = m.process
mods = {}
mods.update(p.producers_()); mods.update(p.filters_()); mods.update(p.analyzers_())
def tags(ps, pre=""):
    out = []
    for n in ps.parameterNames_():
        v = getattr(ps, n)
        if isinstance(v, cms.InputTag): out.append((pre + n, v.getModuleLabel(), v.configValue()))
        elif isinstance(v, cms.VInputTag):
            for t in v:
                lab = t.getModuleLabel() if isinstance(t, cms.InputTag) else str(t).split(":")[0]
                out.append((pre + n, lab, str(t)))
        elif isinstance(v, cms.PSet): out += tags(v, pre + n + ".")
        elif isinstance(v, cms.VPSet):
            for i, x in enumerate(v): out += tags(x, pre + "%s[%d]." % (n, i))
        elif isinstance(v, (cms.string,)) and n.lower().endswith(("src", "tag", "collection", "label")):
            out.append((pre + n + "(string)", v.value().split(":")[0], v.value()))
    return out
reads = {l: tags(mo) for l, mo in mods.items()}
seed = set(sys.argv[2].split(","))
chain = set(seed); changed = True
while changed:
    changed = False
    for l, ts in reads.items():
        if l in chain or l.startswith("muhlt"): continue
        if any(t[1] in chain for t in ts): chain.add(l); changed = True
paths = {}
for pn, pa in list(p.paths_().items()) + list(p.endpaths_().items()):
    for l in pa.moduleNames(): paths.setdefault(l, []).append(pn)
for l in sorted(chain):
    print("MODULE", l, mods[l].type_() if l in mods else "?", "| reads:", "; ".join("%s=%s" % (t[0], t[2]) for t in reads.get(l, []) if t[1] in chain), "| paths:", " ".join(sorted(paths.get(l, []))))
