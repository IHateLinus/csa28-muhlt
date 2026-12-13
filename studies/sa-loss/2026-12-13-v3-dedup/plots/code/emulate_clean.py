# gmt-dedup plots: python emulation of BypassSAMuonCleaner::cleanTFMuons (plugins/BypassSAMuonCleaner.cc of this study),
# used only to scan the tolerance interStubDPhiMax beyond the three values run with cmsRun (0.001, 0.03, 0.03 + eta/z).
# Inputs (study tables, no cmsRun): tables/kmtf-<s>.csv (KMTF prompt, pre-clean), tables/byp-<s>.csv (fwd = translator output
#   fwdr120bz pre-clean OMTF/EMTF, sa = final r120bz), tables/dedup-<s>-<n>.csv (final collections of the cmsRun variants),
#   and the probe-v7 ntuples (truth), same truth and matching rules as code/eff_dedup.py.
# Emulated exactly as in the C++: intra-TF cleanTF (operator== on etaReg, phiReg, depth, id, coord1, coord2, quality, bx, eta1,
#   eta2, etaQ, type; lower hwQual loses shared stubs; keep >= 2 stubs) for OMTF and EMTF, each side (pos, neg) separately;
#   sort (32-slot swap network on int(pt), keep at most 12 with stubs); interTFClean (OMTF loses stubs matching any EMTF stub,
#   kept if >= 2 stubs; BMTF loses stubs matching any cleaned-OMTF stub, kept if > 1 stub); final sort.
#   Stub match in interTFClean: operator==, or (tol >= 0) same type, etaReg, phiReg, depth, bx and |dphi(offline_coord1)| <= tol
#   (and |d offline_eta1| <= detamax for endcap, <= dzmax for barrel, when those are >= 0).
# FIXME: offline_coord1 is known only to the 1e-6 rad precision of the CSV dump, so tolerances below ~1e-6 are not emulated
#   faithfully. The C++ compares in float; this emulation compares in double.
# Validation: tol = -1 must give the stored final r120bz (byp sa) candidate by candidate, and tol = 0.001, 0.03 and
#   (0.03, 0.01, 5) must give the stored cmsRun outputs r120bzd1, r120bzd30, r120bzd30e (dedup csv), candidate by candidate.
# usage: python3 emulate_clean.py <sample> <study dir> <dedup tag e.g. singlemu-500> <out prefix> <ntuple files...>
import sys, collections, numpy as np, pandas as pd, uproot
sample, sd, dtag, outp, nt = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
EQ = ['etaReg', 'phiReg', 'depth', 'id', 'coord1', 'coord2', 'quality', 'bx', 'eta1', 'eta2', 'etaQ', 'type']
key = ['run', 'lumi', 'evt']

def load(f, colls):
    d = pd.read_csv(f)
    ev = d[d.coll == '_event_'][key]
    d = d[d.coll.isin(colls)]
    cands = collections.defaultdict(list)
    for (r, l, e, c, i), g in d.groupby(key + ['coll', 'imu'], sort=False):
        m = g.iloc[0]
        st = [dict(eq=tuple(int(x) for x in s[EQ]), type=int(s.type), ch=(int(s.type), int(s.etaReg), int(s.phiReg), int(s.depth), int(s.bx)),
                   oc1=float(s.oc1), oe1=float(s.oe1), layer=int(s.tfLayer)) for _, s in g[g['is'] >= 0].sort_values('is').iterrows()]
        cands[(r, l, e, c)].append(dict(imu=int(i), tf=int(m.tf), pt=float(m.pt), eta=float(m.eta), phi=float(m.phi),
                                        q=int(m.hwQual), stubs=st))
    return set(map(tuple, ev.values)), cands

def overlap_clean(src, other, eq):  # BypassSAMuonCleaner::overlapCleanTrack, operator== only
    keep = not ((eq and src['q'] <= other['q']) or ((not eq) and src['q'] < other['q']))
    oe = [s['eq'] for s in other['stubs']]
    src['stubs'] = [s for s in src['stubs'] if keep or s['eq'] not in oe]

