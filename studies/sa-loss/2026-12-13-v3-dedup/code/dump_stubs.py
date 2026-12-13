# gmt-dedup: dump every stub of every SA-type muon of chosen collections, one row per (muon, stub).
# Collections: label tuples given in COLLS below (name -> (module, instance, process)). Missing products are skipped.
# Stub identity: product id and key of the edm::Ref, so stubs that are the same object can be told apart from equal-valued ones.
# usage: python3 dump_stubs.py <out csv> <sample> <colls: name=mod:inst:proc,...> <edm files...>
import sys, csv, ROOT
from DataFormats.FWLite import Events, Handle
_h0 = Handle("std::vector<l1t::phase2::EMTFTrack>")  # loads the L1TMuonPhase2 dictionaries
out, sample, cspec, files = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
COLLS = [(c.split('=')[0], tuple(c.split('=')[1].split(':'))) for c in cspec.split(',')]
H = {n: (Handle('std::vector<l1t::SAMuon>'), l) for n, l in COLLS}
w = csv.writer(open(out, 'w'))
w.writerow(['sample', 'run', 'lumi', 'evt', 'coll', 'imu', 'pt', 'eta', 'phi', 'tf', 'hwQual', 'nstub', 'is',
            'pid', 'key', 'etaReg', 'phiReg', 'depth', 'tfLayer', 'coord1', 'coord2', 'id', 'quality', 'bx',
            'eta1', 'eta2', 'etaQ', 'type', 'oc1', 'oc2', 'oe1', 'oe2'])
nev = 0
for e in Events(files):
    a = e.eventAuxiliary(); k = [sample, a.run(), a.luminosityBlock(), a.event()]
    w.writerow(k + ['_event_'] + [-1] * 27)
    for n, (h, l) in H.items():
        if not e.getByLabel(l, h) or not h.isValid():
            continue
        for i, m in enumerate(h.product()):
            base = k + [n, i, '%.5f' % m.pt(), '%.5f' % m.eta(), '%.5f' % m.phi(), m.tfType(), m.hwQual(), m.stubs().size()]
            if m.stubs().size() == 0:
                w.writerow(base + [-1] + [''] * 22)
            for j, r in enumerate(m.stubs()):
                s = r.get()
                w.writerow(base + [j, '%d:%d' % (r.id().processIndex(), r.id().productIndex()), r.key(), s.etaRegion(),
                                   s.phiRegion(), s.depthRegion(), s.tfLayer(), s.coord1(), s.coord2(), s.id(), s.quality(),
                                   s.bxNum(), s.eta1(), s.eta2(), s.etaQuality(), s.type(), '%.6f' % s.offline_coord1(),
                                   '%.6f' % s.offline_coord2(), '%.6f' % s.offline_eta1(), '%.6f' % s.offline_eta2()])
    nev += 1
print('events dumped', nev)
