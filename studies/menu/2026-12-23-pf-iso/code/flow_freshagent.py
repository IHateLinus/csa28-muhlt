# Copy of ~/csa28/hltmenu/reviews/muon-pf-flow-2026-12-23/flow.py (the fresh agent's, 23 Dec, not checked by a second agent), unchanged below,
# run on the PF isolation test outputs so that off (study B) and on are classified by the same code.
# PF muon identification flow (PFMuonAlgo.cc, CMSSW_20_1_0_pre5) for the muon collection that PF reads, one sample dir and menu.
# Usage: flow.py <dir> <menu R|M> <outfile>. Read only on the inputs.
import ROOT, sys, glob, math, json, collections
ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable(); ROOT.gSystem.Load("libDataFormatsFWLite"); ROOT.gSystem.Load("libDataFormatsMuonReco")
ROOT.gInterpreter.Declare('#include "DataFormats/MuonReco/interface/MuonSelectors.h"')
from DataFormats.FWLite import Events, Handle
d, menu, out = sys.argv[1], sys.argv[2], sys.argv[3]
PFMU = {"R": "hltPhase2L3Muons", "M": "muhltGlobalMuons"}[menu]   # PF muon input, from hltParticleFlowBlock/hltPfTrack/hltPfTICL/hltTopclusCharged config
files = sorted(glob.glob("%s/%s/*.root" % (d, menu)))
hg = Handle("std::vector<reco::io_v1::GenParticle>"); hm = Handle("std::vector<reco::io_v1::Muon>"); hp = Handle("std::vector<reco::io_v1::PFCandidate>")
ht = Handle("std::vector<reco::io_v1::Track>")
SEL = ROOT.muon
HP = ROOT.reco.TrackBase.qualityByName("highPurity")
def dphi(a, b):
    x = a - b
    while x > math.pi: x -= 2*math.pi
    while x < -math.pi: x += 2*math.pi
    return x
def dr(e1, p1, e2, p2): return math.hypot(e1-e2, dphi(p1, p2))
def key(c): return (c.pdgId(), c.status(), round(c.px(), 4), round(c.py(), 4), round(c.pz(), 4))
def literal_prompt(g):
    seen = set(); stack = [g.mother(i) for i in range(g.numberOfMothers())]
    while stack:
        m = stack.pop()
        if not m: continue
        k = key(m)
        if k in seen: continue
        seen.add(k)
        if abs(m.pdgId()) in (23, 24): return 1
        stack.extend(m.mother(i) for i in range(m.numberOfMothers()))
    return 0
def sel(m, t):
    try: return bool(SEL.isGoodMuon(m, t))
    except Exception: return None   # a reference the selector needs (segments, tracks) is not in the file
def avail(ref): return (not ref.isNull()) and ref.isAvailable()
def rel(t): return t.ptError() / t.pt()
# Each function returns (value, first failing condition or None). value None = could not be evaluated (track not in file).
def globalTight(m, sa, gl, tk):
    if not m.isGlobalMuon(): return False, "isGlobalMuon"
    if not m.isStandAloneMuon(): return False, "isStandAloneMuon"
    if m.isTrackerMuon():
        if gl is None: return None, "GlobalMuonPromptTight needs global track (not in file)"
        r = sel(m, SEL.GlobalMuonPromptTight)
        if r is None: return None, "GlobalMuonPromptTight not evaluable"
        if not r: return False, "GlobalMuonPromptTight"
        if not m.numberOfMatches() > 2:
            q = sel(m, SEL.TM2DCompatibilityTight)
            if q is None: return None, "TM2DCompatibilityTight not evaluable"
            if not q: return False, "nMatches>2 or TM2DCompatibilityTight"
        return True, None
    if sa is None or gl is None or tk is None: return None, "SA/global/inner track not in file"
    hp_ = sa.hitPattern()
    if hp_.numberOfValidMuonDTHits() < 22 and hp_.numberOfValidMuonCSCHits() < 15: return False, "SA DT>=22 or CSC>=15 hits"
    if sa.normalizedChi2() > 10.: return False, "SA chi2/ndf<=10"
    if rel(sa) > 0.20: return False, "SA dpT/pT<=0.2"
    if gl.normalizedChi2() > sa.normalizedChi2():
        return (True, None) if sa.pt() > tk.pt() else (False, "glb chi2>SA chi2 and SA pT<=trk pT")
    return (True, None) if rel(gl) < min(0.20, rel(sa)) else (False, "glb dpT/pT < min(0.2, SA dpT/pT)")
