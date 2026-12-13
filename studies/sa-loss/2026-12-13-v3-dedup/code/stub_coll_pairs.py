# gmt-dedup: distances between DISTINCT stubs in the same chamber (same etaRegion, phiRegion, depthRegion, type, bx=0)
# in the GMT stub collection l1tStubsGmt:tps (HLT), the collection OMTF and EMTF candidates take their stubs from.
# Any distinct pair inside the dedup tolerance could be merged by the position-based cleaning; this bounds the risk.
# usage: python3 stub_coll_pairs.py <sample> <out csv> <edm files...>
import sys, csv, math, itertools, ROOT
from DataFormats.FWLite import Events, Handle
_h0 = Handle("std::vector<l1t::phase2::EMTFTrack>")
sample, out, files = sys.argv[1], sys.argv[2], sys.argv[3:]
h = Handle('std::vector<l1t::MuonStub>')
w = csv.writer(open(out, 'w'))
w.writerow(['sample', 'run', 'lumi', 'evt', 'type', 'etaReg', 'phiReg', 'depth', 'tfLayer_a', 'tfLayer_b', 'q_a', 'q_b',
            'etaQ_a', 'etaQ_b', 'dphi', 'doe1', 'oe1_a', 'oe1_b'])
nev = npair = 0
for e in Events(files):
    a = e.eventAuxiliary()
    e.getByLabel(('l1tStubsGmt', 'tps', 'HLT'), h)
    st = [s for s in h.product() if s.bxNum() == 0]
    by = {}
    for s in st:
        by.setdefault((s.type(), s.etaRegion(), s.phiRegion(), s.depthRegion()), []).append(s)
    for kk, lst in by.items():
        for x, y in itertools.combinations(lst, 2):
            dp = (x.offline_coord1() - y.offline_coord1() + math.pi) % (2 * math.pi) - math.pi
            w.writerow([sample, a.run(), a.luminosityBlock(), a.event(), kk[0], kk[1], kk[2], kk[3], x.tfLayer(), y.tfLayer(),
                        x.quality(), y.quality(), x.etaQuality(), y.etaQuality(), '%.6f' % dp,
                        '%.6f' % (x.offline_eta1() - y.offline_eta1()), '%.4f' % x.offline_eta1(), '%.4f' % y.offline_eta1()])
            npair += 1
    nev += 1
print(sample, 'events', nev, 'distinct same-chamber stub pairs', npair)
