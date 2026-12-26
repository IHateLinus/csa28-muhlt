"""Type 4 muons (no L1 match) as path legs, from the 23 Dec per-event tables (ours-fixL1, type 2 on, R03 isolation). 26 Dec 2026. NOT CHECKED.
For each path that accepted: every filter's stored objects are matched to muhltL3Muons (dR < 1e-3, pT within 1e-3). The type 4 legs are removed and
the filter counts (minN) tested again; for pair (DZ) filters at least 2 (dimuon) or 3 (TriMu) legs must stay. An accept "relies on type 4" when a filter then
falls below its count. Type 2 (L1 standalone, no L1 tracker muon) is counted the same way, apart."""
import pickle, math, glob
D = lambda a, b, c, d: math.hypot(a - c, (b - d + math.pi) % (2 * math.pi) - math.pi)
P = {'HLT_IsoMu24_FromL1TkMuon': {'muhltL3fL1TkSingleMu22L3Filtered24Q': 1, 'muhltL3crIsoL1TkSingleMu22L3f24QTrkIso0p25': 1},
     'HLT_Mu50_FromL1TkMuon': {'muhltL3fL1TkSingleMu22L3Filtered50Q': 1},
     'HLT_Mu37_Mu27_FromL1TkMuon': {'muhltL3fL1DoubleMu155fPreFiltered27': 2, 'muhltL3fL1DoubleMu155fFiltered37': 1},
     'HLT_Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon': {'muhltL3fL1DoubleMu155fPreFiltered8': 2, 'muhltL3fL1DoubleMu155fFiltered17': 1, 'muhltDiMuon178RelTrkIsoFiltered0p4': 2, 'muhltDiMuon178RelTrkIsoFiltered0p4DzFiltered0p2': 2},
     'HLT_TriMu_10_5_5_DZ_FromL1TkMuon': {'muhltL3fL1TkTripleMu533PreFiltered555': 3, 'muhltL3fL1TkTripleMu533L3Filtered1055': 1, 'muhltL3fL1TkTripleMu533L31055DZFiltered0p2': 3},
     'HLT_IsoMu20_eta2p1_LooseDeepTauPFTauHPS27_eta2p1_CrossL1': {'muhltL3fL1TkSingleMu18Filtered20': 1, 'muhltL3crIsoL1TkSingleMu18f20TrkIso0p25': 1}}
print('%-14s %-14s %7s %7s %18s %18s %18s' % ('sample', 'path', 'events', 'accepts', 'a type 4 passes', 'rely on type 4', 'rely on type 2'))
det = []; un = 0
for f in sorted(glob.glob('/ceph/users/yagil/hltmenu/muon-default-2026-12-23-v1/ana/events_ours-fixL1_*.pkl')):
    d = pickle.load(open(f, 'rb')); s = f.split('fixL1_')[1][:-4]
    for p, F in P.items():
        ip = d['pathnames'].index(p); n = a4 = r4 = r2 = 0
        for e in d['events']:
            if not e['acc'][ip]: continue
            n += 1; hit4 = rel4 = rel2 = False; legs = []
            for flt, k in F.items():
                ty = []; seen = set()
                for o in e['fobj'].get(flt, []):
                    key = (round(o[0], 3), round(o[1], 4), round(o[2], 4))
                    if key in seen: continue   # a DZ filter stores a muon once per pair
                    seen.add(key); c = [m for m in e['mu'] or [] if D(m['eta'], m['phi'], o[1], o[2]) < 1e-3 and abs(m['pt'] / o[0] - 1) < 1e-3]
                    if len(c) != 1: un += 1; ty.append(None); continue
                    ty.append(c[0]['type']); g = [(D(q['eta'], q['phi'], o[1], o[2]), q['cls'], round(q['pt'], 1)) for q in e['gmu']]; g = min(g) if g else None
                    legs.append((flt[-22:], round(o[0], 1), round(o[1], 2), c[0]['type'], (g[1], g[2]) if g and g[0] < .05 else 'no gen mu'))
                if len(ty) < k: raise SystemExit('fewer legs than the filter asks %s %s %s' % (s, e['id'], flt))
                hit4 |= 4 in ty; rel4 |= sum(t != 4 for t in ty) < k; rel2 |= sum(t != 2 for t in ty) < k
            a4 += hit4; r4 += rel4; r2 += rel2
            if rel4: det.append((s, p.split('_From')[0][4:22], e['id'], [l for l in legs if l[3] == 4][:3]))
        if n: print('%-14s %-14s %7d %7d %18d %18d %18d' % (s, p[4:18], len(d['events']), n, a4, r4, r2))
print('legs without a unique muon match', un)
for x in det: print(*x)
