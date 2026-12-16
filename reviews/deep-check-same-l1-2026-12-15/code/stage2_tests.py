"""Deep check stage 2: variant tests of the A/B comparison from out/stage2_tables.pkl. Prints and writes out/stage2_tests.txt."""
import numpy as np, pickle, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import min_dr, region, REG
O = os.path.dirname(os.path.abspath(__file__)) + '/../out/'
T = pickle.load(open(O + 'stage2_tables.pkl', 'rb')); LOG = open(O + 'stage2_tests.txt', 'w')
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); LOG.write(s + '\n')
NE = 200000
def mdr(o, k, t, kt):
    """min dR of objects o[k] to list t[kt], same event"""
    return min_dr(o['gev'][k].astype(int), o['eta'][k], o['phi'][k], t['gev'][kt].astype(int), t['eta'][kt], t['phi'][kt], NE)
def par(t, x, odd): return (t['ev']['odd'][np.searchsorted(t['ev']['gev'], x['gev'])] == odd)
def selA(t, odd=1, ptmin=3.): a = t['A']; return (a['pt'] > ptmin) & par(t, a, odd)
def selB(t, odd=1, ptmin=3., ns='ns_q0.98', drl1=0.025, l1pt=2.0, strict=True, win=False, extra=None):
    b = t['B']; k = (b['pt'] > ptmin) & par(t, b, odd) & (b[ns] >= 2)
    if drl1 is not None: k &= (b['drl1'] < drl1)
    if win: k &= b['l1win'] == 1
    if extra is not None: k &= extra(b)
    return k
def eff(t, o, k, odd=1, dr=0.05, ptmin=3., one2one=False, reg=None, ptr=None):
    m = t['M']; km = (m['pt'] > ptmin) & (np.abs(m['eta']) < 2.4) & (m['r'] < 1) & par(t, m, odd)
    if reg is not None: km &= region(m['eta']) == reg
    if ptr is not None: km &= (m['pt'] >= ptr[0]) & (m['pt'] < ptr[1])
    r, j = mdr(m, km, o, k); f = r < dr
    if one2one:  # each object may find one muon only (the closest)
        jj = j[f]; rr = r[f]; keep = np.ones(len(jj), bool); order = np.argsort(rr); seen = set()
        for i in order:
            if jj[i] in seen: keep[i] = False
            seen.add(jj[i])
        ff = np.where(f)[0]; f[ff[~keep]] = False
    return int(f.sum()), int(km.sum()), f, km
def fakes(t, o, k, truth=lambda tr: (tr['pt'] > 2) & (tr['bx'] == 0), dr=0.05):
    tr = t['TR']; r, _ = mdr(o, k, tr, truth(tr)); return r >= dr
def nodd(t, odd=1): return int((t['ev']['odd'] == odd).sum())
def perev(t, o, k, fk, odd=1):
    e = t['ev']['gev'][t['ev']['odd'] == odd]; return np.bincount(np.searchsorted(e, o['gev'][k][fk]), minlength=len(e))
bs, zm, mb = T['BsToMuMu'], T['ZMM'], T['MinBias']
def line(name, kA_fn, kB_fn, odd=1, **kw):
    out = [name]
    for t in (bs, zm):
        for o, kf in (('A', kA_fn), ('B', kB_fn)):
            x, n, _, _ = eff(t, t[o], kf(t), odd, **{k: v for k, v in kw.items() if k in ('dr', 'one2one', 'ptmin')}); out.append(f'{x}/{n}')
    fa = fakes(mb, mb['A'], kA_fn(mb), **{k: v for k, v in kw.items() if k in ('truth',)}, dr=kw.get('fdr', 0.05)); fb = fakes(mb, mb['B'], kB_fn(mb), **{k: v for k, v in kw.items() if k in ('truth',)}, dr=kw.get('fdr', 0.05))
    pa, pb = perev(mb, mb['A'], kA_fn(mb), fa, odd), perev(mb, mb['B'], kB_fn(mb), fb, odd); dd = pa - pb; n = len(dd)
    out += [f'fakes A {pa.sum()} B {pb.sum()} of {n} ev', f'A-B per event {dd.mean():.4f} +- {dd.std(ddof=1)/np.sqrt(n):.4f}', f'events with fake A {int((pa>0).sum())} B {int((pb>0).sum())}']
    P(' | '.join(out)); return pa, pb
