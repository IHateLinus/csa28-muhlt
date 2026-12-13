# barrel-loss-v2 (13 Dec 2026): dump the L1 barrel muon chain around every lost prompt barrel truth muon.
# Input: EDM file of rerun_l1mu_verbose_cfg.py (released code rerun of GMT stubs, KMTF, translator, SA cleaner, process KTHETA,
#        plus the stored HLT products), and the per-muon table barrel_<sample>.csv of studies/sa-loss/2026-12-13-barrel-loss
#        (the lost list: found == False, rule = released SA within dR 0.1 of the truth position at MB2, else MB1).
# For each lost muon (and, as a control, every other prompt barrel truth muon in the same events) it writes, in long format:
#   simhits  : DT sim hits of the muon's SimTrack (wheel, station, sector, superlayer, tof)  [g4SimHits MuonDTHits]
#   tps_ph   : DT phase-2 phi TPs (dtTriggerPhase2PrimitiveDigis, HLT)     tps_th : DT phase-2 theta TPs (same producer)
#   pairs    : phi-theta pairs (dtTriggerPhase2PrimitivePairDigis, HLT) = the GMT stub producer input
#   stubs    : GMT barrel stubs l1tStubsGmt:kmtf (rerun KTHETA and stored HLT)
#   sa       : KMTF prompt and displaced SA (rerun), final SA prompt and displaced (rerun and stored), with their stubs
# Global phi of a DT TP is computed as in L1TPhase2GMTBarrelStubProcessor.cc:128-132.
# usage: python3 dump_chain.py <edm file> <barrel csv> <outprefix>
import sys, csv, math, ROOT
import pandas as pd
ROOT.gSystem.Load('libFWCoreFWLite.so'); ROOT.FWLiteEnabler.enable()
ROOT.gSystem.Load('libDataFormatsMuonDetId.so')
from DataFormats.FWLite import Events, Handle
fname, fcsv, outp = sys.argv[1:4]
T = pd.read_csv(fcsv)
T['k'] = T.key.str.replace('[() ]', '', regex=True)
want = {}
for _, r in T.iterrows():
    want.setdefault(r.k, []).append(r)

def dtphi(sector, phi):
    # L1TPhase2GMTBarrelStubProcessor.cc:128-132 (sector 0-11, 17-bit local phi), floating point version
    p = sector * 21845 + int(phi * 0.3183)
    p = ((p + (1 << 17)) % (1 << 18)) - (1 << 17)
    return p * math.pi / (1 << 17)
def dphi(a, b): return (a - b + math.pi) % (2 * math.pi) - math.pi

hgen = Handle('std::vector<reco::io_v1::GenParticle>')
hsim = Handle('std::vector<io_v1::PSimHit>'); htrk = Handle('std::vector<io_v1::SimTrack>')
hph = Handle('io_v1::L1Phase2MuDTExtPhContainer'); hth = Handle('io_v1::L1Phase2MuDTExtThContainer')
hpair = Handle('io_v1::L1Phase2MuDTExtPhiThetaPairContainer')
SA = 'std::vector<l1t::io_v1::SAMuon>'; ST = 'std::vector<l1t::io_v1::MuonStub>'
H = {}
for proc in ['KTHETA', 'HLT']:
    for inst in ['prompt', 'displaced']:
        H['sa_%s_%s' % (inst, proc)] = (Handle(SA), ('l1tSAMuonsGmt', inst, proc))
        H['kmtf_%s_%s' % (inst, proc)] = (Handle(SA), ('l1tKMTFMuonsGmt', inst, proc))
        H['fwd_%s_%s' % (inst, proc)] = (Handle(SA), ('l1tFwdMuonsGmt', inst, proc))
    H['stub_kmtf_%s' % proc] = (Handle(ST), ('l1tStubsGmt', 'kmtf', proc))
