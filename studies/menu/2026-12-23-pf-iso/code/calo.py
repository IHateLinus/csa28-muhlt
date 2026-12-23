# calo.py (23 Dec 2026, PLAN_calocompat.md section 4): per muon of muhltGlobalMuons, caloCompatibility and calEnergy (em, had, ho),
# in collection order, same order as the rows of flow_freshagent.py (idx). usage: calo.py <job dir> <out json>
import sys, glob, json
import ROOT
ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable(); ROOT.gSystem.Load("libDataFormatsFWLite")
from DataFormats.FWLite import Events, Handle
d, out = sys.argv[1], sys.argv[2]
h = Handle("std::vector<reco::io_v1::Muon>"); rows = []
for f in sorted(glob.glob(d + "/M/out*.root")):
    for e in Events(f):
        e.getByLabel(("muhltGlobalMuons", "", "HLTX"), h)
        for i, m in enumerate(h.product()):
            en = m.calEnergy()
            rows.append(dict(event=e.eventAuxiliary().event(), idx=i, pt=m.pt(), eta=m.eta(), cc=m.caloCompatibility(), ev=m.isEnergyValid(),
                             em=en.em, had=en.had, ho=en.ho))
json.dump(rows, open(out, "w")); print("done", d, len(rows))
