# gmt-dedup: dump SA prompt muons of the dedup outputs (process DEDUP), same columns as sa-loss code/dump_bypass.py.
# usage: python3 dump_dedup.py <out csv> <dedup edm files...>
import sys, csv, ROOT
from DataFormats.FWLite import Events, Handle
_h0 = Handle("std::vector<l1t::phase2::EMTFTrack>")  # loads the L1TMuonPhase2 dictionaries
V = ['r120bz', 'r120bzoff', 'r120bzd1', 'r120bzd30', 'r120bzd30e']
labs = [(v, ('sa' + v, 'prompt', 'DEDUP')) for v in V]
H = {n: (Handle('std::vector<l1t::SAMuon>'), l) for n, l in labs}
w = csv.writer(open(sys.argv[1], 'w'))
w.writerow(['run', 'lumi', 'evt', 'coll', 'pt', 'eta', 'phi', 'tf', 'q', 'hwQual', 'nstub', 'stub_layers', 'nbarrelstub'])
nev = 0
for e in Events(sys.argv[2:]):
    a = e.eventAuxiliary(); k = [a.run(), a.luminosityBlock(), a.event()]
    w.writerow(k + ['_event_', 0, 0, 0, -1, 0, 0, 0, '', 0])
    for n, (h, l) in H.items():
        e.getByLabel(l, h)
        for m in h.product():
            w.writerow(k + [n, '%.4f' % m.pt(), '%.4f' % m.eta(), '%.4f' % m.phi(), m.tfType(), m.charge(), m.hwQual(), m.stubs().size(),
                            ''.join(str(s.tfLayer()) for s in m.stubs()), sum(1 for s in m.stubs() if s.isBarrel())])
    nev += 1
print('events dumped', nev)