A1 = lambda t: selA(t, 1); B1 = lambda t: selB(t, 1)
P('columns: name | Bs A | Bs B | Z A | Z B | fakes | paired difference | events with >= 1 fake')
P('== 0 baseline (odd events)'); pa, pb = line('baseline', A1, B1)
rng = np.random.default_rng(1); n = len(pa); bsd = [(pa[i].sum() - pb[i].sum()) / n for i in (rng.integers(0, n, n) for _ in range(5000))]
P(f'  paired bootstrap over events of (A-B) fakes per event: 16-84% {np.quantile(bsd,.16):.4f} {np.quantile(bsd,.84):.4f}, 2.5-97.5% {np.quantile(bsd,.025):.4f} {np.quantile(bsd,.975):.4f}')
for r in range(3):
    ka = A1(mb) ; fa = fakes(mb, mb['A'], ka); kb = B1(mb); fb = fakes(mb, mb['B'], kb)
    pa_ = perev(mb, mb['A'], ka, fa & (region(mb['A']['eta'][ka]) == r)); pb_ = perev(mb, mb['B'], kb, fb & (region(mb['B']['eta'][kb]) == r)); dd = pa_ - pb_
    P(f'  {REG[r]}: fakes A {pa_.sum()} B {pb_.sum()}, A-B per event {dd.mean():.4f} +- {dd.std(ddof=1)/np.sqrt(n):.4f}')
# overlap of the fakes
ka = A1(mb); fa = fakes(mb, mb['A'], ka); kb = B1(mb); fb = fakes(mb, mb['B'], kb)
ia = np.where(ka)[0][fa]; ib = np.where(kb)[0][fb]
rab, _ = min_dr(mb['A']['gev'][ia].astype(int), mb['A']['eta'][ia], mb['A']['phi'][ia], mb['B']['gev'][ib].astype(int), mb['B']['eta'][ib], mb['B']['phi'][ib], NE)
rba, _ = min_dr(mb['B']['gev'][ib].astype(int), mb['B']['eta'][ib], mb['B']['phi'][ib], mb['A']['gev'][ia].astype(int), mb['A']['eta'][ia], mb['A']['phi'][ia], NE)
P(f'  fakes common to A and B (dR<0.01): A side {int((rab<0.01).sum())} of {len(ia)}, B side {int((rba<0.01).sum())} of {len(ib)}; A only {int((rab>=0.01).sum())}, B only {int((rba>=0.01).sum())}')
a = mb['A']
P('  A fakes: nearest general track (pt>2) within 0.01:', int((a['drtrk'][ia] < 0.01).sum()), '; that track has >=2 stations after pull cut:', int(((a['drtrk'][ia] < 0.01) & (a['trk_ns_pull'][ia] >= 2)).sum()),
  '; after pull and direction:', int(((a['drtrk'][ia] < 0.01) & (a['trk_ns_dir'][ia] >= 2)).sum()), '; A fake within 0.025 of an L1:', int((a['drl1'][ia] < 0.025).sum()), '; within 0.05:', int((a['drl1'][ia] < 0.05).sum()))