def clean_tf(lst, minst=2):
    out = []
    for i in range(len(lst)):
        s = dict(lst[i]); s['stubs'] = list(s['stubs'])
        for j in range(len(lst)):
            if i != j: overlap_clean(s, lst[j], False)
        if len(s['stubs']) >= minst: out.append(s)
    return out

def gsort(lst):
    a = list(lst) + [dict(pt=0.0, stubs=[], tf=-1)] * (32 - len(lst)) if len(lst) < 32 else list(lst)
    for _ in range(16):
        for st in (0, 1):
            for i in range(st, 31 if st else 32, 2):
                if not (int(a[i]['pt']) > int(a[i + 1]['pt'])): a[i], a[i + 1] = a[i + 1], a[i]
    return [t for t in a if t['stubs']][:12]

def same_inter(a, b, tol, deta, dz):
    if a['eq'] == b['eq']: return True
    if tol < 0 or a['ch'] != b['ch']: return False
    dp = (a['oc1'] - b['oc1'] + np.pi) % (2 * np.pi) - np.pi
    if abs(dp) > tol: return False
    de = abs(a['oe1'] - b['oe1'])
    if a['type'] == 1 and dz >= 0 and de > dz: return False
    if a['type'] == 0 and deta >= 0 and de > deta: return False
    return True

def inter_clean(src, other, tol, deta, dz):
    src['stubs'] = [s for s in src['stubs'] if not any(same_inter(s, o, tol, deta, dz) for o in other['stubs'])]

def clean(muons, tol, deta=-1., dz=-1.):
    by = collections.defaultdict(list)
    for m in muons: by[m['tf']].append(m)
    om = clean_tf(by[2], 2) + clean_tf(by[1], 2); om = gsort(om)
    em = clean_tf(by[4]) + clean_tf(by[3]); em = gsort(em)
    out = list(em)
    for o in om:
        s = dict(o); s['stubs'] = list(s['stubs'])
        for e in em: inter_clean(s, e, tol, deta, dz)
        if len(s['stubs']) >= 2: out.append(s)
    for b in by[0]:
        s = dict(b); s['stubs'] = list(s['stubs'])
        for o in om: inter_clean(s, o, tol, deta, dz)
        if len(s['stubs']) > 1: out.append(s)
    return gsort(out)

def sig(m):  # candidate identity for comparisons with the stored outputs: exact on tf, nstub, layers; kinematics compared by close()
    return (int(m['tf']), len(m['stubs']), ''.join(sorted(str(s['layer']) for s in m['stubs'])), m['pt'], m['eta'], m['phi'])

def close(a, b):  # lists of sig tuples; kinematics agree within 2e-4 (the dedup dump keeps 4 decimals, the stub dump 5)
    a, b = sorted(a), sorted(b)
    return len(a) == len(b) and all(x[:3] == y[:3] and all(abs(u - v) < 2e-4 for u, v in zip(x[3:], y[3:])) for x, y in zip(a, b))

evK, K = load(f'{sd}/tables/kmtf-{sample}.csv', ['kmtf'])
evB, B = load(f'{sd}/tables/byp-{sample}.csv', ['fwd', 'sa'])
assert evK == evB, 'event lists differ'
events = sorted(evB)
pre = {k: K.get(k + ('kmtf',), []) + B.get(k + ('fwd',), []) for k in events}
# stored outputs
dd = pd.read_csv(f'{sd}/tables/dedup-{dtag}.csv', dtype={'stub_layers': str}); dd = dd[dd.coll != '_event_']
stored = collections.defaultdict(list)
for _, r in dd.iterrows():
    tf = int(r.tf)
    stored[(r.coll, (r.run, r.lumi, r.evt))].append((tf, int(r.nstub), ''.join(sorted(str(r.stub_layers) if r.nstub else '')), r.pt, r.eta, r.phi))
