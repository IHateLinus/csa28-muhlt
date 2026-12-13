# Dump per-object tables from the sa-loss rerun EDM files (FWLite): EMTF++ tracks and hits (rerun), GMT tps stubs (stored),
# SA muons: stored l1tSAMuonsGmt prompt (HLT), rerun l1tSAMuonsGmt prompt, rerun l1tFwdMuonsGmt prompt (after the translator cuts,
# before the ghost cleaner), rerun OMTF constrained candidates, rerun KMTF prompt.
# usage: python3 dump_objects.py <outdir> <edm files...>
import sys, math, csv, ROOT
from DataFormats.FWLite import Events, Handle
outdir = sys.argv[1]; files = sys.argv[2:]
LSBpt = 0.03125
def emtf_phi(sector, mphi):
    loc = mphi / 60. - 22.
    g = loc + 15. + 60. * (sector - 1)
    if g >= 180.: g -= 360.
    return math.radians(g)
def emtf_eta(endcap, meta):
    th = math.radians(meta * (45.0 - 8.5) / 128. + 8.5)
    return endcap * (-math.log(math.tan(th / 2)))
H = dict(trk=(Handle('std::vector<l1t::phase2::EMTFTrack>'), ('simEmtfDigisPhase2', '', 'SALOSS')),
         hit=(Handle('std::vector<l1t::phase2::EMTFHit>'), ('simEmtfDigisPhase2', '', 'SALOSS')),
         stub=(Handle('std::vector<l1t::MuonStub>'), ('l1tStubsGmt', 'tps', 'HLT')),
         sa_hlt=(Handle('std::vector<l1t::SAMuon>'), ('l1tSAMuonsGmt', 'prompt', 'HLT')),
         sa_rerun=(Handle('std::vector<l1t::SAMuon>'), ('l1tSAMuonsGmt', 'prompt', 'SALOSS')),
         fwd=(Handle('std::vector<l1t::SAMuon>'), ('l1tFwdMuonsGmt', 'prompt', 'SALOSS')),
         omtf=(Handle('std::vector<l1t::SAMuon>'), ('simOmtfPhase2Digis', 'constrCands', 'SALOSS')),
         kmtf=(Handle('std::vector<l1t::SAMuon>'), ('l1tKMTFMuonsGmt', 'prompt', 'SALOSS')))
ftrk = csv.writer(open(outdir + '/emtf_tracks.csv', 'w')); ftrk.writerow(
    ['run', 'lumi', 'evt', 'itrk', 'endcap', 'sector', 'bx', 'unconstrained', 'valid', 'quality', 'rels', 'pt', 'q', 'eta', 'phi',
     'modelQual', 'modeV1', 'modeV2', 'mask'])
fhit = csv.writer(open(outdir + '/emtf_hits.csv', 'w')); fhit.writerow(
    ['run', 'lumi', 'evt', 'subsystem', 'endcap', 'sector', 'station', 'ring', 'chamber', 'bx', 'phi', 'eta', 'theta_deg', 'neighbor', 'valid', 'quality', 'site'])
fstub = csv.writer(open(outdir + '/gmt_stubs.csv', 'w')); fstub.writerow(
    ['run', 'lumi', 'evt', 'type', 'tfLayer', 'depth', 'eta_region', 'bx', 'quality', 'etaQuality', 'phi1', 'phi2', 'eta1', 'eta2'])
fsa = csv.writer(open(outdir + '/sa_muons.csv', 'w')); fsa.writerow(
    ['run', 'lumi', 'evt', 'coll', 'pt', 'eta', 'phi', 'tf', 'q', 'hwQual', 'nstub', 'stub_layers'])
nev = 0
for e in Events(files):
    a = e.eventAuxiliary(); key = [a.run(), a.luminosityBlock(), a.event()]
    for k, (h, lab) in H.items():
        e.getByLabel(lab, h)
    for i, t in enumerate(H['trk'][0].product()):
        ftrk.writerow(key + [i, t.endcap(), t.sector(), t.bx(), int(t.unconstrained()), int(t.valid()), t.emtfQuality(), t.emtfRels(),
                             t.emtfPt() * LSBpt, t.emtfQ(), '%.4f' % emtf_eta(t.endcap(), t.modelEta()), '%.4f' % emtf_phi(t.sector(), t.modelPhi()),
                             t.modelQual(), t.emtfModeV1(), t.emtfModeV2(), ''.join(str(ord(c)) if isinstance(c, str) else str(int(c)) for c in t.siteMask())])
    for x in H['hit'][0].product():
        eta = math.asinh(x.globZ() / x.globPerp()) if x.globPerp() > 0 else -99.
        fhit.writerow(key + [x.subsystem(), x.endcap(), x.sector(), x.station(), x.ring(), x.chamber(), x.bx(), '%.4f' % math.radians(x.globPhi()),
                             '%.4f' % eta, '%.3f' % x.globTheta(), int(x.flagNeighbor()), int(x.flagValid()), x.quality(), x.emtfSite()])
    for s in H['stub'][0].product():
        fstub.writerow(key + [s.type(), s.tfLayer(), s.depthRegion(), s.etaRegion(), s.bxNum(), s.quality(), s.etaQuality(),
                              '%.4f' % s.offline_coord1(), '%.4f' % s.offline_coord2(), '%.4f' % s.offline_eta1(), '%.4f' % s.offline_eta2()])
    for c in ['sa_hlt', 'sa_rerun', 'fwd', 'omtf', 'kmtf']:
        for m in H[c][0].product():
            lay = ''.join(str(st.tfLayer()) for st in m.stubs())
            fsa.writerow(key + [c, '%.4f' % m.pt(), '%.4f' % m.eta(), '%.4f' % m.phi(), m.tfType(), m.charge(), m.hwQual(), m.stubs().size(), lay])
    nev += 1
print('events dumped', nev)