def trackerTight(m, tk):
    if not m.isTrackerMuon(): return False, "isTrackerMuon"
    if tk is None: return None, "inner track not in file"
    n = tk.hitPattern().numberOfValidTrackerHits()
    if m.isPhase2Muon() and abs(m.eta()) > 2.3: return (True, None) if n > 8 else (False, "nTrackerHits>8 (|eta|>2.3)")
    if n <= 12: return False, "nTrackerHits>12"
    q = sel(m, SEL.AllArbitrated)
    if q is None: return None, "AllArbitrated not evaluable"
    if not q: return False, "AllArbitrated"
    q = sel(m, SEL.TM2DCompatibilityTight)
    if q is None: return None, "TM2DCompatibilityTight not evaluable"
    if not q: return False, "TM2DCompatibilityTight"
    if rel(tk) > 0.10: return False, "trk dpT/pT<=0.1"
    return True, None
def isolated(m, sa, gl, tk):
    if not m.isIsolationValid(): return False, "isIsolationValid"
    if not m.isGlobalMuon(): return False, "isGlobalMuon"
    if sa is None or gl is None: return None, "SA/global track not in file"
    if not m.isTrackerMuon() and sa.hitPattern().numberOfValidMuonDTHits() == 0 and sa.hitPattern().numberOfValidMuonCSCHits() == 0:
        return False, "SA muon hits>0"
    s = min(gl.pt(), sa.pt())
    if m.isTrackerMuon():
        if tk is None: return None, "inner track not in file"
        s = min(s, tk.pt())
    return (True, None) if m.isolationR03().sumPt / s < 0.1 else (False, "sumPtR03/smallest pT<0.1")
def globalLoose(m, sa, gl, tk):
    if not m.isGlobalMuon(): return False, "isGlobalMuon"
    if not m.isStandAloneMuon(): return False, "isStandAloneMuon"
    if sa is None or gl is None: return None, "SA/global track not in file"
    hp_ = sa.hitPattern(); n = hp_.numberOfValidMuonDTHits() + 2*hp_.numberOfValidMuonCSCHits()
    if m.isPhase2Muon(): n += hp_.numberOfValidMuonGEMHits()
    if m.isTrackerMuon():
        if not gl.normalizedChi2() < 100.: return False, "glb chi2/ndf<100"
        q = sel(m, SEL.TMLastStationAngTight)
        if q is None: return None, "TMLastStationAngTight not evaluable"
        if not q: return False, "TMLastStationAngTight"
        if not n > 12: return False, "nMuonHits(DT+2CSC+GEM)>12"
        if not m.numberOfMatches() > 1: return False, "nMatches>1"
        return True, None
    if tk is None: return None, "inner track not in file"
    if n <= 15: return False, "nMuonHits>15"
    if sa.normalizedChi2() > 10.: return False, "SA chi2/ndf<=10"
    if rel(sa) > 0.20: return False, "SA dpT/pT<=0.2"
    if gl.normalizedChi2() > sa.normalizedChi2():
        return (True, None) if (sa.pt() > tk.pt() or gl.normalizedChi2() < 5.) else (False, "glb chi2>SA chi2 and (SA pT<=trk pT and glb chi2>=5)")
    return (True, None) if rel(gl) < min(0.20, rel(sa)) else (False, "glb dpT/pT < min(0.2, SA dpT/pT)")
def trackerLoose(m, tk):
    if not m.isTrackerMuon(): return False, "isTrackerMuon"
    if tk is None: return None, "inner track not in file"
    if rel(tk) > 0.20: return False, "trk dpT/pT<=0.2"
    if tk.pt() > 20.: return False, "trk pT<=20"
    q = sel(m, SEL.AllArbitrated)
    if q is None: return None, "AllArbitrated not evaluable"
    if not q: return False, "AllArbitrated"
    q = sel(m, SEL.TMLastStationAngTight)
    if q is None: return None, "TMLastStationAngTight not evaluable"
    if not q: return False, "TMLastStationAngTight"
    return True, None
def OR(*v):
    if any(x is True for x in v): return True
    if any(x is None for x in v): return None
    return False
