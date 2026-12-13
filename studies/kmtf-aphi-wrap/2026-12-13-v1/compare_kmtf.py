# Compare released vs fixed KMTF from the dump tables. usage: python3 compare_kmtf.py prefix [prefix...]
import sys, csv, math
import numpy as np
LSB = math.pi / (1 << 17)
def wrap(d): return (d + np.pi) % (2 * np.pi) - np.pi
for pre in sys.argv[1:]:
    T = list(csv.DictReader(open(f'{pre}_tracks.csv'))); S = list(csv.DictReader(open(f'{pre}_samuons.csv')))
    print(f'===== {pre}: {len(T)} KMTF tracks ({sum(t["coll"]=="prompt" for t in T)} prompt-list, {sum(t["coll"]=="displaced" for t in T)} displaced-list), {len(S)} SA muons')
    fields = [k[4:] for k in T[0] if k.startswith('rel_')]
    print('KMTF track fields, number of tracks with released != fixed:')
    print('  ' + ', '.join(f'{f}={sum(t["rel_"+f]!=t["fix_"+f] for t in T)}' for f in fields))
    sf = [k[4:] for k in S[0] if k.startswith('rel_')]
    print('SA muon (kmtfRerun prompt+displaced) fields, number with released != fixed:')
    print('  ' + ', '.join(f'{f}={sum(s["rel_"+f]!=s["fix_"+f] for s in S)}' for f in sf))
    P = [t for t in T if t['coll'] == 'prompt' and t['gen_pt'] != '']
    print(f'prompt-list tracks matched to a gen muon (nearest in eta, |dphi(phiAtMuon,gen)|<0.5): {len(P)} of {sum(t["coll"]=="prompt" for t in T)}')
    if not P: continue
    gpt = np.array([float(t['gen_pt']) for t in P]); gphi = np.array([float(t['gen_phi']) for t in P]); q = np.array([float(t['gen_q']) for t in P])
    nst = np.array([bin(int(t['rel_hitPattern'])).count('1') for t in P])
    pm = np.array([int(t['rel_phiAtMuon']) for t in P]) * LSB
    pvr = np.array([int(t['rel_phiAtVertex']) for t in P]) * LSB; pvf = np.array([int(t['fix_phiAtVertex']) for t in P]) * LSB
    rows = [('phiAtMuon - gen phi', wrap(pm - gphi)), ('released phiAtVertex - gen phi', wrap(pvr - gphi)),
            ('fixed phiAtVertex - gen phi', wrap(pvf - gphi)), ('released phiAtVertex - phiAtMuon', wrap(pvr - pm)),
            ('fixed phiAtVertex - phiAtMuon', wrap(pvf - pm))]
    bins = [(0, 5), (5, 20), (20, 50), (50, 1e9), (0, 1e9)]
    for lo, hi in bins:
        for st in ('all', 'multi'):
            sel = (gpt >= lo) & (gpt < hi) & ((nst > 1) if st == 'multi' else True)
            n = int(sel.sum())
            if n == 0: continue
            print(f'-- gen pT [{lo},{hi if hi<1e8 else "inf"}) GeV, {"tracks with >=2 stubs" if st=="multi" else "all matched prompt-list tracks"}: N={n}')
            for name, d in rows:
                x = d[sel]; xs = x * q[sel]   # signed by gen charge
                a = np.abs(x)
                print(f'   {name:36s} median={np.median(x):+.4f}  q*median={np.median(xs):+.4f}  q16/q84(q*d)={np.percentile(xs,16):+.4f}/{np.percentile(xs,84):+.4f}  |d| median={np.median(a):.4f} 68%={np.percentile(a,68):.4f} 95%={np.percentile(a,95):.4f} max={a.max():.4f}')
            # count closer to truth
            if True:
                dr = np.abs(wrap(pvr - gphi))[sel]; df = np.abs(wrap(pvf - gphi))[sel]
                print(f'   |fixed-gen| < |released-gen|: {int((df<dr).sum())}, equal: {int((df==dr).sum())}, greater: {int((df>dr).sum())}')
