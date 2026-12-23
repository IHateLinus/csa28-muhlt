"""MD-11 (the master, 22 Dec 23:41 PT): why our track isolation (MuhltTrackIso) is much smaller than the release's on the same non-prompt muons.
For chosen events of the MD-9 rerun (side R outputs, which keep hltPhase2L3MuonGeneralTracks, hltGeneralTracks, hltOnlineBeamSpot and the
release maps), recompute both isolations of the release L3 candidate above 24 GeV and list the tracks each sums.
Release (L3MuonCombinedRelativeIsolationProducer, PixelTrackExtractor, HLT:75e33 cfi), recomputed here:
  tracks hltPhase2L3MuonGeneralTracks (muon-seeded regional tracking, high purity), |vz - muon vz| < 0.25 cm, |dxy(beam spot)| < 0.2 cm,
  no pT minimum, directions at r = 6 cm (phi + dPhi, dPhi = -s2D q bz / pT), dR < 0.3, veto dR < 0.005 around the muon (or around the leading
  track above 2 GeV within 0.025), sum / candidate pT. bz taken as 3.8 T x 0.0029979 GeV/(cm T).
Ours (MuhltTrackIso, Muhlt/TrackIso/plugins/MuhltTrackIso.cc, menu customiseMuhlt.py): tracks hltGeneralTracks, pT > 0.8 GeV,
  dR < 0.3 at the point of closest approach (no propagation), |dz - dz(muon)| < 0.05 cm with dz() to the origin, muon's own track left out,
  sum / muon track pT. Our muon track is taken as the hltGeneralTracks track nearest the release candidate (dR < 0.01) [I: the same muon].
The recomputed release value is printed beside the stored release value as a check of the recomputation.
usage: trkiso_tracks.py <rerun out.root> <event> [...]   (FWLite, CMSSW env). NOT CHECKED."""
import sys, math
from DataFormats.FWLite import Events, Handle
BZ = 3.8 * 0.0029979
hc = Handle('std::vector<reco::io_v1::RecoChargedCandidate>'); hr = Handle('std::vector<reco::io_v1::Track>'); hg = Handle('std::vector<reco::io_v1::Track>')
hb = Handle('reco::BeamSpot'); hd = Handle('edm::ValueMap<double>')
TRK = 'hltPhase2L3MuonsTrkIsoRegionalNewdR0p3dRVeto0p005dz0p25dr0p20ChisqInfPtMin0p0Cut0p07'
def dphi(a, b):
    d = abs(a - b); return 2 * math.pi - d if d > math.pi else d
def dr(e1, p1, e2, p2): return math.hypot(e1 - e2, dphi(p1, p2))
def dir6(t):
    dxy = t.dxy(); s2d = math.sqrt(36 - dxy * dxy) if abs(dxy) < 6 else 0.
    return t.eta(), t.phi() - s2d * t.charge() * BZ / t.pt()
want = {int(x) for x in sys.argv[2:]}
for e in Events(sys.argv[1]):
    ev = e.eventAuxiliary().event()
    if ev not in want: continue
    e.getByLabel('hltPhase2L3MuonCandidates', '', 'HLTX', hc); e.getByLabel('hltPhase2L3MuonGeneralTracks', '', 'HLTX', hr)
    e.getByLabel('hltGeneralTracks', '', 'HLTX', hg); e.getByLabel('hltOnlineBeamSpot', '', 'HLTX', hb); e.getByLabel(TRK, 'combinedRelativeIsoDeposits', 'HLTX', hd)
    bs = hb.product().position(); R = list(hr.product()); G = list(hg.product())
    for j, c in enumerate(hc.product()):
        if c.pt() < 24: continue
        mu = c.track().get(); me, mp = dir6(mu); stored = hd.product().get(j)
        rel = []
        for t in R:
            if abs(t.vz() - mu.vz()) >= 0.25 or abs(t.dxy(bs)) >= 0.2: continue
            te, tp = dir6(t); d = dr(me, mp, te, tp)
            if d < 0.3: rel.append((d, t))
        lead = [t for d, t in rel if t.pt() > 2 and d < 0.025]
        ve, vp = (dir6(max(lead, key=lambda t: t.pt())) if lead else (me, mp))
        rsel = [(d, t) for d, t in rel if dr(ve, vp, *dir6(t)) >= 0.005]
        rsum = sum(t.pt() for d, t in rsel) / c.pt()
        k = min(range(len(G)), key=lambda i: dr(G[i].eta(), G[i].phi(), c.eta(), c.phi()))
        om = G[k]
        ours = []
        for i, t in enumerate(G):
            if i == k: continue
            d = dr(t.eta(), t.phi(), om.eta(), om.phi())
            if d < 0.3: ours.append((d, t, t.pt() > 0.8 and abs(t.dz() - om.dz()) < 0.05))
        osum = sum(t.pt() for d, t, ok in ours if ok) / om.pt()
        print(f'event {ev}: release candidate pT {c.pt():.1f} eta {c.eta():+.2f} vz {mu.vz():+.3f} dxy(bs) {mu.dxy(bs):+.4f} | release iso stored {stored:.3f} '
              f'recomputed {rsum:.3f} | our muon track pT {om.pt():.1f} dz {om.dz():+.3f} (dR {dr(om.eta(), om.phi(), c.eta(), c.phi()):.4f}) ours recomputed {osum:.3f}')
        print('  release tracks summed: pT, dR, vz - muon vz, dxy(bs) | the same track in hltGeneralTracks (dR < 0.01, pT within 5%): pT>0.8, |dz - muon dz| < 0.05 -> counted by ours')
        for d, t in sorted(rsel, key=lambda x: -x[1].pt()):
            m = [g for g in G if dr(g.eta(), g.phi(), t.eta(), t.phi()) < 0.01 and abs(g.pt() / t.pt() - 1) < 0.05]
            s = (f'in general tracks, dz - muon dz {m[0].dz() - om.dz():+.3f} -> {"counted" if (m[0].pt() > 0.8 and abs(m[0].dz() - om.dz()) < 0.05) else "not counted"}'
                 if m else 'not in general tracks')
            print(f'    {t.pt():6.2f} {d:.3f} {t.vz() - mu.vz():+.3f} {t.dxy(bs):+.4f} | {s}')
        extra = [(d, t) for d, t, ok in ours if ok and not any(dr(t.eta(), t.phi(), x.eta(), x.phi()) < 0.01 for _, x in rsel)]
        print(f'  ours counts {sum(ok for _, _, ok in ours)} tracks, of which not in the release sum: ' + ', '.join(f'{t.pt():.2f}' for _, t in extra))