W = {n: csv.writer(open('%s_%s.csv' % (outp, n), 'w')) for n in ['muons', 'simhits', 'tps_ph', 'tps_th', 'pairs', 'stubs', 'sa']}
K = ['run', 'lumi', 'evt']
W['muons'].writerow(K + ['imu', 'pt', 'eta', 'phi', 'q', 'found', 'dr_found'])
W['simhits'].writerow(K + ['imu', 'wheel', 'station', 'sector', 'sl', 'layer', 'tof', 'ptype', 'pabs'])
W['tps_ph'].writerow(K + ['wheel', 'sector', 'station', 'sl', 'quality', 'phi', 'phiB', 'bx', 'index', 'gphi'])
W['tps_th'].writerow(K + ['wheel', 'sector', 'station', 'quality', 'z', 'k', 'bx', 'index'])
W['pairs'].writerow(K + ['wheel', 'sector', 'station', 'quality', 'bx', 'gphi', 'th_quality', 'th_z', 'th_k', 'th_bx'])
W['stubs'].writerow(K + ['coll', 'idx', 'wheel', 'sector', 'station', 'quality', 'etaQuality', 'bx', 'coord1', 'coord2', 'eta1', 'eta2', 'gphi', 'tag'])
W['sa'].writerow(K + ['coll', 'idx', 'pt', 'eta', 'phi', 'hwQual', 'tf', 'nstub', 'stubs'])
nev = 0
for e in Events(fname):
    a = e.eventAuxiliary(); key = [a.run(), a.luminosityBlock(), a.event()]; ks = '%d,%d,%d' % tuple(key)
    if ks not in want: continue
    nev += 1
    e.getByLabel(('genParticles', '', 'HLT'), hgen)
    gmu = [g for g in hgen.product() if abs(g.pdgId()) == 13 and g.status() == 1]
    mus = []
    for r in want[ks]:
        g = min(gmu, key=lambda g: abs(g.eta() - r.eta) + abs(g.pt() - r.pt) / 100.)
        imu = len(mus); mus.append(g)
        W['muons'].writerow(key + [imu, '%.3f' % g.pt(), '%.4f' % g.eta(), '%.4f' % g.phi(), g.charge(), r.found, '%.3f' % r.dr_found])
    # sim hits: SimTracks with |type| 13 matched to the gen muon by momentum direction
    e.getByLabel(('g4SimHits', '', 'SIM'), htrk); e.getByLabel(('g4SimHits', 'MuonDTHits', 'SIM'), hsim)
    tid = {}
    for t in htrk.product():
        if abs(t.type()) != 13: continue
        m = t.momentum()
        for imu, g in enumerate(mus):
            if t.charge() * g.charge() > 0 and abs(m.eta() - g.eta()) < 0.01 and abs(dphi(m.phi(), g.phi())) < 0.01 and abs(m.pt() - g.pt()) < 0.05 * g.pt():
                tid[t.trackId()] = imu
    for h in hsim.product():
        if h.trackId() not in tid: continue
        w = ROOT.DTWireId(h.detUnitId())
        W['simhits'].writerow(key + [tid[h.trackId()], w.wheel(), w.station(), w.sector(), w.superLayer(), w.layer(), '%.2f' % h.tof(), h.particleType(), '%.2f' % h.pabs()])
    if e.getByLabel(('dtTriggerPhase2PrimitiveDigis', '', 'HLT'), hph):
        for d in hph.product().getContainer():
            W['tps_ph'].writerow(key + [d.whNum(), d.scNum(), d.stNum(), d.slNum(), d.quality(), d.phi(), d.phiBend(), d.bxNum(), d.index(), '%.4f' % dtphi(d.scNum(), d.phi())])
    if e.getByLabel(('dtTriggerPhase2PrimitiveDigis', '', 'HLT'), hth):
        for d in hth.product().getContainer():
            W['tps_th'].writerow(key + [d.whNum(), d.scNum(), d.stNum(), d.quality(), d.z(), d.k(), d.bxNum(), d.index()])
    if e.getByLabel(('dtTriggerPhase2PrimitivePairDigis', '', 'HLT'), hpair):
        for p in hpair.product().getContainer():
            d = p.phiDigi(); t = p.thetaDigi()
            W['pairs'].writerow(key + [d.whNum(), d.scNum(), d.stNum(), d.quality(), d.bxNum(), '%.4f' % dtphi(d.scNum(), d.phi()), t.quality(), t.z(), t.k(), t.bxNum()])
    for c, (h, lab) in H.items():
        if not e.getByLabel(lab, h) or not h.isValid(): continue
        if c.startswith('stub'):
            for i, s in enumerate(h.product()):
                W['stubs'].writerow(key + [c, i, s.etaRegion(), s.phiRegion(), s.depthRegion(), s.quality(), s.etaQuality(), s.bxNum(), s.coord1(), s.coord2(), s.eta1(), s.eta2(), '%.4f' % s.offline_coord1(), s.id()])
        else:
            for i, m in enumerate(h.product()):
                st = ';'.join('%d/%d/%d/q%d/eq%d/k%d' % (s.etaRegion(), s.phiRegion(), s.depthRegion(), s.quality(), s.etaQuality(), s.eta2()) for s in m.stubs())
                W['sa'].writerow(key + [c, i, '%.3f' % m.pt(), '%.4f' % m.eta(), '%.4f' % m.phi(), m.hwQual(), m.tfType(), m.stubs().size(), st])
print('events dumped', nev, 'of', len(want))
