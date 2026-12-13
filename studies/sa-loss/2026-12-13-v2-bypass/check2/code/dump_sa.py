#!/usr/bin/env python3
# Independent recomputation (check-bypass2): dump SA muon collections from the bypass EDM files to CSV.
# Usage: python3 dump_sa.py <edm.root> <out_prefix>
# Writes <out_prefix>-events.csv (run,lumi,evt,entry) and <out_prefix>-sa.csv (one row per SA muon).
import sys
from DataFormats.FWLite import Events, Handle

COLLS = [  # (name in csv, module label, instance, process)
    ("hlt", "l1tSAMuonsGmt", "prompt", "HLT"),
    ("saloss", "l1tSAMuonsGmt", "prompt", "SALOSS"),
    ("rel", "sarel", "prompt", "BYPASS"),
    ("r0", "sar0", "prompt", "BYPASS"),
    ("r120", "sar120", "prompt", "BYPASS"),
    ("bz", "sabz", "prompt", "BYPASS"),
    ("om0", "saom0", "prompt", "BYPASS"),
    ("r120bz", "sar120bz", "prompt", "BYPASS"),
    ("r0bz", "sar0bz", "prompt", "BYPASS"),
]

inp, pre = sys.argv[1], sys.argv[2]
events = Events(inp)
handles = {c[0]: Handle("std::vector<l1t::io_v1::SAMuon>") for c in COLLS}
fe = open(pre + "-events.csv", "w")
fs = open(pre + "-sa.csv", "w")
fe.write("run,lumi,evt,entry\n")
fs.write("run,lumi,evt,coll,idx,pt,eta,phi,hwPt,hwEta,hwPhi,hwQual,tf,nstub\n")
for i, ev in enumerate(events):
    aux = ev.eventAuxiliary()
    r, l, e = aux.run(), aux.luminosityBlock(), aux.event()
    fe.write("%d,%d,%d,%d\n" % (r, l, e, i))
    for name, mod, inst, proc in COLLS:
        h = handles[name]
        ok = ev.getByLabel((mod, inst, proc), h)
        if not ok or not h.isValid():
            raise RuntimeError("missing %s %s %s in entry %d" % (mod, inst, proc, i))
        for j, m in enumerate(h.product()):
            fs.write("%d,%d,%d,%s,%d,%.6g,%.6g,%.6g,%d,%d,%d,%d,%d,%d\n" % (
                r, l, e, name, j, m.pt(), m.eta(), m.phi(), m.hwPt(), m.hwEta(), m.hwPhi(), m.hwQual(),
                int(m.tfType()), len(m.stubs())))
fe.close()
fs.close()
print("done", inp, i + 1, "events")