fin = {k: [sig(m) for m in B.get(k + ('sa',), [])] for k in events}
VAL = [('r120bz', -1., -1., -1.), ('r120bzd1', 0.001, -1., -1.), ('r120bzd30', 0.03, -1., -1.), ('r120bzd30e', 0.03, 0.01, 5.)]
print(f'##### {sample}: events {len(events)}; validation of the emulation against stored outputs, candidate by candidate')
for c, tol, de, dz in VAL:
    nbad = ntot = 0
    for k in events:
        em = [sig(m) for m in clean(pre[k], tol, de, dz)]
        ntot += len(em)
        if not close(em, stored[(c, k)]): nbad += 1
        if c == 'r120bz' and not close(em, fin[k]): nbad += 1000
    print(f'  {c:10s} tol={tol:7.3f} deta={de:5.2f} dz={dz:4.1f}: emulated SA {ntot}, events differing from stored cmsRun output {nbad}')
# truth (same as code/eff_dedup.py)
def dphi(a, b): return (np.asarray(a) - b + np.pi) % (2 * np.pi) - np.pi
def region(ae): return 'barrel' if ae < 0.83 else ('overlap' if ae < 1.24 else ('endcap' if ae < 2.4 else None))
TR, ALL = {}, {}
for f in nt:
    A = uproot.open(f)['probe/t'].arrays(['run', 'lumi', 'evt', 'tp_pt', 'tp_eta', 'tp_vx', 'tp_vy'] + [f'tp_{s}_{c}' for s in ('csc1', 'csc2', 'dt1', 'dt2') for c in ('eta', 'phi')], library='np')
    for i in range(len(A['run'])):
        k = (int(A['run'][i]), int(A['lumi'][i]), int(A['evt'][i]))
        if k not in evB: continue
        pos = {st: (A[f'tp_{st}_eta'][i], A[f'tp_{st}_phi'][i]) for st in ('csc1', 'csc2', 'dt1', 'dt2')}
        ALL[k] = [(e, p) for st in pos for e, p in zip(*pos[st]) if e > -900]
        TR[k] = []
        for j in range(len(A['tp_pt'][i])):
            if not (np.hypot(A['tp_vx'][i][j], A['tp_vy'][i][j]) < 1 and A['tp_pt'][i][j] > 2): continue
            reg = region(abs(A['tp_eta'][i][j]))
            if reg is None: continue
            refs = [(pos[st][0][j], pos[st][1][j]) for st in ('csc2', 'dt2') if pos[st][0][j] > -900]
            if not refs: refs = [(pos[st][0][j], pos[st][1][j]) for st in ('csc1', 'dt1') if pos[st][0][j] > -900]
            if refs: TR[k].append((reg, refs))
assert set(TR) == evB, 'truth events differ from study events'
TOL = sorted(set([-1., 0., 0.001, 0.03] + list(np.round(np.logspace(-6, np.log10(np.pi), 64), 8))))
rows = []
for tol in TOL:
    r = dict(sample=sample, events=len(events), tol=tol, sa=0, bmtf=0, omtf=0, emtf=0, unmatched=0, unm_bmtf=0, unm_omtf=0, unm_emtf=0)
    for reg in ('barrel', 'overlap', 'endcap'): r.update({f'{reg}_N': 0, f'{reg}_found': 0, f'{reg}_dup': 0})
    for k in events:
        out = clean(pre[k], tol)
        r['sa'] += len(out)
        for m in out:
            nm = {0: 'bmtf', 1: 'omtf', 2: 'omtf', 3: 'emtf', 4: 'emtf'}[m['tf']]; r[nm] += 1
            if not any(np.hypot(m['eta'] - e, dphi(m['phi'], p)) < 0.3 for e, p in ALL[k]): r['unmatched'] += 1; r['unm_' + nm] += 1
        for reg, refs in TR[k]:
            n = sum(any(np.hypot(m['eta'] - e, dphi(m['phi'], p)) < 0.1 for e, p in refs) for m in out)
            r[f'{reg}_N'] += 1; r[f'{reg}_found'] += n > 0; r[f'{reg}_dup'] += n >= 2
    rows.append(r)
S = pd.DataFrame(rows); S.to_csv(outp + '_scan.csv', index=False)
print(S[['tol', 'sa', 'bmtf', 'omtf', 'emtf', 'unmatched', 'barrel_found', 'barrel_dup', 'overlap_found', 'overlap_dup', 'endcap_found', 'endcap_dup']].to_string(index=False))
