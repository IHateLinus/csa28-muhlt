# unmatched.py (23 Dec 2026). His 06:38 words, relayed by the master: "ask muhlt what the unmatched muons are and see if we can reduce this rate".
# Reads the study B files (side M), no job. One row per muhltGlobalMuons muon, in file order (joined to the flow rows by tab_unmatched.py).
# The files hold only hard-scatter generator particles (genParticles, with xyz0 = the generator vertex), no pileup or simulation truth,
# no vertices. So per muon:
#   dz_gen = muon track vz - generator vertex z (pileup muons have no generator particle; a large |dz_gen| marks them),
#   z_lead = a crude event vertex from tracks only (HLT-usable): the centre of the 0.1 cm z window with the largest sum pT^2 of
#            hltGeneralTracks with pT > 1 and |dxy(beam spot)| < 0.1 cm; dz_lead = muon vz - z_lead,
#   nearest generator muon of any pT (dR), nearest generator charged hadron (status 1, |pdgId| 211, 321, 2212, 11 excluded) with its pdgId,
#   dR and pT ratio, other muhltGlobalMuons muons within dR < 0.1 (duplicates), station count (nMatches), track and global chi2/ndf,
#   number of valid muon hits of the standalone track, PF muon candidate ecal and hcal energy (dR < 0.01 and muonRef key = muon index).
import sys, glob, json, math
import ROOT
ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable(); ROOT.gSystem.Load("libDataFormatsFWLite"); ROOT.gSystem.Load("libDataFormatsMuonReco")
from DataFormats.FWLite import Events, Handle
d, out = sys.argv[1], sys.argv[2]
files = sorted(glob.glob("%s/M/*.root" % d))
hm = Handle("std::vector<reco::io_v1::Muon>"); ht = Handle("std::vector<reco::io_v1::Track>"); hb = Handle("reco::io_v1::BeamSpot")
hg = Handle("std::vector<reco::io_v1::GenParticle>"); hx = Handle("ROOT::Math::PositionVector3D<ROOT::Math::Cartesian3D<float>,ROOT::Math::DefaultCoordinateSystemTag>")
hp = Handle("std::vector<reco::io_v1::PFCandidate>")
def dR(e1, p1, e2, p2):
    dp = abs(p1 - p2)
    if dp > math.pi: dp = 2 * math.pi - dp
    return math.hypot(e1 - e2, dp)
rows = []
for f in files:
    for e in Events(f):
        e.getByLabel(("muhltGlobalMuons", "", "HLTX"), hm); e.getByLabel(("hltGeneralTracks", "", "HLTX"), ht); e.getByLabel(("hltOnlineBeamSpot", "", "HLTX"), hb)
        e.getByLabel(("genParticles", "", "HLTX"), hg); e.getByLabel(("genParticles", "xyz0", "HLTX"), hx); e.getByLabel(("hltParticleFlowTmp", "", "HLTX"), hp)
        zgen = hx.product().z(); bp = hb.product().position()
        tz = sorted((t.vz(), t.pt() ** 2) for t in ht.product() if t.pt() > 1 and abs(t.dxy(bp)) < 0.1)
        best, zlead, j = -1., 0., 0
        for i in range(len(tz)):   # sliding 0.1 cm window
            while tz[i][0] - tz[j][0] > 0.1: j += 1
            s = sum(w for _, w in tz[j:i + 1])
            if s > best: best, zlead = s, 0.5 * (tz[i][0] + tz[j][0])
        gm = [(g.pt(), g.eta(), g.phi(), g.pdgId()) for g in hg.product() if g.status() == 1 and abs(g.pdgId()) == 13]
        gh = [(g.pt(), g.eta(), g.phi(), g.pdgId()) for g in hg.product() if g.status() == 1 and abs(g.pdgId()) in (211, 321, 2212)]
        pfm = [(p.eta(), p.phi(), p.muonRef().key() if not p.muonRef().isNull() else -1, p.rawEcalEnergy(), p.rawHcalEnergy()) for p in hp.product() if abs(p.pdgId()) == 13]
        mus = list(hm.product())
        for idx, m in enumerate(mus):
            tk = m.innerTrack().get()
            r = dict(event=e.eventAuxiliary().event(), idx=idx, pt=m.pt(), eta=m.eta(), phi=m.phi(), charge=m.charge(),
                     dz_gen=tk.vz() - zgen, dz_lead=tk.vz() - zlead, dxy=tk.dxy(bp), nMatches=m.numberOfMatches(),
                     trk_chi2=tk.normalizedChi2(), trk_hits=tk.hitPattern().numberOfValidTrackerHits(),
                     glb_chi2=(m.globalTrack().get().normalizedChi2() if m.isGlobalMuon() else None),
                     sa_hits=(m.outerTrack().get().hitPattern().numberOfValidMuonHits() if m.isStandAloneMuon() else None))
            b = min([(dR(m.eta(), m.phi(), x[1], x[2]), x) for x in gm], default=(99., None), key=lambda y: y[0])
            r["gmu_dr"] = b[0]; r["gmu_pt"] = b[1][0] if b[1] else None
            b = min([(dR(m.eta(), m.phi(), x[1], x[2]), x) for x in gh], default=(99., None), key=lambda y: y[0])
            r["gh_dr"] = b[0]; r["gh_pt"] = b[1][0] if b[1] else None; r["gh_id"] = b[1][3] if b[1] else None
            r["ndup"] = sum(1 for k, o in enumerate(mus) if k != idx and dR(m.eta(), m.phi(), o.eta(), o.phi()) < 0.1)
            p = [x for x in pfm if x[2] == idx and dR(m.eta(), m.phi(), x[0], x[1]) < 0.01]
            r["pf_ecal"] = p[0][3] if p else None; r["pf_hcal"] = p[0][4] if p else None
            rows.append(r)
json.dump(dict(dir=d, rows=rows), open(out, "w"))
print("done", d, len(rows), "muons")
