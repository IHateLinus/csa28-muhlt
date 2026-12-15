"""Stub coord2 against propagated coord2 on the true muon's own L1 track, barrel, released scale (fix) and coord2 fix (c1).
Input studies/io-seed/2026-12-15-coord2-sign/out/true_muon_stub_tests.csv (not checked). Out-of-range points are drawn at the edge."""
import sys, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
inp, out = sys.argv[1], sys.argv[2]
d = pd.read_csv(inp); L = 80
fig, axs = plt.subplots(1, 2, figsize=(12, 5.8), sharex=True, sharey=True)
for ax, (coll, lab) in zip(axs, [('fix', 'released bend scale, stub coord2 = bend / 256'), ('c1', 'coord2 fix, bend in units of 2π/1024')]):
    s = d[d.coll == coll]; x, y = s.prop_c2.values, s.st_c2.values
    nout = int(((abs(x) > L) | (abs(y) > L)).sum())
    ax.scatter(np.clip(x, -L, L), np.clip(y, -L, L), s=14, alpha=0.5, color='#1f3a5f')
    ax.plot([-L, L], [-L, L], color='#C2410C', lw=1.2, label='stub = propagated')
    xx = np.array([-L-3, L+3]); ax.fill_between(xx, xx-15, xx+15, color='0.88', zorder=0, label='match window, at most ±15'); ax.set_xlim(-L-3, L+3); ax.set_ylim(-L-3, L+3)
    ax.set_title(f'{lab}\n{len(s)} stub tests, {nout} beyond ±{L} drawn at the edge', fontsize=12)
    ax.set_xlabel('coord2 propagated from the L1 track', fontsize=12); ax.grid(alpha=0.3); ax.tick_params(labelsize=11)
    print(coll, len(s), 'median |stub|', np.median(abs(y)), 'median |prop|', np.median(abs(x)), 'out', nout)
axs[0].set_ylabel('stub coord2', fontsize=12); axs[0].legend(loc='upper left', fontsize=11)
fig.suptitle('Barrel stubs matched in coord1 to the true muon L1 track. RelValBsToMuMu, PU200, D128, 215 events. Out-of-range points drawn at the edge', fontsize=11)
fig.tight_layout(); fig.savefig(out, dpi=110)
