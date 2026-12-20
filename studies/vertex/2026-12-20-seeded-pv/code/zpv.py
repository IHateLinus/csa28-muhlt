"""Cheap test of a primary vertex seeded by the trigger muon (A. Yagil 20 Dec 14:00 PT, "we do not need 200 vertices and we do not need
expensive fitting. based on the L1 trigger (seed) we can fund the pV", then "do the cheap test"). NOT CHECKED.
Stored products of the CMSSW_20_1_0_pre5 HLT_75e33 PU200 samples, no rerun. Per event, the muon is the highest-pT release HLT muon
(hltPhase2L3Muons) with pT > 20 GeV, |eta| < 2.4, within dR 0.05 of a generated muon (status 1). Its z estimates against the generated
signal vertex (genParticles xyz0):
  l1mu     z0 of the L1 tracker muon (l1tTkMuonsGmt, released L1, z0 comes from the L1 track) nearest in dR < 0.3
  hltmu    vz of the HLT muon track
  refined  error-weighted mean vz of hltGeneralTracks with pT > 0.8 within 1 mm of hltmu (muon included), one pass, no fit
  menuPV   the menu's first vertex, hltOfflinePrimaryVertices[0] (largest sum pT^2, DA clustering and adaptive fit over all tracks)
  l1PV     the L1 vertex, l1tVertexFinderEmulator L1VerticesEmulation[0]
Writes ../out/zpv_<sample>.csv (one row per event). usage: zpv.py <sample dir> <tag> [max files]"""
import sys, glob, math, csv
from DataFormats.FWLite import Events, Handle
H = dict(mu=('std::vector<reco::io_v1::Muon>', 'hltPhase2L3Muons', ''), trk=('std::vector<reco::io_v1::Track>', 'hltGeneralTracks', ''),
         l1=('std::vector<l1t::io_v1::TrackerMuon>', 'l1tTkMuonsGmt', ''), pv=('std::vector<reco::io_v1::Vertex>', 'hltOfflinePrimaryVertices', ''),
         l1v=('std::vector<l1t::io_v1::VertexWord>', 'l1tVertexFinderEmulator', 'L1VerticesEmulation'),
         gz=('ROOT::Math::PositionVector3D<ROOT::Math::Cartesian3D<float>,ROOT::Math::DefaultCoordinateSystemTag>', 'genParticles', 'xyz0'),
         gen=('std::vector<reco::io_v1::GenParticle>', 'genParticles', ''))
h = {k: Handle(v[0]) for k, v in H.items()}
def get(e, k):
    e.getByLabel((H[k][1], H[k][2]), h[k]); return h[k].product() if h[k].isValid() else None
def dr(a, b, c, d): return math.hypot(a - c, math.remainder(b - d, 2 * math.pi))
files = sorted(glob.glob(sys.argv[1] + '/**/*.root', recursive=True))[:int(sys.argv[3]) if len(sys.argv) > 3 else None]
out = open(f'{sys.argv[2]}', 'w'); w = csv.writer(out)
w.writerow(['run', 'lumi', 'evt', 'mu_pt', 'mu_eta', 'zgen', 'l1mu', 'hltmu', 'refined', 'ntrk_win', 'menuPV', 'l1PV', 'npv'])
nev = nsel = 0
for f in files:
    for e in Events(f):
        nev += 1
        mus, gen = get(e, 'mu'), get(e, 'gen')
        if mus is None or gen is None: continue
        gm = [g for g in gen if abs(g.pdgId()) == 13 and g.status() == 1]
        cand = [m for m in mus if m.pt() > 20 and abs(m.eta()) < 2.4 and m.innerTrack().isNonnull()
                and any(dr(m.eta(), m.phi(), g.eta(), g.phi()) < 0.05 for g in gm)]
        if not cand: continue
        m = max(cand, key=lambda x: x.pt()); t = m.innerTrack(); zmu = t.vz(); nsel += 1
        l1 = get(e, 'l1'); best = None
        for x in (l1 or []):
            d = dr(m.eta(), m.phi(), x.phEta(), x.phPhi())
            if d < 0.3 and (best is None or d < best[0]): best = (d, x.phZ0())
        sw = swz = 0.; n = 0
        for k in get(e, 'trk'):
            if k.pt() > 0.8 and abs(k.vz() - zmu) < 0.1 and k.dzError() > 0:
                wk = 1. / k.dzError() ** 2; sw += wk; swz += wk * k.vz(); n += 1
        pv, l1v = get(e, 'pv'), get(e, 'l1v'); x = e.eventAuxiliary()
        w.writerow([x.run(), x.luminosityBlock(), x.event(), round(m.pt(), 2), round(m.eta(), 3), get(e, 'gz').z(),
                    best[1] if best else '', zmu, swz / sw if sw else '', n, pv[0].z() if pv is not None and pv.size() else '',
                    l1v[0].z0() if l1v is not None and l1v.size() else '', pv.size() if pv is not None else 0])
print(sys.argv[1], 'files', len(files), 'events', nev, 'selected', nsel)
