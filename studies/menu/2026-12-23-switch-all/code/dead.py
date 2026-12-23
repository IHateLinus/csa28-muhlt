# Modules of HLTMuonsSequence whose products no module run on any path reads (transitively), i.e. run for nothing. Config tags only.
import sys, importlib.util
import FWCore.ParameterSet.Config as cms
exec(open(sys.argv[0].replace("dead.py", "readers.py")).read().split("seed = set")[0])
seq = list(p.sequences_()["HLTMuonsSequence"].moduleNames())
onpath = set()
for pn, pa in list(p.paths_().items()) + list(p.endpaths_().items()):
    onpath |= set(pa.moduleNames())
    for t in getattr(pa, "_tasks", []): onpath |= set(t.moduleNames())
needed = set(l for l in onpath if l not in seq)   # path modules outside the sequence (filters, PF, ...)
needed |= set(l for l in seq if l.startswith("muhlt") or l.startswith("hltCsc") or l.startswith("hltDt") or l.startswith("hltGem") or l.startswith("hltMe0"))
needed.discard("muhltEveryEvent")
# output modules read via outputCommands are left out on purpose: the question is the menu.
changed = True
while changed:
    changed = False
    for l in list(needed):
        for t in reads.get(l, []):
            if t[1] in seq and t[1] not in needed: needed.add(t[1]); changed = True
dead = [l for l in seq if l not in needed]
print("HLTMuonsSequence", len(seq), "needed", len([l for l in seq if l in needed]), "unread", len(dead))
for l in dead: print("UNREAD", l, mods[l].type_())
for l in seq:
    if l in needed: print("NEEDED", l, mods[l].type_())
