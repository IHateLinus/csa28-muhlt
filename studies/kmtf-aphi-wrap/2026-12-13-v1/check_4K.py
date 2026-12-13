# Checks (1) fixed - released phiAtVertex == 4*curvatureAtMuon modulo 2^18 for every track,
# (2) bootstrap 68% intervals of the gen-charge-signed medians of phiAtVertex - gen phi (matched prompt-list tracks).
import sys, csv, math
import numpy as np
LSB = math.pi / (1 << 17); rng = np.random.default_rng(1)
def wrap(d): return (d + np.pi) % (2 * np.pi) - np.pi
for pre in sys.argv[1:]:
    T = list(csv.DictReader(open(f'{pre}_tracks.csv')))
    d = np.array([int(t['fix_phiAtVertex']) - int(t['rel_phiAtVertex']) for t in T])
    k4 = np.array([4 * int(t['rel_curvatureAtMuon']) for t in T])
    m = ((d - k4) % (1 << 18))
    print(f'{pre}: tracks={len(T)}  (fixed-released phiAtVertex - 4*curvatureAtMuon) mod 2^18: distinct values {sorted(set(m.tolist()))[:10]}')
    print(f'   |fixed-released| in rad: median={np.median(np.abs(wrap(d*LSB))):.4f} max={np.abs(wrap(d*LSB)).max():.4f}')
    P = [t for t in T if t['coll'] == 'prompt' and t['gen_pt'] != '']
    g = np.array([float(t['gen_phi']) for t in P]); q = np.array([float(t['gen_q']) for t in P])
    for v in ('rel', 'fix'):
        x = q * wrap(np.array([int(t[v + '_phiAtVertex']) for t in P]) * LSB - g)
        b = [np.median(rng.choice(x, len(x))) for _ in range(2000)]
        print(f'   {v}: N={len(x)} q*median(phiAtVertex-gen phi)={np.median(x):+.4f}  bootstrap 16-84%: {np.percentile(b,16):+.4f} .. {np.percentile(b,84):+.4f}')
