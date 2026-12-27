"""Acceptance, L1 and HLT efficiency of the five muon paths, release and ours (27 Dec 2026).
usage: sigeff.py outdir sample=rel.pkl,ours.pkl ...   (tables from dump_sig.py). Writes outdir/table.md, l1_issues.md, check.txt, json of all counts.
Signature event: distinct generator muons above the path's own pT thresholds, |eta| < 2.4 (the L1 seeds' cut, the filters have none tighter), no margin.
  Prompt muons for Z, W, Z'. Muons from J/psi for EtaB.
Main numbers (his rule, relayed 27 Dec 11:1x): HLT = path fired / (signature and own L1 seed fired), L1 = seed fired / signature. No matching.
Matched numbers, in check.txt. L1: the path's seed fired and every leg has an L1 tracker muon of that seed within R_L1.
HLT given L1: path accepted and every leg has an object of the filter that cuts on it, and of the last filter that holds that leg, within 0.1.
Events with more muons than legs: one good assignment is enough. An HLT or L1 object may serve two legs in the main number (his 26 Dec 16:40),
the one-to-one count is in check.txt."""
import sys, os, math, json, pickle, itertools, collections
from scipy.stats import beta
R_L1 = 0.1; R_HLT = 0.1; ETA = 2.4
P = [('IsoMu24', 0, [24], [['hltL3crIsoL1TkSingleMu22L3f24QL3trkIsoRegionalNewFiltered0p07EcalHcalHgcalTrk']], [['muhltL3crIsoL1TkSingleMu22L3f24QTrkIso0p25']]),
     ('Mu50', 0, [50], [['hltL3fL1TkSingleMu22L3Filtered50Q']], [['muhltL3fL1TkSingleMu22L3Filtered50Q']]),
     ('Mu37_Mu27', 1, [37, 27], [['hltL3fL1DoubleMu155fFiltered37'], ['hltL3fL1DoubleMu155fPreFiltered27']], [['muhltL3fL1DoubleMu155fFiltered37'], ['muhltL3fL1DoubleMu155fPreFiltered27']]),
     ('Mu17_Mu8_TrkIso_DZ', 1, [17, 8], [['hltL3fL1DoubleMu155fFiltered17', 'hltDiMuon178RelTrkIsoFiltered0p4DzFiltered0p2'], ['hltDiMuon178RelTrkIsoFiltered0p4DzFiltered0p2']],
        [['muhltL3fL1DoubleMu155fFiltered17', 'muhltDiMuon178RelTrkIsoFiltered0p4DzFiltered0p2'], ['muhltDiMuon178RelTrkIsoFiltered0p4DzFiltered0p2']]),
     ('TriMu_10_5_5_DZ', 2, [10, 5, 5], [['hltL3fL1TkTripleMu533L3Filtered1055', 'hltL3fL1TkTripleMu533L31055DZFiltered0p2']] + 2 * [['hltL3fL1TkTripleMu533L31055DZFiltered0p2']],
        [['muhltL3fL1TkTripleMu533L3Filtered1055', 'muhltL3fL1TkTripleMu533L31055DZFiltered0p2']] + 2 * [['muhltL3fL1TkTripleMu533L31055DZFiltered0p2']])]
SEED = ['SingleTkMuon22', 'DoubleTkMuon15_7', 'TripleTkMuon5_3_3']
def dr(a, b):
    p = abs(a[2] - b[2]); return math.hypot(a[1] - b[1], min(p, 2 * math.pi - p))
def cp(k, n, a=0.3173):
    return (0. if k == 0 else beta.ppf(a / 2, k, n - k + 1), 1. if k == n else beta.ppf(1 - a / 2, k + 1, n - k)) if n else (float('nan'),) * 2
def cell(k, n):
    if n == 0: return 'no events'
    lo, hi = cp(k, n); return '%.1f %% [%.1f, %.1f] (%d/%d)' % (100. * k / n, 100 * lo, 100 * hi, k, n)
def gens(e, s): return [g for g in e['gen'] if abs(g[1]) < ETA and (g[5] if s == 'EtaB' else g[4])]
def tuples(gs, thr): return [t for t in itertools.permutations(gs, len(thr)) if all(g[0] > c for g, c in zip(t, thr))]
def near(g, objs, r): return {o for o in objs if dr(g, o) < r}
def distinct(sets): return any(len(set(c)) == len(c) for c in itertools.product(*sets))
def l1sets(e, seed, t): return [near(g, e['seed'][seed][1], R_L1) for g in t]
def hltsets(e, F, t):
    return [set.intersection(*[{(o[1], o[2]) for o in near(g, e['f'].get(f, []), R_HLT)} for f in fs]) for g, fs in zip(t, F)]
def judge(e, ip, menu, s):
    n, seed, thr, fr, fo = P[ip]; T = tuples(gens(e, s), thr)
    if not T: return None
    L = [l1sets(e, seed, t) for t in T]; H = [hltsets(e, (fr, fo)[menu], t) for t in T]
    l1 = e['seed'][seed][0] and any(all(x) for x in L); hlt = e['acc'][ip] and any(all(x) for x in H)
    return dict(l1=l1, hlt=hlt, acc=e['acc'][ip], seed=e['seed'][seed][0], l1one=e['seed'][seed][0] and any(distinct(x) for x in L), hltone=e['acc'][ip] and any(distinct(x) for x in H),
                same=e['acc'][ip] and any(all(a) and all(b) for a, b in zip(L, H)))
