# l1-barrel-stub-test: dump per-object tables (FWLite) from one EDM file of rerun_tkmu_cfg.py.
# Writes <outdir>/<tag>_tkmu.csv  (L1 tracker muons: coll = stored (HLT l1tTkMuonsGmt), a (L1TEST l1tTkMuonsGmt, released),
#                                   b (L1TEST l1tTkMuonsGmtFix, patched barrel stub eta); in collection order)
#        <outdir>/<tag>_stubs.csv (GMT tps and kmtf stubs: stored HLT, rerun a, rerun b)
#        <outdir>/<tag>_gen.csv   (generator muons: status 1, |pdgId| 13, all eta and pT)
# Charge (changed 14 Dec 2026, A. Yagil about 16:24 PT, "add the charge when can"). The column charge is m.phCharge() = (-1)^hwCharge()
# (DataFormats/L1TMuonPhase2/interface/TrackerMuon.h line 62). Before, it was m.charge(), the base candidate charge that
# l1t::TrackerMuon never fills (always 0); those tables are in out/<tag>/earlier/charge0-dr0p02/. Column hwCharge (0 or 1, written as int) added at the end.
# usage: python3 dump.py <outdir> <tag> <edm file>
import sys, csv, ROOT
ROOT.gSystem.Load('libFWCoreFWLite.so'); ROOT.FWLiteEnabler.enable()
from DataFormats.FWLite import Events, Handle
outdir, tag, fname = sys.argv[1], sys.argv[2], sys.argv[3]
TK = 'std::vector<l1t::io_v1::TrackerMuon>'
ST = 'std::vector<l1t::io_v1::MuonStub>'
HT = {'stored': (Handle(TK), ('l1tTkMuonsGmt', '', 'HLT')),
      'a': (Handle(TK), ('l1tTkMuonsGmt', '', 'L1TEST')),
      'b': (Handle(TK), ('l1tTkMuonsGmtFix', '', 'L1TEST'))}
HS = {}
for inst in ['tps', 'kmtf']:
    HS['stored_' + inst] = (Handle(ST), ('l1tStubsGmt', inst, 'HLT'))
    HS['a_' + inst] = (Handle(ST), ('l1tStubsGmt', inst, 'L1TEST'))
    HS['b_' + inst] = (Handle(ST), ('l1tStubsGmtFix', inst, 'L1TEST'))
hgen = Handle('std::vector<reco::io_v1::GenParticle>')
ft = csv.writer(open('%s/%s_tkmu.csv' % (outdir, tag), 'w'))
ft.writerow(['run', 'lumi', 'evt', 'coll', 'idx', 'pt', 'eta', 'phi', 'charge', 'hwPt', 'hwEta', 'hwPhi', 'hwQual', 'hwZ0', 'hwD0',
             'nMatches', 'nStations', 'stub_layers', 'stub_types', 'hwCharge'])
fs = csv.writer(open('%s/%s_stubs.csv' % (outdir, tag), 'w'))
fs.writerow(['run', 'lumi', 'evt', 'coll', 'idx', 'type', 'etaRegion', 'phiRegion', 'depth', 'tfLayer', 'bx', 'quality', 'etaQuality',
             'coord1', 'coord2', 'eta1', 'eta2', 'id', 'offline_coord1', 'offline_coord2', 'offline_eta1', 'offline_eta2'])
fg = csv.writer(open('%s/%s_gen.csv' % (outdir, tag), 'w'))
fg.writerow(['run', 'lumi', 'evt', 'idx', 'pdgId', 'pt', 'eta', 'phi', 'vx', 'vy', 'vz'])
missing = set()
nev = 0
for e in Events(fname):
    a = e.eventAuxiliary(); key = [a.run(), a.luminosityBlock(), a.event()]
    for c, (h, lab) in HT.items():
        if not e.getByLabel(lab, h) or not h.isValid():
            missing.add(c); continue
        for i, m in enumerate(h.product()):
            lay = ''.join(str(s.tfLayer()) for s in m.stubs())
            typ = ''.join(str(s.type()) for s in m.stubs())
            ft.writerow(key + [c, i, '%.5f' % m.pt(), '%.5f' % m.eta(), '%.5f' % m.phi(), m.phCharge(), m.hwPt(), m.hwEta(), m.hwPhi(),
                               m.hwQual(), m.hwZ0(), m.hwD0(), m.numberOfMatches(), m.numberOfStations(), lay, typ, int(m.hwCharge())])
    for c, (h, lab) in HS.items():
        if not e.getByLabel(lab, h) or not h.isValid():
            missing.add(c); continue
        for i, s in enumerate(h.product()):
            fs.writerow(key + [c, i, s.type(), s.etaRegion(), s.phiRegion(), s.depthRegion(), s.tfLayer(), s.bxNum(), s.quality(),
                               s.etaQuality(), s.coord1(), s.coord2(), s.eta1(), s.eta2(), s.id(), '%.6f' % s.offline_coord1(),
                               '%.6f' % s.offline_coord2(), '%.6f' % s.offline_eta1(), '%.6f' % s.offline_eta2()])
    if e.getByLabel(('genParticles', '', 'HLT'), hgen) and hgen.isValid():
        for i, g in enumerate(hgen.product()):
            if abs(g.pdgId()) == 13 and g.status() == 1:
                fg.writerow(key + [i, g.pdgId(), '%.5f' % g.pt(), '%.5f' % g.eta(), '%.5f' % g.phi(), '%.4f' % g.vx(), '%.4f' % g.vy(), '%.4f' % g.vz()])
    else:
        missing.add('gen')
    nev += 1
print(tag, 'events dumped', nev, 'collections missing in some events:', sorted(missing))
