# l1-fix-misses (muhlt, 14 Dec 2026): dump per-object tables (FWLite) from one EDM file of rerun_tkmu_verbose_cfg.py.
# Copy of studies/io-seed/2026-12-14-l1-barrel-stub-test-v2/code/dump.py (tkmu, stubs, gen tables unchanged), plus
#   <outdir>/<tag>_tttrk.csv  L1 tracks (l1tTTTracksFromTrackletEmulation Level1TTTracks, HLT): pt = momentum().perp(), eta, phi,
#                             rInv, RinvBits, PhiBits, TanlBits, phiSector, number of stubs, z0, and gmt_input = 1 when the GMT
#                             tracker-muon producer takes it (pt >= 2.0 and >= 4 stubs, Phase2L1TGMTTkMuonProducer.cc lines 65-71).
#   tkmu table: extra column trk_idx = key of the L1 track of the tracker muon (trkPtr().key()).
# usage: python3 dump_misses.py <outdir> <tag> <edm file>
import sys, csv, ROOT
ROOT.gSystem.Load('libFWCoreFWLite.so'); ROOT.FWLiteEnabler.enable()
from DataFormats.FWLite import Events, Handle
outdir, tag, fname = sys.argv[1], sys.argv[2], sys.argv[3]
TK = 'std::vector<l1t::io_v1::TrackerMuon>'
ST = 'std::vector<l1t::io_v1::MuonStub>'
TT = 'std::vector<TTTrack<edm::Ref<edm::DetSetVector<io_v1::Phase2TrackerDigi>,io_v1::Phase2TrackerDigi,edm::refhelper::FindForDetSetVector<io_v1::Phase2TrackerDigi> > > >'
HT = {'stored': (Handle(TK), ('l1tTkMuonsGmt', '', 'HLT')),
      'a': (Handle(TK), ('l1tTkMuonsGmt', '', 'L1TEST')),
      'b': (Handle(TK), ('l1tTkMuonsGmtFix', '', 'L1TEST'))}
HS = {}
for inst in ['tps', 'kmtf']:
    HS['stored_' + inst] = (Handle(ST), ('l1tStubsGmt', inst, 'HLT'))
    HS['a_' + inst] = (Handle(ST), ('l1tStubsGmt', inst, 'L1TEST'))
    HS['b_' + inst] = (Handle(ST), ('l1tStubsGmtFix', inst, 'L1TEST'))
hgen = Handle('std::vector<reco::io_v1::GenParticle>')
htt = None
ft = csv.writer(open('%s/%s_tkmu.csv' % (outdir, tag), 'w'))
ft.writerow(['run', 'lumi', 'evt', 'coll', 'idx', 'pt', 'eta', 'phi', 'charge', 'hwPt', 'hwEta', 'hwPhi', 'hwQual', 'hwZ0', 'hwD0',
             'nMatches', 'nStations', 'stub_layers', 'stub_types', 'hwCharge', 'trk_idx'])
fs = csv.writer(open('%s/%s_stubs.csv' % (outdir, tag), 'w'))
fs.writerow(['run', 'lumi', 'evt', 'coll', 'idx', 'type', 'etaRegion', 'phiRegion', 'depth', 'tfLayer', 'bx', 'quality', 'etaQuality',
             'coord1', 'coord2', 'eta1', 'eta2', 'id', 'offline_coord1', 'offline_coord2', 'offline_eta1', 'offline_eta2', 'address'])
fg = csv.writer(open('%s/%s_gen.csv' % (outdir, tag), 'w'))
fg.writerow(['run', 'lumi', 'evt', 'idx', 'pdgId', 'pt', 'eta', 'phi', 'vx', 'vy', 'vz'])
fr = csv.writer(open('%s/%s_tttrk.csv' % (outdir, tag), 'w'))
fr.writerow(['run', 'lumi', 'evt', 'idx', 'pt', 'eta', 'phi', 'rInv', 'RinvBits', 'PhiBits', 'TanlBits', 'phiSector', 'nstubs', 'z0',
             'gmt_input'])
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
            tk = m.trkPtr().key() if m.trkPtr().isNonnull() else -1
            ft.writerow(key + [c, i, '%.5f' % m.pt(), '%.5f' % m.eta(), '%.5f' % m.phi(), m.phCharge(), m.hwPt(), m.hwEta(), m.hwPhi(),
                               m.hwQual(), m.hwZ0(), m.hwD0(), m.numberOfMatches(), m.numberOfStations(), lay, typ, int(m.hwCharge()), tk])
    for c, (h, lab) in HS.items():
        if not e.getByLabel(lab, h) or not h.isValid():
            missing.add(c); continue
        for i, s in enumerate(h.product()):
            fs.writerow(key + [c, i, s.type(), s.etaRegion(), s.phiRegion(), s.depthRegion(), s.tfLayer(), s.bxNum(), s.quality(),
                               s.etaQuality(), s.coord1(), s.coord2(), s.eta1(), s.eta2(), s.id(), '%.6f' % s.offline_coord1(),
                               '%.6f' % s.offline_coord2(), '%.6f' % s.offline_eta1(), '%.6f' % s.offline_eta2(), int(s.address())])
    if e.getByLabel(('genParticles', '', 'HLT'), hgen) and hgen.isValid():
        for i, g in enumerate(hgen.product()):
            if abs(g.pdgId()) == 13 and g.status() == 1:
                fg.writerow(key + [i, g.pdgId(), '%.5f' % g.pt(), '%.5f' % g.eta(), '%.5f' % g.phi(), '%.4f' % g.vx(), '%.4f' % g.vy(), '%.4f' % g.vz()])
    else:
        missing.add('gen')
    if htt is None:
        htt = Handle(TT)
    if e.getByLabel(('l1tTTTracksFromTrackletEmulation', 'Level1TTTracks', 'HLT'), htt) and htt.isValid():
        for i, t in enumerate(htt.product()):
            p = t.momentum()
            ns = t.getStubRefs().size()
            fr.writerow(key + [i, '%.6f' % p.perp(), '%.6f' % p.eta(), '%.6f' % p.phi(), '%.8f' % t.rInv(), int(t.getRinvBits()),
                               int(t.getPhiBits()), int(t.getTanlBits()), t.phiSector(), ns, '%.4f' % t.z0(),
                               int(p.perp() >= 2.0 and ns >= 4)])
    else:
        missing.add('tttrk')
    nev += 1
print(tag, 'events dumped', nev, 'collections missing in some events:', sorted(missing))
