# coord2-sign (15 Dec 2026): copied unchanged from studies/io-seed/2026-12-15-l1-patch-test/code/dump_variants.py.
# l1-patch-test (muhlt, 15 Dec 2026): dump tracker muons and tps stubs of every variant from one EDM file of rerun_variants_cfg.py.
# Columns as studies/io-seed/2026-12-14-l1-barrel-stub-test-v2/code/dump.py (charge = phCharge()), coll names:
#   stored (HLT l1tTkMuonsGmt), rel, fix, c1, c2, c3, c4.  Stubs: <coll>_tps for rel, fix, c1, c3, c4 (c2 uses the fix stubs).
# usage: python3 dump_variants.py <outdir> <tag> <edm file>
import sys, csv, ROOT
ROOT.gSystem.Load('libFWCoreFWLite.so'); ROOT.FWLiteEnabler.enable()
from DataFormats.FWLite import Events, Handle
outdir, tag, fname = sys.argv[1], sys.argv[2], sys.argv[3]
TK = 'std::vector<l1t::io_v1::TrackerMuon>'
ST = 'std::vector<l1t::io_v1::MuonStub>'
HT = {'stored': ('l1tTkMuonsGmt', '', 'HLT'), 'rel': ('l1tTkMuonsGmt', '', 'L1TEST'), 'fix': ('l1tTkMuonsGmtFix', '', 'L1TEST'),
      'c1': ('l1tTkMuonsGmtC1', '', 'L1TEST'), 'c2': ('l1tTkMuonsGmtC2', '', 'L1TEST'), 'c3': ('l1tTkMuonsGmtC3', '', 'L1TEST'),
      'c4': ('l1tTkMuonsGmtC4', '', 'L1TEST')}
HS = {'rel_tps': ('l1tStubsGmt', 'tps', 'L1TEST'), 'fix_tps': ('l1tStubsGmtFix', 'tps', 'L1TEST'), 'c1_tps': ('l1tStubsGmtC1', 'tps', 'L1TEST'),
      'c3_tps': ('l1tStubsGmtC3', 'tps', 'L1TEST'), 'c4_tps': ('l1tStubsGmtC4', 'tps', 'L1TEST')}
ht = {k: Handle(TK) for k in HT}; hs = {k: Handle(ST) for k in HS}
ft = csv.writer(open('%s/%s_tkmu.csv' % (outdir, tag), 'w'))
ft.writerow(['run', 'lumi', 'evt', 'coll', 'idx', 'pt', 'eta', 'phi', 'charge', 'hwPt', 'hwEta', 'hwPhi', 'hwQual', 'hwZ0', 'hwD0',
             'nMatches', 'nStations', 'stub_layers', 'stub_types', 'hwCharge', 'phPt', 'phEta', 'phPhi'])
fs = csv.writer(open('%s/%s_stubs.csv' % (outdir, tag), 'w'))
fs.writerow(['run', 'lumi', 'evt', 'coll', 'idx', 'type', 'etaRegion', 'phiRegion', 'depth', 'tfLayer', 'bx', 'quality', 'etaQuality',
             'coord1', 'coord2', 'eta1', 'eta2', 'id', 'offline_coord1', 'offline_coord2', 'offline_eta1', 'offline_eta2'])
missing = set(); nev = 0
for e in Events(fname):
    a = e.eventAuxiliary(); key = [a.run(), a.luminosityBlock(), a.event()]
    for c, lab in HT.items():
        h = ht[c]
        if not e.getByLabel(lab, h) or not h.isValid():
            missing.add(c); continue
        for i, m in enumerate(h.product()):
            ft.writerow(key + [c, i, '%.5f' % m.pt(), '%.5f' % m.eta(), '%.5f' % m.phi(), m.phCharge(), m.hwPt(), m.hwEta(), m.hwPhi(),
                               m.hwQual(), m.hwZ0(), m.hwD0(), m.numberOfMatches(), m.numberOfStations(),
                               ''.join(str(s.tfLayer()) for s in m.stubs()), ''.join(str(s.type()) for s in m.stubs()),
                               int(m.hwCharge()), '%.5f' % m.phPt(), '%.6f' % m.phEta(), '%.6f' % m.phPhi()])
    for c, lab in HS.items():
        h = hs[c]
        if not e.getByLabel(lab, h) or not h.isValid():
            missing.add(c); continue
        for i, s in enumerate(h.product()):
            fs.writerow(key + [c, i, s.type(), s.etaRegion(), s.phiRegion(), s.depthRegion(), s.tfLayer(), s.bxNum(), s.quality(),
                               s.etaQuality(), s.coord1(), s.coord2(), s.eta1(), s.eta2(), s.id(), '%.6f' % s.offline_coord1(),
                               '%.6f' % s.offline_coord2(), '%.6f' % s.offline_eta1(), '%.6f' % s.offline_eta2()])
    nev += 1
print(tag, 'events dumped', nev, 'collections missing in some events:', sorted(missing))
