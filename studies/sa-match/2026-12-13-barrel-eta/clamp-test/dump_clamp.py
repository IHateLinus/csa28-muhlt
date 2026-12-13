# clamp-test: dump per-object tables (FWLite) from one rerun EDM file of rerun_l1mu_stubs_cfg.py.
# Writes <outdir>/<variant>_sa.csv (SA muons, rerun KTHETA and stored HLT, prompt and displaced; KMTF prompt/displaced rerun
# and stored; forward translator prompt rerun), <variant>_stubs.csv (GMT stubs kmtf and tps, rerun and stored) and
# <variant>_dtk.csv (raw DT theta k = thetaDigi().k(), plain int before the GMT 16-bit cast, from the stored HLT pair digis).
# usage: python3 dump_clamp.py <outdir> <variant> <edm file>
import sys, csv, ROOT
ROOT.gSystem.Load('libFWCoreFWLite.so'); ROOT.FWLiteEnabler.enable()
from DataFormats.FWLite import Events, Handle
outdir, variant, fname = sys.argv[1], sys.argv[2], sys.argv[3]
SA = 'std::vector<l1t::io_v1::SAMuon>'
ST = 'std::vector<l1t::io_v1::MuonStub>'
H = {}
for proc in ['KTHETA', 'HLT']:
    for inst in ['prompt', 'displaced']:
        H['sa_%s_%s' % (inst, proc)] = (Handle(SA), ('l1tSAMuonsGmt', inst, proc))
        H['kmtf_%s_%s' % (inst, proc)] = (Handle(SA), ('l1tKMTFMuonsGmt', inst, proc))
        H['fwd_%s_%s' % (inst, proc)] = (Handle(SA), ('l1tFwdMuonsGmt', inst, proc))
    for inst in ['kmtf', 'tps']:
        H['stub_%s_%s' % (inst, proc)] = (Handle(ST), ('l1tStubsGmt', inst, proc))
hpair = Handle('io_v1::L1Phase2MuDTExtPhiThetaPairContainer')
fsa = csv.writer(open('%s/%s_sa.csv' % (outdir, variant), 'w'))
fsa.writerow(['run', 'lumi', 'evt', 'coll', 'idx', 'pt', 'eta', 'phi', 'phPt', 'phEta', 'phPhi', 'hwPt', 'hwEta', 'hwPhi', 'tf', 'q', 'hwQual', 'nstub', 'stub_layers'])
fst = csv.writer(open('%s/%s_stubs.csv' % (outdir, variant), 'w'))
fst.writerow(['run', 'lumi', 'evt', 'coll', 'idx', 'type', 'etaRegion', 'phiRegion', 'depth', 'tfLayer', 'bx', 'quality', 'etaQuality',
              'coord1', 'coord2', 'eta1', 'eta2', 'offline_coord1', 'offline_eta2'])
fk = csv.writer(open('%s/%s_dtk.csv' % (outdir, variant), 'w'))
fk.writerow(['run', 'lumi', 'evt', 'whNum', 'scNum', 'stNum', 'th_quality', 'th_z', 'th_k', 'ph_phi'])
missing = set()
nev = 0
for e in Events(fname):
    a = e.eventAuxiliary(); key = [a.run(), a.luminosityBlock(), a.event()]
    for c, (h, lab) in H.items():
        if not e.getByLabel(lab, h) or not h.isValid():
            missing.add(c); continue
        if c.startswith('stub'):
            for i, s in enumerate(h.product()):
                fst.writerow(key + [c, i, s.type(), s.etaRegion(), s.phiRegion(), s.depthRegion(), s.tfLayer(), s.bxNum(), s.quality(),
                                    s.etaQuality(), s.coord1(), s.coord2(), s.eta1(), s.eta2(), '%.6f' % s.offline_coord1(), '%.6f' % s.offline_eta2()])
        else:
            for i, m in enumerate(h.product()):
                lay = ''.join(str(st.tfLayer()) for st in m.stubs())
                fsa.writerow(key + [c, i, '%.5f' % m.pt(), '%.5f' % m.eta(), '%.5f' % m.phi(), '%.5f' % m.phPt(), '%.5f' % m.phEta(), '%.5f' % m.phPhi(), m.hwPt(), m.hwEta(), m.hwPhi(), m.tfType(),
                                    m.charge(), m.hwQual(), m.stubs().size(), lay])
    if e.getByLabel(('dtTriggerPhase2PrimitivePairDigis', '', 'HLT'), hpair) and hpair.isValid():
        for p in hpair.product().getContainer():
            t = p.thetaDigi()
            fk.writerow(key + [t.whNum(), t.scNum(), t.stNum(), t.quality(), t.z(), t.k(), p.phiDigi().phi()])
    else:
        missing.add('dtpairs')
    nev += 1
print(variant, 'events dumped', nev, 'collections missing in some events:', sorted(missing))
