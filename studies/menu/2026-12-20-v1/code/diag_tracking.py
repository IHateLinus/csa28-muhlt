"""Which tracking step loses the 12 good muons that have no HLT general track (21 Dec 2026, his "why does tracking miss these tracks? whats special
about them?"). NOT CHECKED. Input: rerun of the 24 diagnostic events keeping every track collection (diag_cfg.py with KEEP_TRACKING=1).
For each prompt generator muon (pT > 20, |eta| < 2.4): in each collection the nearest track within dR < 0.01 (its pT, chi2/ndof, pixel and outer
tracker layers with hits, lost hits inside, missing inner hits), and for hltInitialStepTracks the classifier score (MVAValues, aligned with the
tracks). Groups: the lost muons with no general track (out/diag_lost.txt) and the others. usage: diag_tracking.py > ../out/diag_tracking.txt"""
import math, re, statistics
from DataFormats.FWLite import Events, Handle

D = '/ceph/users/yagil/muhlt/menu-v1-v3rho/diag-lost-muons-tracking/out.root'
COLL = [('pixel tracks', 'hltPhase2PixelTracks'), ('initial step, before network', 'hltInitialStepTracks'),
        ('initial step, high purity', 'hltInitialStepTrackSelectionHighPurity'), ('general', 'hltGeneralTracks'),
        ('release L1-seeded pixel', 'hltPhase2L3FromL1TkMuonPixelTracks'), ('release iter0 L1-seeded', 'hltIter0Phase2L3FromL1TkMuonCtfWithMaterialTracks'),
        ('release iter2 L1-seeded', 'hltIter2Phase2L3FromL1TkMuonCtfWithMaterialTracks'), ('release outside-in', 'hltPhase2L3OIMuCtfWithMaterialTracks'),
        ('release merged', 'hltPhase2L3MuonMerged')]
txt = open('../out/diag_lost.txt').read(); notrk = set()
for blk in txt.split('\n== ')[1:]:
    m = re.match(r'(\S+) event (\d+): gen pT ([\d.]+) eta ([-+\d.]+)', blk)
    if m and 'cause: no general track' in blk:
        notrk.add((int(m.group(2)), round(float(m.group(4)), 2)))
hg, hv, hm = Handle('std::vector<reco::io_v1::GenParticle>'), Handle('std::vector<reco::io_v1::Vertex>'), Handle('std::vector<float>')
H = {c: Handle('std::vector<reco::io_v1::Track>') for _, c in COLL}


def dr(a, b, c, d):
    dp = (b - d + math.pi) % (2 * math.pi) - math.pi
    return math.hypot(a - c, dp)


SUB = {1: 'PXB', 2: 'PXF', 3: 'TIB', 4: 'TID', 5: 'TOB', 6: 'TEC'}


def layers(t):
    # valid (v) and missing (x) hits along the track, subdetector and layer, from the hit pattern stored in the track (Phase-2: PXB/PXF pixel, TOB/TID outer tracker)
    hp = t.hitPattern(); out = []
    for i in range(hp.numberOfAllHits(hp.TRACK_HITS)):
        h = hp.getHitPattern(hp.TRACK_HITS, i)
        if not hp.trackerHitFilter(h):
            continue
        out.append(f'{SUB.get(hp.getSubStructure(h), "?")}{hp.getLayer(h)}{"" if hp.validHitFilter(h) else "x"}')
    return ' '.join(out)


def desc(t):
    hp = t.hitPattern()
    return (f'pT {t.pt():6.1f} chi2/ndof {t.normalizedChi2():5.2f} pixel layers {hp.pixelLayersWithMeasurement()} outer layers '
            f'{hp.stripLayersWithMeasurement()} lost inside {hp.numberOfLostHits(hp.TRACK_HITS)} missing inner {hp.numberOfLostHits(hp.MISSING_INNER_HITS)}')


summ = {True: {}, False: {}}
for e in Events(D):
    ev = e.eventAuxiliary().event(); e.getByLabel('genParticles', hg)
    e.getByLabel('hltPhase2PixelVertices', hv); pv = [v.z() for v in hv.product()][:3] if hv.isValid() else []
    for g in hg.product():
        if not (abs(g.pdgId()) == 13 and g.status() == 1 and g.isPromptFinalState() and g.pt() > 20 and abs(g.eta()) < 2.4):
            continue
        lost = (ev, round(g.eta(), 2)) in notrk
        print(f'\n== event {ev} {"LOST, no general track" if lost else "other"}: gen pT {g.pt():.1f} eta {g.eta():+.3f} phi {g.phi():+.3f} vz {g.vz():+.2f}'
              f' | first pixel vertices z {", ".join(f"{z:+.2f}" for z in pv)}')
        for nm, c in COLL:
            e.getByLabel(c, H[c])
            if not H[c].isValid():
                print(f'  {nm:30s} collection absent'); continue
            trk = list(H[c].product())
            best = min(((dr(g.eta(), g.phi(), t.eta(), t.phi()), j) for j, t in enumerate(trk)), default=(9., -1))
            found = best[0] < 0.01
            summ[lost].setdefault(nm, [0, 0]); summ[lost][nm][0] += found; summ[lost][nm][1] += 1
            line = f'  {nm:30s} ' + (f'dR {best[0]:.4f} ' + desc(trk[best[1]]) if found else f'none within 0.01 (nearest {best[0]:.3f})')
            if found and c == 'hltInitialStepTracks':
                e.getByLabel(('hltInitialStepTrackTorchClassifierOutput', 'MVAValues'), hm)
                if hm.isValid() and best[1] < hm.product().size():
                    line += f' | network score {hm.product()[best[1]]:.3f}'
            if found and c == 'hltPhase2L3MuonMerged':
                line += ' | hits ' + layers(trk[best[1]])
            print(line)
print('\nFound within dR 0.01, per collection: lost muons (no general track) | other muons')
for nm, _ in COLL:
    a, b = summ[True].get(nm, [0, 0]), summ[False].get(nm, [0, 0])
    print(f'  {nm:30s} {a[0]:3d} of {a[1]:3d} | {b[0]:3d} of {b[1]:3d}')
