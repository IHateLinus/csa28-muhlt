"""Deep check stage 2, extra: other signal samples, the L2 gate of method A by region, B at the fake rate of A, hit-truth reading of fakes."""
import sys, os, io, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    import stage2_tests as s
import numpy as np
from lib import region, REG
T = s.T; L = open(s.O + 'stage2_extra.txt', 'w')
def P(*a):
    x = ' '.join(str(v) for v in a); print(x); L.write(x + '\n')
P('== other samples, odd events: found A, B of N (A only, B only)')
for lab, t in T.items():
    if lab == 'MinBias': continue
    xa, n, fa, _ = s.eff(t, t['A'], s.A1(t)); xb, n, fb, _ = s.eff(t, t['B'], s.B1(t)); P(f'  {lab}: A {xa} B {xb} of {n} (A only {int((fa&~fb).sum())}, B only {int((~fa&fb).sum())})')
P('== L2 gate: true muons (BsToMuMu, odd) in events without any L2 muon, and found by A and B there and elsewhere')
bs, mb = T['BsToMuMu'], T['MinBias']
xa, n, fa, km = s.eff(bs, bs['A'], s.A1(bs)); xb, n, fb, _ = s.eff(bs, bs['B'], s.B1(bs)); m = bs['M']; im = np.where(km)[0]
nol2 = np.isin(m['gev'][im], bs['ev']['gev'][bs['ev']['nl2'] == 0]); rg = region(m['eta'][im])
for r in (0, 1, 2, None):
    k = np.ones(len(im), bool) if r is None else rg == r
    P(f"  {'all' if r is None else REG[r]}: muons {int(k.sum())}, in events without L2 {int((k&nol2).sum())}: found there A {int((fa&k&nol2).sum())} B {int((fb&k&nol2).sum())}; in events with L2 ({int((k&~nol2).sum())}): A {int((fa&k&~nol2).sum())} B {int((fb&k&~nol2).sum())}, A only {int((fa&~fb&k&~nol2).sum())}, B only {int((~fa&fb&k&~nol2).sum())}")
kb = s.B1(mb); fk = s.fakes(mb, mb['B'], kb); g = np.isin(mb['B']['gev'][kb], mb['ev']['gev'][mb['ev']['nl2'] == 0]); rb = region(mb['B']['eta'][kb])
P('  MinBias odd: B fakes in events without L2', int((fk & g).sum()), 'by region', [int((fk & g & (rb == r)).sum()) for r in range(3)], '; with L2', int((fk & ~g).sum()), 'by region', [int((fk & ~g & (rb == r)).sum()) for r in range(3)])
ka = s.A1(mb); fa_ = s.fakes(mb, mb['A'], ka); pa = s.perev(mb, mb['A'], ka, fa_); pb = s.perev(mb, mb['B'], kb, fk & ~g); d = pa - pb
P(f'  events with L2 only: fakes A {pa.sum()} B {pb.sum()}, A-B per event (of all 2750) {d.mean():.4f} +- {d.std(ddof=1)/np.sqrt(len(d)):.4f}')
P('== B loosened towards the fake rate of A (odd): found in BsToMuMu / fakes')
for ns in ('ns_q0.98', 'ns_pull'):
    for dr in (0.025, 0.1, 0.2, 0.3, 0.4, 0.5):
        f = lambda t: s.selB(t, 1, ns=ns, drl1=dr); k = f(mb); P(f'  B {ns} L1 dR<{dr}: found {s.eff(bs, bs["B"], f(bs))[0]}/3720, fakes {int(s.fakes(mb, mb["B"], k).sum())}')
P('== fakes by the hit truth of the track (odd MinBias): decay in flight to a muon counted as real')
a = mb['A']; ia = np.where(ka)[0][fa_]; has = a['drtrk'][ia] < 0.01; dec = has & ((np.abs(a['trk_pdg'][ia]) == 13) | (a['trk_mudec'][ia] >= 0))
b = mb['B']; ib = np.where(kb)[0][fk]; decb = (np.abs(b['pdg'][ib]) == 13) | (b['mudec'][ib] >= 0)
P(f'  A fakes {len(ia)}: track is a muon or a hadron decaying to a muon {int(dec.sum())}, no general track {int((~has).sum())}, rest {int((has&~dec).sum())}. B fakes {len(ib)}: muon or decay {int(decb.sum())}, rest {int((~decb).sum())}')
L.close()