P('  A fakes by type bits (global=2, tracker=4, standalone=8):', dict(zip(*np.unique(a['type'][ia].astype(int) & 14, return_counts=True))), ' |eta|>2.4:', int((np.abs(a['eta'][ia]) > 2.4).sum()), ' B fakes |eta|>2.4:', int((np.abs(mb['B']['eta'][ib]) > 2.4).sum()))
P('  A fakes pt 3-4/4-5/5-10/>10:', np.histogram(a['pt'][ia], [3, 4, 5, 10, 1e9])[0], ' B fakes:', np.histogram(mb['B']['pt'][ib], [3, 4, 5, 10, 1e9])[0])
b = mb['B']; P('  B fakes by hit truth: muon', int((np.abs(b['pdg'][ib]) == 13).sum()), 'decay to muon', int(((np.abs(b['pdg'][ib]) != 13) & (b['mudec'][ib] >= 0)).sum()), 'no particle', int((b['pdg'][ib] == 0).sum()), 'other', int(((np.abs(b['pdg'][ib]) != 13) & (b['mudec'][ib] < 0) & (b['pdg'][ib] != 0)).sum()))
k = a['drtrk'][ia] < 0.01; P('  A fakes by hit truth of the nearest general track (those with one): muon', int((np.abs(a['trk_pdg'][ia][k]) == 13).sum()), 'decay to muon', int(((np.abs(a['trk_pdg'][ia][k]) != 13) & (a['trk_mudec'][ia][k] >= 0)).sum()), 'no particle', int((a['trk_pdg'][ia][k] == 0).sum()), 'other', int(((np.abs(a['trk_pdg'][ia][k]) != 13) & (a['trk_mudec'][ia][k] < 0) & (a['trk_pdg'][ia][k] != 0)).sum()))
P('== 1 L1 requirement')
for lab, t in (('BsToMuMu', bs), ('MinBias', mb)):
    l = t['L1']; P(f'  {lab}: L1 tracker muons {len(l["pt"])}, pt exactly <= 2.0: {int((l["pt"] <= 2.0).sum())}, min pt {l["pt"].min()}, quality values {dict(zip(*np.unique(l["qual"].astype(int), return_counts=True)))}')
    a = t['A']; k = selA(t, 1); P(f'  {lab}: A objects pt>3 odd {int(k.sum())}: within 0.025 of an L1 {int((a["drl1"][k]<0.025).sum())}, within 0.02 {int((a["drl1"][k]<0.02).sum())}, in the window |deta|<0.035,|dphi|<0.02 {int((a["l1win"][k]==1).sum())}, beyond 0.05 {int((a["drl1"][k]>=0.05).sum())}, beyond 0.3 {int((a["drl1"][k]>=0.3).sum())}')
    e = t['ev']; k0 = (e['odd'] == 1) & (e['nl2'] == 0); P(f'  {lab}: odd events with no L2 muon {int(k0.sum())} of {nodd(t)}; A objects (any pt) in them {int(e["nl3"][k0].sum())}; L1 tracker muons in them {int(e["nl1"][k0].sum())}; B objects in them {int(np.isin(t["B"]["gev"][selB(t,1)], e["gev"][k0]).sum())}; A pt>3 objects in events with L2 {int(np.isin(a["gev"][selA(t,1)], e["gev"][~k0]).sum())}')
