# ext_t2worth.py (23 Dec 2026). NOT CHECKED.
# Question (A. Yagil, 23 Dec 18:29 PT): "first check if they are worth savibg", the type-2 muons whose global fit fails.
# Reads stored outputs only (FWLite). Writes two tables:
#   <out>_t2muons.csv  every type-2 muon of muhltL3Muons, with its fit status and its generator match
#   <out>_genprompt.csv every generator prompt muon with |eta| < 2.4 and pT > 8 GeV, with what our menu has for it
# usage: ext_t2worth.py <out prefix>
# Sets of outputs (never mixed, column "set"):
#   A = muint-c8ad906, the integration test of the menu (demo-dev, pre5 + 52259, type 2 on, MuhltGlobalFit V7, isolation and calo compat on)
#   B = type2-pf-2b2558c-zmm15-fixL1-1, the type-2 PF test (menu-v1-52259, type 2 on, MuhltGlobalFit V5 options chamberSearch=1 outlierChi2=25)
#       15 ZMM files. Two of them are the ZMM files of set A. Their events are skipped in B (set A is used), counted in the log.
# Rules reused from studies/iso/2026-12-22-calo-iso-design/code/ext_b1.py:
#   generator muons: status 1, |pdgId| 13, pT > 1 GeV (line 77); class by classify_gen (lines 48-59); match dR < 0.1 nearest (lines 94-95);
#   no generator muon: pileup if |track vz - generator vz| > 0.1 cm, hadron if a generator charged hadron within 0.05, else other (lines 96-98);
#   generator prompt muon to HLT muon: dR < 0.1 (line 109). Here every HLT muon within 0.1 is kept, ext_b1 keeps the nearest only.
# Failed fit (as dump_t2.py reads it): the muhltGlobalMuons entry with the same inner track is missing, or it is not a global muon (isGlobalMuon false).
import sys, glob, math, csv
import ROOT
ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable(); ROOT.gSystem.Load("libDataFormatsFWLite"); ROOT.gSystem.Load("libDataFormatsMuonReco")
from DataFormats.FWLite import Events, Handle
out = sys.argv[1]
A = "/ceph/users/yagil/hltmenu/muint-2026-12-23/muint-c8ad906"
Bd = "/ceph/users/yagil/muhlt/menu-v1-52259/type2-pf-2b2558c-zmm15-fixL1-1"
SETS = [("A", s.split("/")[-3], s) for s in sorted(glob.glob(A + "/*/M/out*.root"))] + [("B", "zmm15_" + s.split("/")[-2], s) for s in sorted(glob.glob(Bd + "/job*/out.root"))]
if len(sys.argv) > 2: SETS = [x for x in SETS if x[1] in sys.argv[2:]]
DRMAX, DRHAD, DZPU = 0.1, 0.05, 0.1
hL3, hTy, hG, hRel = Handle("std::vector<reco::io_v1::Muon>"), Handle("std::vector<int>"), Handle("std::vector<reco::io_v1::Muon>"), Handle("std::vector<reco::io_v1::Muon>")
hGen = Handle("std::vector<reco::io_v1::GenParticle>")
hx = Handle("ROOT::Math::PositionVector3D<ROOT::Math::Cartesian3D<float>,ROOT::Math::DefaultCoordinateSystemTag>")
def dR(e1, p1, e2, p2):
    dp = abs(p1 - p2)
    if dp > math.pi: dp = 2 * math.pi - dp
    return math.hypot(e1 - e2, dp)
