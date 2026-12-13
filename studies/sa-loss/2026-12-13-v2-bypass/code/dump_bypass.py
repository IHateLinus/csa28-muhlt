# Dump SA prompt muons of every gmtbypass variant (process BYPASS), the sa-loss rerun (SALOSS) and the stored release (HLT).
# usage: python3 dump_bypass.py <out csv> <bypass edm files...>
import sys, csv, ROOT
from DataFormats.FWLite import Events, Handle
_h0 = Handle("std::vector<l1t::phase2::EMTFTrack>")  # loads the L1TMuonPhase2 dictionaries (as in dump_objects.py)
V = ['rel', 'r0', 'r120', 'bz', 'om0', 'r120bz', 'r0bz']
labs = [('hlt', ('l1tSAMuonsGmt', 'prompt', 'HLT')), ('saloss', ('l1tSAMuonsGmt', 'prompt', 'SALOSS'))] + \
       [(v, ('sa' + v, 'prompt', 'BYPASS')) for v in V] + [('fwd_' + v, ('fwd' + v, 'prompt', 'BYPASS')) for v in V]
H = {n: (Handle('std::vector<l1t::SAMuon>'), l) for n, l in labs}
w = csv.writer(open(sys.argv[1], 'w'))
w.writerow(['run', 'lumi', 'evt', 'coll', 'pt', 'eta', 'phi', 'tf', 'q', 'hwQual', 'nstub', 'stub_layers', 'nbarrelstub'])
nev = 0
for e in Events(sys.argv[2:]):
    a = e.eventAuxiliary(); k = [a.run(), a.luminosityBlock(), a.event()]
    w.writerow(k + ['_event_', 0, 0, 0, -1, 0, 0, 0, '', 0])  # one marker row per event, so events without muons are counted
    for n, (h, l) in H.items():
        e.getByLabel(l, h)
        for m in h.product():
            w.writerow(k + [n, '%.4f' % m.pt(), '%.4f' % m.eta(), '%.4f' % m.phi(), m.tfType(), m.charge(), m.hwQual(), m.stubs().size(),
                            ''.join(str(s.tfLayer()) for s in m.stubs()), sum(1 for s in m.stubs() if s.isBarrel())])
    nev += 1
print('events dumped', nev)
