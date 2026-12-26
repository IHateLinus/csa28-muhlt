"""Check of the master's muon settings runs (26 Dec 2026). NOT CHECKED. Decisions of its mu50 and r03 runs against our stored 23 Dec run, and the events that change against S7.
muhltIso025 value = R03 track sum / pT (already relative)."""
import pickle
K = '/ceph/users/yagil/hltmenu/muon-settings-v1/pkl/'; G = '/ceph/users/yagil/hltmenu/muon-default-2026-12-23-v1/ana/events_ours-fixL1_%s.pkl'
for s, g in (('zmm', 'zmm'), ('ttbar', 'ttbar_p1')):
    P = {v: pickle.load(open(K + '%s-%s.pkl' % (s, v), 'rb')) for v in ('S7', 'mu50', 'r03')}; A = {v: {e['id']: e for e in p['events']} for v, p in P.items()}
    d = pickle.load(open(G % g, 'rb')); R = {e['id']: e for e in d['events']}
    for v, path in (('mu50', 'HLT_Mu50_FromL1TkMuon'), ('r03', 'HLT_IsoMu24_FromL1TkMuon')):
        i, j = P['S7']['pathnames'].index(path), d['pathnames'].index(path); n = sum(A[v][k]['acc'][i] != R[k]['acc'][j] for k in A[v])
        print(s, v, path, 'accepts S7', sum(e['acc'][i] for e in A['S7'].values()), 'setting', sum(e['acc'][i] for e in A[v].values()), '| events compared with 23 Dec', len(A[v]), 'different', n)
        for k in A[v]:
            if A['S7'][k]['acc'][i] != A[v][k]['acc'][i]:
                print('  event', k[2], 'S7 only' if A['S7'][k]['acc'][i] else 'setting only', '| ours above 24 GeV', [(round(m['pt'], 2), round(m['eta'], 2), '%.4f' % m['muhltIso025'][1] if m['muhltIso025'] else None) for m in A[v][k]['mu'] or [] if m['pt'] > 24],
                      '| generator', [(round(q['pt'], 1), round(q['eta'], 2), q['cls']) for q in R[k]['gmu'] if q['pt'] > 20])