line('A restricted to dR<0.025 of an L1', lambda t: selA(t, 1) & (t['A']['drl1'] < 0.025), B1)
line('B with the window |deta|<0.035,|dphi|<0.02 in place of dR', A1, lambda t: selB(t, 1, drl1=None, win=True))
line('B only in events with >= 1 L2 muon', A1, lambda t: selB(t, 1) & np.isin(t['B']['gev'], t['ev']['gev'][t['ev']['nl2'] > 0]))
line('B with |dxy| < 0.2 cm', A1, lambda t: selB(t, 1, extra=lambda b: np.abs(b['dxy']) < 0.2))
for dr in (0.01, 0.015, 0.02, 0.03, 0.04, 0.05, 0.1, 0.3, None): line(f'B L1 dR < {dr}', A1, lambda t: selB(t, 1, drl1=dr))
P('== 2 tuning: direction quantile and L1 dR, odd and even events')
for ns in ('ns_pull', 'ns_q0.999', 'ns_q0.995', 'ns_q0.99', 'ns_q0.98', 'ns_q0.95', 'ns_q0.98_oddderived'): line(f'B {ns}', A1, lambda t: selB(t, 1, ns=ns))
P('  even events (MinBias even events were used in no derivation; signal even events derived the cuts)')
line('baseline on EVEN events', lambda t: selA(t, 0), lambda t: selB(t, 0), odd=0)
line('EVEN events, direction cut derived on odd', lambda t: selA(t, 0), lambda t: selB(t, 0, ns='ns_q0.98_oddderived'), odd=0)
P('== 3 found rule')
for dr in (0.01, 0.02, 0.03, 0.1): line(f'found dR < {dr}', A1, B1, dr=dr)
line('found one object per muon (one to one)', A1, B1, one2one=True)
for t, lab in ((bs, 'BsToMuMu'), (zm, 'ZMM')):
    kb = selB(t, 1); x, n, f, km = eff(t, t['B'], kb); m = t['M']; im = np.where(km)[0]
    hit = np.zeros(len(im), bool); bset = set(zip(t['B']['gev'][kb].astype(int), t['B']['tp'][kb].astype(int)))
    # tp index in event is not stored in M (M is tp pt>2 subset), so use track identity: tp_trk vs B track is not stored either; use hit truth of B tracks: prompt muon tracks among B
    P(f'  {lab}: B objects with hit truth = signal muon (trk_tp>=0): {int((t["B"]["tp"][kb]>=0).sum())} of {int(kb.sum())}; true muons found by dR {x}')
    for o, kf in (('A', A1), ('B', B1)):
        k = kf(t); r, j = mdr(t[o], k, m, km); nm = np.bincount(j[r < 0.05], minlength=len(m['pt'])); P(f'  {lab} {o}: objects {int(k.sum())}, within 0.05 of a true muon {int((r<0.05).sum())}, true muons with 2 or more objects {int((nm>=2).sum())}, extra objects {int((nm[nm>=2]-1).sum())}')
P('== 4 fake rule')
line('truth pt > 0.5, in-time', A1, B1, truth=lambda tr: (tr['pt'] > 0.5) & (tr['bx'] == 0))
line('truth pt > 2, all bunch crossings', A1, B1, truth=lambda tr: tr['pt'] > 2)
line('truth pt > 3, in-time', A1, B1, truth=lambda tr: (tr['pt'] > 3) & (tr['bx'] == 0))
line('truth prompt only (r < 1 cm), pt > 2: decays in flight are fakes', A1, B1, truth=lambda tr: (tr['pt'] > 2) & (tr['bx'] == 0) & (tr['r'] < 1))
line('truth r < 100 cm, pt > 2', A1, B1, truth=lambda tr: (tr['pt'] > 2) & (tr['bx'] == 0) & (tr['r'] < 100))
line('fake dR 0.02', A1, B1, fdr=0.02); line('fake dR 0.1', A1, B1, fdr=0.1)
line('all objects count (no truth)', A1, B1, truth=lambda tr: tr['pt'] > 1e9)
line('objects |eta| < 2.4 only', lambda t: selA(t, 1) & (np.abs(t['A']['eta']) < 2.4), lambda t: selB(t, 1) & (np.abs(t['B']['eta']) < 2.4))
for pt in (4, 5, 8): line(f'objects and true muons pt > {pt}', lambda t: selA(t, 1, pt), lambda t: selB(t, 1, pt), ptmin=pt)
def dedup(t, o, k, dr=0.05):
    idx = np.where(k)[0]; idx = idx[np.argsort(-t[o]['pt'][idx])]; keep = []; kk = np.zeros(len(k), bool)
    for i in idx:
        if not any((t[o]['gev'][j] == t[o]['gev'][i]) and np.hypot(t[o]['eta'][j] - t[o]['eta'][i], (t[o]['phi'][j] - t[o]['phi'][i] + np.pi) % (2 * np.pi) - np.pi) < dr for j in keep): keep.append(i)
    kk[keep] = True; return kk
line('objects closer than 0.05 to a higher-pt object of the same method removed', lambda t: dedup(t, 'A', selA(t, 1)), lambda t: dedup(t, 'B', selB(t, 1)))
for lab, t in (('BsToMuMu', bs), ('MinBias', mb)):
    for o, kf in (('A', A1), ('B', B1)): k = kf(t); P(f'  {lab} {o}: objects {int(k.sum())}, removed as duplicates within 0.05: {int(k.sum() - dedup(t, o, k).sum())}, within 0.01: {int(k.sum() - dedup(t, o, k, 0.01).sum())}')
