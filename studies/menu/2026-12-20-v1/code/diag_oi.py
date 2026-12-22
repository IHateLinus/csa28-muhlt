"""Why the release outside-in step finds only 3 of the 12 lost muons with no HLT general track (21 Dec 2026, his question 16:10 PT via the
menu session, "why are these 12 are not picked by the outside-in"). NOT CHECKED. Input: the stored rerun of the 24 diagnostic events
(diag_cfg.py with KEEP_TRACKING=1). Per lost muon: the nearest standalone muon (hltL2MuonsFromL1TkMuon) and whether it was handed to the
outside-in step (hltPhase2L3MuonFilter:L2MuToReuse, the standalone muons the inside-out step did not already match), then the nearest
outside-in track before (hltPhase2L3OIMuCtfWithMaterialTracks) and after (hltPhase2L3OIMuonTrackSelectionHighPurity) the quality selection,
and the release inside-out tracks (hltPhase2L3MuonFilter:L3IOTracksFiltered). Seeds are not stored, so "seed made, no track" cannot be told
from "no seed" (FIXME: needs a rerun keeping the outside-in seeds). usage: diag_oi.py > ../out/diag_oi.txt"""
import math, re
from DataFormats.FWLite import Events, Handle
D = '/ceph/users/yagil/muhlt/menu-v1-v3rho/diag-lost-muons-tracking/out.root'
C = [('standalone', ('hltL2MuonsFromL1TkMuon', '')), ('given to outside-in', ('hltPhase2L3MuonFilter', 'L2MuToReuse')),
     ('outside-in before selection', ('hltPhase2L3OIMuCtfWithMaterialTracks', '')), ('outside-in high purity', ('hltPhase2L3OIMuonTrackSelectionHighPurity', '')),
     ('inside-out L1-seeded, filtered', ('hltPhase2L3MuonFilter', 'L3IOTracksFiltered'))]
notrk = set()
for blk in open('../out/diag_lost.txt').read().split('\n== ')[1:]:
    m = re.match(r'(\S+) event (\d+): gen pT ([\d.]+) eta ([-+\d.]+)', blk)
    if m and 'cause: no general track' in blk:
        notrk.add((int(m.group(2)), round(float(m.group(4)), 2)))
hg = Handle('std::vector<reco::io_v1::GenParticle>'); H = {k: Handle('std::vector<reco::io_v1::Track>') for k, _ in C}
def dr(a, b, c, d): return math.hypot(a - c, (b - d + math.pi) % (2 * math.pi) - math.pi)
n = 0
for e in Events(D):
    ev = e.eventAuxiliary().event(); e.getByLabel('genParticles', hg)
    for g in hg.product():
        if not (abs(g.pdgId()) == 13 and g.status() == 1 and g.isPromptFinalState() and g.pt() > 20 and abs(g.eta()) < 2.4): continue
        if (ev, round(g.eta(), 2)) not in notrk: continue
        n += 1; out = []
        for k, (lab, ins) in C:
            e.getByLabel(lab, ins, H[k])
            if not H[k].isValid(): out.append(f'{k}: product absent'); continue
            best = min(((dr(g.eta(), g.phi(), t.eta(), t.phi()), t.pt()) for t in H[k].product()), default=None)
            out.append(f'{k}: ' + ('none in event' if best is None else f'nearest dR {best[0]:.3f} pT {best[1]:.1f}'))
        print(f'event {ev} gen pT {g.pt():.1f} eta {g.eta():+.3f} | ' + ' | '.join(out))
print(f'lost muons with no general track found here: {n}')
