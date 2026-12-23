# vtx.py (23 Dec 2026): per muhltGlobalMuons muon, dz to our event vertex hltSeededPrimaryVertex (vxhlt's one-entry vertex) in the PF test outputs.
import sys, glob, json
import ROOT
ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable(); ROOT.gSystem.Load("libDataFormatsFWLite")
from DataFormats.FWLite import Events, Handle
d, out = sys.argv[1], sys.argv[2]
hm = Handle("std::vector<reco::io_v1::Muon>"); hv = Handle("std::vector<reco::io_v1::Vertex>")
rows = []; nv = []
for f in sorted(glob.glob("%s/M/*.root" % d)):
    for e in Events(f):
        e.getByLabel(("muhltGlobalMuons", "", "HLTX"), hm); ok = e.getByLabel(("hltSeededPrimaryVertex", "", "HLTX"), hv)
        V = list(hv.product()) if ok and hv.isValid() else []
        nv.append(len(V)); z = V[0].z() if V else None
        for m in hm.product():
            rows.append(dict(event=e.eventAuxiliary().event(), pt=m.pt(), dz_vtx=(m.innerTrack().get().vz() - z) if z is not None else None))
json.dump(dict(dir=d, nvtx=nv, muons=rows), open(out, "w"))
print("done", d, len(rows), "muons, events with vertex", sum(1 for x in nv if x > 0), "of", len(nv))