def flavour(p):
    a = abs(p)
    return 5 if (a // 100) % 10 == 5 or (a // 1000) % 10 == 5 else (4 if (a // 100) % 10 == 4 or (a // 1000) % 10 == 4 else 0)
def classify_gen(g):   # copy of ext_b1.py lines 48-59
    m = g.mother(0) if g.numberOfMothers() else None
    while m and abs(m.pdgId()) in (13, 15): m = m.mother(0) if m.numberOfMothers() else None
    if m and abs(m.pdgId()) in (23, 24): return "prompt"
    fl = 0; stack = [g.mother(i) for i in range(g.numberOfMothers())]; seen = 0
    while stack and seen < 500:
        x = stack.pop(); seen += 1
        if not x: continue
        if abs(x.pdgId()) > 100: fl = max(fl, flavour(x.pdgId()))
        stack.extend(x.mother(i) for i in range(x.numberOfMothers()))
    return {5: "b", 4: "c", 0: "light"}[fl]
def viatau(g):
    m = g.mother(0) if g.numberOfMothers() else None
    while m and abs(m.pdgId()) == 13: m = m.mother(0) if m.numberOfMothers() else None
    return int(bool(m) and abs(m.pdgId()) == 15)
def near(eta, phi, gmu):
    return min([(dR(eta, phi, g.eta(), g.phi()), j) for j, (g, c) in enumerate(gmu)], default=(99., -1))
MU = ["set", "sample", "run", "lumi", "event", "i", "type", "pt", "eta", "phi", "q", "trk_pt", "trk_eta", "trk_phi", "trk_hits", "trk_vz", "trk_eq_mu", "dz_genvtx",
      "has_glb_entry", "isSA", "isGlb", "failed", "n_l3_chambers", "sa_dir_stored", "sa_eta", "sa_phi",
      "cls", "gen_dr", "gen_pt", "gen_eta", "gen_idx", "cls_trk", "gen_dr_trk", "gen_idx_trk", "cls_sa", "gen_dr_sa", "match_differs", "nolabel_sub",
      "near_gen_dr", "near_gen_pt", "near_gen_cls"]
GE = ["set", "sample", "run", "lumi", "event", "gen_idx", "pt", "eta", "phi", "via_tau", "acc24", "n_l3", "n_l3_fit", "n_t2_failed", "n_other_failed",
      "status", "best_type", "best_pt", "best_dr", "release_l3"]
fm = open(out + "_t2muons.csv", "w"); wm = csv.DictWriter(fm, MU); wm.writeheader()
fg = open(out + "_genprompt.csv", "w"); wg = csv.DictWriter(fg, GE); wg.writeheader()
seenA = set(); nev = {}; nskip = 0; nmu_all = {}; norder = 0; ntrkmiss = 0
for (st, s, f) in SETS:
    key = (st, s); nev[key] = 0; nmu_all[key] = [0, 0, 0, 0]   # all L3 muons, with fit, type 2, type 2 failed
    for ev in Events(f):
        a = ev.eventAuxiliary(); eid = (a.run(), a.luminosityBlock(), a.event())
        if st == "A": seenA.add(eid)
        elif eid in seenA: nskip += 1; continue
        nev[key] += 1
        ev.getByLabel(("muhltL3Muons", "type"), hTy); ev.getByLabel(("muhltL3Muons", ""), hL3); okG = ev.getByLabel(("muhltGlobalMuons", ""), hG)
        ev.getByLabel(("genParticles", ""), hGen); ev.getByLabel(("genParticles", "xyz0"), hx)
        okR = ev.getByLabel(("hltPhase2L3Muons", ""), hRel)
        mus = list(hL3.product()) if hL3.isValid() else []; ty = list(hTy.product()) if hTy.isValid() else []
        assert len(mus) == len(ty), "type vector and muon vector differ in size"
        G = list(hG.product()) if okG and hG.isValid() else []
        rel = [(x.eta(), x.phi()) for x in hRel.product()] if okR and hRel.isValid() else None
        zgen = hx.product().z()
        gens = [g for g in hGen.product() if g.status() == 1]
        gmu = [(g, classify_gen(g)) for g in gens if abs(g.pdgId()) == 13 and g.pt() > 1]
        ghad = [(g.eta(), g.phi()) for g in gens if abs(g.pdgId()) in (211, 321, 2212)]
        info = []
        for i, (m, t) in enumerate(zip(mus, ty)):
            tk = m.innerTrack()
            gm = [x for x in G if x.innerTrack().isNonnull() and x.innerTrack().key() == tk.key()]
            if gm and (i >= len(G) or G[i].innerTrack().key() != tk.key()): norder += 1
            isSA = int(bool(gm) and gm[0].isStandAloneMuon()); isGlb = int(bool(gm) and gm[0].isGlobalMuon())
            failed = int(isGlb == 0)
            nmu_all[key][0] += 1; nmu_all[key][1] += isGlb; nmu_all[key][2] += int(t == 2); nmu_all[key][3] += int(t == 2 and failed)
            info.append((m, t, isGlb))
            if t != 2: continue
            # the muon's own muon-system direction, if any is stored: standalone track of the L3 muon, else of the global-fit entry
            # FIXME: set B does not store hltGeneralTracks, so the tracker track cannot be read there. The muon's own p4 and vertex are used
            # (in set A the two are compared, column trk_eq_mu), and the track columns stay empty. Counted in the log.
            try: T = (tk.pt(), tk.eta(), tk.phi(), tk.numberOfValidHits(), tk.vz())
            except Exception: T = None; ntrkmiss += 1
            vz = T[4] if T else m.vz()
            sa = m.outerTrack() if m.outerTrack().isNonnull() else (gm[0].outerTrack() if gm and gm[0].outerTrack().isNonnull() else None)
            b = near(m.eta(), m.phi(), gmu); bt = near(T[1], T[2], gmu) if T else (99., -1); bs = near(sa.eta(), sa.phi(), gmu) if sa else (99., -1)
            def cl(x):
                if x[0] < DRMAX: return gmu[x[1]][1]
                return "nogen"
            sub = ""
            if cl(b) == "nogen":
                sub = "pileup" if abs(vz - zgen) > DZPU else ("hadron" if any(dR(m.eta(), m.phi(), e, p) < DRHAD for e, p in ghad) else "other")
            g = gmu[b[1]][0] if b[0] < DRMAX else None; gn = gmu[b[1]] if b[1] >= 0 else None
            wm.writerow(dict(set=st, sample=s, run=eid[0], lumi=eid[1], event=eid[2], i=i, type=t, pt="%.3f" % m.pt(), eta="%.4f" % m.eta(), phi="%.4f" % m.phi(), q=m.charge(),
                             trk_pt=("%.3f" % T[0] if T else ""), trk_eta=("%.4f" % T[1] if T else ""), trk_phi=("%.4f" % T[2] if T else ""), trk_hits=(T[3] if T else ""), trk_vz="%.3f" % vz,
                             trk_eq_mu=("" if not T else int(abs(T[1] - m.eta()) < 1e-4 and abs(T[2] - m.phi()) < 1e-4 and abs(T[0] - m.pt()) < 1e-3 * m.pt())),
                             dz_genvtx="%.3f" % (vz - zgen), has_glb_entry=int(bool(gm)), isSA=isSA, isGlb=isGlb, failed=failed, n_l3_chambers=m.matches().size(),
                             sa_dir_stored=int(sa is not None), sa_eta=("%.4f" % sa.eta() if sa else ""), sa_phi=("%.4f" % sa.phi() if sa else ""),
                             cls=cl(b), gen_dr="%.4f" % b[0], gen_pt=("%.3f" % g.pt() if g else ""), gen_eta=("%.4f" % g.eta() if g else ""), gen_idx=(b[1] if g else -1),
                             cls_trk=(cl(bt) if T else ""), gen_dr_trk=("%.4f" % bt[0] if T else ""), gen_idx_trk=(bt[1] if bt[0] < DRMAX else -1),
                             cls_sa=(cl(bs) if sa else ""), gen_dr_sa=("%.4f" % bs[0] if sa else ""),
                             match_differs=int((T is not None and (cl(b) != cl(bt) or (b[0] < DRMAX and bt[0] < DRMAX and b[1] != bt[1]))) or (sa is not None and cl(bs) != cl(b))),
                             nolabel_sub=sub, near_gen_dr="%.4f" % b[0], near_gen_pt=("%.3f" % gn[0].pt() if gn else ""), near_gen_cls=(gn[1] if gn else "")))
        for j, (g, c) in enumerate(gmu):
            if c != "prompt" or abs(g.eta()) >= 2.4 or g.pt() <= 8: continue
            mm = sorted([(dR(g.eta(), g.phi(), m.eta(), m.phi()), m, t, fit) for (m, t, fit) in info if dR(g.eta(), g.phi(), m.eta(), m.phi()) < DRMAX], key=lambda y: y[0])
            nfit = sum(1 for x in mm if x[3]); nt2f = sum(1 for x in mm if x[2] == 2 and not x[3]); nof = sum(1 for x in mm if x[2] != 2 and not x[3])
            status = "fit" if nfit else ("failed_type2_only" if nt2f else ("failed_other_type_only" if nof else "not_found"))
            wg.writerow(dict(set=st, sample=s, run=eid[0], lumi=eid[1], event=eid[2], gen_idx=j, pt="%.3f" % g.pt(), eta="%.4f" % g.eta(), phi="%.4f" % g.phi(), via_tau=viatau(g),
                             acc24=int(g.pt() > 24), n_l3=len(mm), n_l3_fit=nfit, n_t2_failed=nt2f, n_other_failed=nof, status=status,
                             best_type=(mm[0][2] if mm else ""), best_pt=("%.3f" % mm[0][1].pt() if mm else ""), best_dr=("%.4f" % mm[0][0] if mm else ""),
                             release_l3=("" if rel is None else int(any(dR(g.eta(), g.phi(), e, p) < DRMAX for e, p in rel)))))
    print("EVENTS set %s sample %s file %s events %d L3 muons %d with global fit %d type 2 %d type 2 failed %d" % (st, s, f, nev[key], *nmu_all[key])); sys.stdout.flush()
fm.close(); fg.close()
print("SKIPPED in set B (events already in set A): %d" % nskip)
print("global-fit entries found at a different index than the L3 muon: %d" % norder)
print("WARNING type-2 muons whose tracker track is not stored (muon p4 used): %d" % ntrkmiss)
print("done")