rows = []; nev = 0
for f in files:
    for e in Events(f):
        nev += 1
        e.getByLabel(("genParticles", "", "HLTX"), hg); e.getByLabel((PFMU, "", "HLTX"), hm); e.getByLabel(("hltParticleFlowTmp", "", "HLTX"), hp)
        e.getByLabel(("hltGeneralTracks", "", "HLTX"), ht)
        gens = [(g.pt(), g.eta(), g.phi(), literal_prompt(g)) for g in hg.product() if g.status() == 1 and abs(g.pdgId()) == 13 and g.pt() > 3]
        # hltGeneralTracks product ID = the ID most PF charged-hadron trackRefs carry (hltPfTrack TkColList = hltGeneralTracks); checked below
        ids = collections.Counter(); idobj = {}
        for p in hp.product():
            if p.charge() != 0 and abs(p.pdgId()) == 211 and not p.trackRef().isNull():
                i = p.trackRef().id(); k = (i.processIndex(), i.productIndex()); ids[k] += 1
        gtid = ids.most_common(1)[0][0] if ids else None
        ntk = ht.product().size()
        pfm = []
        for p in hp.product():
            if abs(p.pdgId()) == 13:
                mr = p.muonRef()
                pfm.append((p.eta(), p.phi(), p.pt(), None if mr.isNull() else mr.key(), None if mr.isNull() else (mr.id().processIndex(), mr.id().productIndex()),
                            (mr.get().pt() if (not mr.isNull() and mr.isAvailable()) else None),
                            None if p.trackRef().isNull() else (p.trackRef().id().processIndex(), p.trackRef().id().productIndex())))
        for idx, m in enumerate(hm.product()):
            it = m.innerTrack(); r = dict(idx=idx, pt=m.pt(), eta=m.eta(), phi=m.phi())
            iid = None if it.isNull() else (it.id().processIndex(), it.id().productIndex())
            r["inner_null"] = it.isNull(); r["inner_id"] = iid; r["gt_id"] = gtid; r["inner_avail"] = avail(it)
            r["s1_inPFtracks"] = (iid is not None and iid == gtid)
            tk = it.get() if avail(it) else None
            gl = m.globalTrack().get() if avail(m.globalTrack()) else None
            sa = m.outerTrack().get() if avail(m.outerTrack()) else None
            r["trk_hp"] = None if tk is None else bool(tk.quality(HP))
            r["s1b_hp_or_glb"] = (True if m.isGlobalMuon() else r["trk_hp"])
            r.update(G=m.isGlobalMuon(), S=m.isStandAloneMuon(), T=m.isTrackerMuon(), P2=m.isPhase2Muon(), isoValid=m.isIsolationValid(),
                     nMatches=m.numberOfMatches(), sumPtR03=m.isolationR03().sumPt,
                     TM2DT=sel(m, SEL.TM2DCompatibilityTight), AllArb=sel(m, SEL.AllArbitrated),
                     TMLSAT=sel(m, SEL.TMLastStationAngTight))
            r["trk_nhits"] = None if tk is None else tk.hitPattern().numberOfValidTrackerHits()
            r["trk_rel"] = None if tk is None else rel(tk); r["trk_pt"] = None if tk is None else tk.pt()
            r["glb_chi2"] = None if gl is None else gl.normalizedChi2(); r["glb_rel"] = None if gl is None else rel(gl); r["glb_pt"] = None if gl is None else gl.pt()
            if sa is not None:
                h = sa.hitPattern(); r.update(sa_dt=h.numberOfValidMuonDTHits(), sa_csc=h.numberOfValidMuonCSCHits(), sa_gem=h.numberOfValidMuonGEMHits(),
                                              sa_chi2=sa.normalizedChi2(), sa_rel=rel(sa), sa_pt=sa.pt())
            r["GPT"] = None if gl is None else sel(m, SEL.GlobalMuonPromptTight)
            for name, (v, why) in (("globalTight", globalTight(m, sa, gl, tk)), ("trackerTight", trackerTight(m, tk)), ("isolated", isolated(m, sa, gl, tk)),
                                   ("globalLoose", globalLoose(m, sa, gl, tk)), ("trackerLoose", trackerLoose(m, tk))):
                r[name] = v; r[name + "_why"] = why
            r["isMuon"] = OR(r["globalTight"], r["trackerTight"], r["isolated"]); r["isLoose"] = OR(r["globalLoose"], r["trackerLoose"])
            best = min([(dr(m.eta(), m.phi(), x[0], x[1]), x) for x in pfm], default=(99., None), key=lambda y: y[0])
            r["pf_dr"] = best[0]; r["pf_ref_key"] = best[1][3] if best[1] else None; r["pf_trk_id"] = best[1][6] if best[1] else None; r["pf_ref_pt"] = best[1][5] if best[1] else None
            r["pf_ref_ok"] = bool(best[1] is not None and best[0] < 0.01 and best[1][3] == idx and best[1][5] is not None and abs(best[1][5] - m.pt()) < 1e-3)
            r["pf_any_ref"] = any(x[3] == idx and x[5] is not None and abs(x[5] - m.pt()) < 1e-3 for x in pfm)
            g = min([(dr(m.eta(), m.phi(), x[1], x[2]), x) for x in gens], default=(99., None), key=lambda y: y[0])
            r["gen_dr"] = g[0]; r["gen_pt"] = g[1][0] if g[1] else None; r["gen_prompt"] = g[1][3] if g[1] else None
            rows.append(r)
json.dump(dict(dir=d, menu=menu, coll=PFMU, nev=nev, rows=rows), open(out, "w"))
print("done", d, menu, nev, "events", len(rows), "muons")
