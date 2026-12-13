# Independent check (13 Dec 2026): dump SA muons and their stubs from the DEDUP EDM files to a pickle.
# usage: python3 dump_edm.py <edm.root> <out.pkl>
import sys, pickle
import ROOT
from DataFormats.FWLite import Events, Handle

inp, out = sys.argv[1], sys.argv[2]
LABELS = [("sar120bz", "prompt", "DEDUP"), ("sar120bzoff", "prompt", "DEDUP"), ("sar120bzd1", "prompt", "DEDUP"),
          ("sar120bzd30", "prompt", "DEDUP"), ("sar120bzd30e", "prompt", "DEDUP"),
          # cleaner inputs, for the stub-sharing study
          ("l1tKMTFMuonsGmt", "prompt", "SALOSS"), ("fwdr120bz", "prompt", "DEDUP")]


def stubinfo(r):
    s = r.get()
    pid = r.id()
    return dict(prod=(pid.processIndex(), pid.productIndex()), key=r.key(),
                type=s.type(), etaR=s.etaRegion(), phiR=s.phiRegion(), depth=s.depthRegion(), bx=s.bxNum(),
                id=s.id(), c1=s.coord1(), c2=s.coord2(), q=s.quality(), e1=s.eta1(), e2=s.eta2(), eq=s.etaQuality(),
                oc1=s.offline_coord1(), oe1=s.offline_eta1(), tfl=s.tfLayer())


events = Events(inp)
print("size", events.size())  # forces dictionary loading before Handle creation
handles = {l: Handle("std::vector<l1t::SAMuon>") for l in LABELS}
data = []
for e in events:
    a = e.eventAuxiliary()
    rec = dict(id=(a.run(), a.luminosityBlock(), a.event()), col={})
    for l in LABELS:
        h = handles[l]
        e.getByLabel(l, h)
        if not h.isValid():
            rec["col"][l[0]] = None
            continue
        mus = []
        for m in h.product():
            mus.append(dict(pt=m.pt(), eta=m.eta(), phi=m.phi(), tf=int(m.tfType()), qual=m.hwQual(),
                            hwpt=m.hwPt(), stubs=[stubinfo(r) for r in m.stubs()]))
        rec["col"][l[0]] = mus
    data.append(rec)
pickle.dump(data, open(out, "wb"))
print(inp, "events", len(data))
