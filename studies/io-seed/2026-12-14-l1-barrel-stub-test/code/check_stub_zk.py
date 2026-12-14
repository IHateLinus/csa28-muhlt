# l1-barrel-stub-test: look at the stored barrel GMT stubs (l1tStubsGmt:tps, HLT) of a RAW file, before any patch.
# For each barrel stub (type/etaQuality as stored) near a gen muon in phi (|dphi| < 0.1 at the stub, offline_coord1),
# write the stub z (offline_eta1, cm), k (offline_eta2), hardware eta1/eta2, station, wheel, and the gen muon eta.
# Purpose: decide the conversion of z and k to an eta-like quantity from data (is k = dz/dr, which sign, which radius).
# usage: python3 check_stub_zk.py <RAW file> <out csv>
import sys, csv, math, ROOT
ROOT.gSystem.Load('libFWCoreFWLite.so'); ROOT.FWLiteEnabler.enable()
from DataFormats.FWLite import Events, Handle
fin, fout = sys.argv[1], sys.argv[2]
hst = Handle('std::vector<l1t::io_v1::MuonStub>')
hgen = Handle('std::vector<reco::io_v1::GenParticle>')
w = csv.writer(open(fout, 'w'))
w.writerow(['evt', 'wheel', 'sector', 'station', 'etaQ', 'eta1', 'eta2', 'z_cm', 'kphys', 'phi_stub', 'gen_eta', 'gen_phi', 'gen_pt', 'gen_q', 'dphi'])
n = 0
for e in Events(fin):
    ev = e.eventAuxiliary().event()
    e.getByLabel(('genParticles', '', 'HLT'), hgen)
    mus = [g for g in hgen.product() if abs(g.pdgId()) == 13 and g.status() == 1 and abs(g.eta()) < 1.4 and g.pt() > 2]
    e.getByLabel(('l1tStubsGmt', 'kmtf', 'HLT'), hst)
    for s in hst.product():
        for g in mus:
            dphi = math.remainder(s.offline_coord1() - g.phi(), 2 * math.pi)
            if abs(dphi) < 0.1:
                w.writerow([ev, s.etaRegion(), s.phiRegion(), s.depthRegion(), s.etaQuality(), s.eta1(), s.eta2(),
                            '%.3f' % s.offline_eta1(), '%.5f' % s.offline_eta2(), '%.4f' % s.offline_coord1(),
                            '%.4f' % g.eta(), '%.4f' % g.phi(), '%.2f' % g.pt(), g.charge(), '%.4f' % dphi])
    n += 1
print('events', n)