def load(spec):
    out = []
    for a in spec:
        s, f = a.split('='); r, o = [{e['id']: e for e in pickle.load(open(x, 'rb'))['events']} for x in f.split(',')]
        if set(r) != set(o): raise RuntimeError('%s: events differ, %d and %d' % (s, len(r), len(o)))
        for k in r:
            if r[k]['gen'] != o[k]['gen']: raise RuntimeError('generator muons differ')
        out.append((s, r, o))
    return out
if __name__ == '__main__':
    O = sys.argv[1]; os.makedirs(O, exist_ok=True); D = load(sys.argv[2:])
    T = open(O + '/table.md', 'w'); C = open(O + '/check.txt', 'w'); J = {}
    H = []; A = []
    for ip, p in enumerate(P):
        for s, r, o in D:
            js = [{k: judge(e, ip, m, s) for k, e in x.items()} for m, x in enumerate((r, o))]
            sig = [k for k in js[0] if js[0][k]]
            if not sig: continue
            N = len(r); n = len(sig); c = [collections.Counter() for _ in js]
            for m in (0, 1):
                for k in sig:
                    j = js[m][k]; c[m]['l1'] += j['l1']; c[m]['both'] += j['l1'] and j['hlt']; c[m]['one'] += j['l1one']; c[m]['bothone'] += j['l1one'] and j['hltone']
                    c[m]['acc|l1'] += j['l1'] and j['acc']; c[m]['hlt no l1'] += j['hlt'] and not j['l1']; c[m]['seed'] += j['seed']; c[m]['fired'] += j['seed'] and j['acc']; c[m]['same'] += j['l1'] and j['same']
            den = [c[m]['seed'] for m in (0, 1)]; num = [c[m]['fired'] for m in (0, 1)]
            H.append('| %s | %s | %d, %d | %s | %s |' % ((p[0], s) + tuple(den) + tuple(cell(num[m], den[m]) for m in (0, 1))))
            A.append('| %s | %s | %s | %s | %s |' % (p[0], s, cell(n, N), cell(den[0], n), cell(den[1], n)))
            b = [k for k in sig if js[0][k]['seed'] and js[1][k]['seed']]; h = [sum(js[m][k]['acc'] for k in b) for m in (0, 1)]
            only = [sum(js[m][k]['acc'] and not js[1 - m][k]['acc'] for k in b) for m in (0, 1)]
            print('%-20s %-6s seed fired in both menus: %d. Path fired release %d ours %d. only release %d only ours %d' % (p[0], s, len(b), h[0], h[1], only[0], only[1]), file=C)
            for m in (0, 1): print('   %-7s %s' % (('release', 'ours')[m], dict(c[m])), file=C)
            lost = [[k for k in sig if js[m][k]['seed'] and not js[m][k]['acc']] for m in (0, 1)]
            J['%s/%s' % (p[0], s)] = dict(events=N, sig=n, release=dict(c[0]), ours=dict(c[1]), both=[len(b)] + h + only, lost_release=lost[0], lost_ours=lost[1])
    print('HLT efficiency = path fired / (signature and the path\'s own L1 seed fired). N = that denominator, release then ours.\n\n| path | sample | N | release % (k) | ours % (k) |\n|---|---|---|---|---|\n' + '\n'.join(H), file=T)
    print('\nBefore the HLT, separately.\n\n| path | sample | acceptance = signature / all | release, L1 seed given signature | ours, L1 seed given signature |\n|---|---|---|---|---|\n' + '\n'.join(A), file=T)
    # L1: generator muons (legs of signature events) without an L1 muon of the seed
    I = open(O + '/l1_issues.md', 'w'); EB = [0, .83, 1.24, 1.6, 2.1, 2.4]; PB = [0, 10, 15, 25, 30, 50, 100, 1000, 1e5]
    print('Generator muons above the lowest leg threshold in signature events. Lost = no L1 tracker muon of the path seed within %.1f.\n' % R_L1, file=I)
    for ip in (0, 1, 2, 3, 4):
        n, seed, thr = P[ip][:3]
        for s, r, o in D:
            for var, B in (('abs eta', EB), ('pT', PB)):
                q = [[collections.Counter() for _ in B[1:]] for _ in (0, 1)]
                for m, x in enumerate((r, o)):
                    for e in x.values():
                        G = gens(e, s)
                        if not tuples(G, thr): continue
                        for g in G:
                            if g[0] <= min(thr): continue
                            v = abs(g[1]) if var == 'abs eta' else g[0]; i = next(i for i in range(len(B) - 1) if B[i] <= v < B[i + 1]); t = q[m][i]; t['n'] += 1
                            if near(g, e['seed'][seed][1], R_L1): continue
                            t['lost'] += 1; l = near(g, e['l1'], R_L1); t['no L1 muon' if not l else 'L1 muon not in the seed'] += 1
                if not any(t['n'] for t in q[0]): continue
                print('\n%s, %s, seed %s\n\n| %s | muons | release lost | of these no L1 muon | ours lost | of these no L1 muon |\n|---|---|---|---|---|---|' % (n, s, SEED[seed], var), file=I)
                for i, (a, b) in enumerate(zip(q[0], q[1])):
                    if a['n']: print('| %g to %g | %d | %d (%.1f %%) | %d | %d (%.1f %%) | %d |' % (B[i], B[i + 1], a['n'], a['lost'], 100. * a['lost'] / a['n'], a['no L1 muon'], b['lost'], 100. * b['lost'] / b['n'], b['no L1 muon']), file=I)
    json.dump(J, open(O + '/counts.json', 'w'), indent=1, default=list)