P('== 5 pT definition: A object against its nearest general track (dR < 0.01), odd events, BsToMuMu and MinBias')
for lab, t in (('BsToMuMu', bs), ('MinBias', mb)):
    a = t['A']; k = par(t, a, 1) & (a['drtrk'] < 0.01); r = a['trkpt'][k] / a['pt'][k]
    P(f'  {lab}: A objects (pt>2) {int(par(t,a,1).sum())}, with a general track pt>2 within 0.01: {int(k.sum())}; ratio track pt / A pt: median {np.median(r):.4f}, 16-84% {np.quantile(r,.16):.4f} {np.quantile(r,.84):.4f}, |ratio-1|>0.05: {int((np.abs(r-1)>0.05).sum())}')
    P(f'    A pt>3 with that track pt<=3: {int(((a["pt"][k]>3)&(a["trkpt"][k]<=3)).sum())}; A pt<=3 with that track pt>3: {int(((a["pt"][k]<=3)&(a["trkpt"][k]>3)).sum())}; A pt>3 with no general track (pt>2) within 0.01: {int((par(t,a,1)&(a["pt"]>3)&(a["drtrk"]>=0.01)).sum())} of {int((par(t,a,1)&(a["pt"]>3)).sum())}')
P('== 6 per region and pT, BsToMuMu odd: found A, B, of N; A only, B only')
for r in range(3):
    for lo, hi in ((3, 4), (4, 5), (5, 10), (10, 1e9), (3, 1e9)):
        xa, n, fa_, _ = eff(bs, bs['A'], A1(bs), reg=r, ptr=(lo, hi)); xb, n, fb_, _ = eff(bs, bs['B'], B1(bs), reg=r, ptr=(lo, hi)); ao, bo = int((fa_ & ~fb_).sum()), int((~fa_ & fb_).sum())
        P(f'  {REG[r]} pt {lo}-{hi}: A {xa} B {xb} of {n}; A only {ao}, B only {bo}; B-A = {(xb-xa)/max(n,1):+.3f} +- {np.sqrt(ao+bo-(ao-bo)**2/max(n,1))/max(n,1):.3f}')
for t, lab in ((bs, 'BsToMuMu'), (zm, 'ZMM')):
    xa, n, fa_, _ = eff(t, t['A'], A1(t)); xb, n, fb_, _ = eff(t, t['B'], B1(t)); ao, bo = int((fa_ & ~fb_).sum()), int((~fa_ & fb_).sum()); P(f'  {lab} all: A {xa} B {xb} of {n}; A only {ao}, B only {bo}; B-A = {(xb-xa)/n:+.4f} +- {np.sqrt(ao+bo-(ao-bo)**2/n)/n:.4f}')
P('== 7 equal operating point per region: B scan of the L1 dR, found in BsToMuMu and fakes in that region (objects by their own eta)')
for r in range(3):
    xa = eff(bs, bs['A'], A1(bs), reg=r)[0]; ka = A1(mb); fa_ = int((fakes(mb, mb['A'], ka) & (region(mb['A']['eta'][ka]) == r)).sum()); P(f'  {REG[r]}: A found {xa}, fakes {fa_}')
    for ns in ('ns_q0.98', 'ns_pull'):
        s = []
        for dr in (0.015, 0.02, 0.025, 0.03, 0.04, 0.05, 0.1, 0.3, None):
            kb = selB(mb, 1, ns=ns, drl1=dr); s.append(f'{dr}: {eff(bs, bs["B"], selB(bs, 1, ns=ns, drl1=dr), reg=r)[0]}/{int((fakes(mb, mb["B"], kb) & (region(mb["B"]["eta"][kb]) == r)).sum())}')
        P(f'    B {ns} found/fakes by L1 dR:', ', '.join(s))
LOG.close()
