"""Type 2 (L1 standalone muon + beam-spot standalone + HLT track, DESIGN.md item 2): write the python tables as one text file the C++ reads.
usage: export_tables.py <out.txt>    then checks that the text read back equals the npz exactly (%.17g).
Sources (studies/io-match):
  2026-12-15-light-standalone-build/out/constants.npz  pair tables A, C1, windows W, used pair types, bend g (light_sa.py fit)
  2026-12-17-sa-with-track/out/windows.npz             track search windows W[region][SA pT bin][dphi, deta, dk] (98%, derive.py). Applied x2 (cone.py box f=2)
Constants copied from the code: FLOOR (light_sa.py), chi2 cut 20 for |k|>0.1 in |eta| cells 0-7 else 10 (sa.py CB), time offsets CSC, DT and 12.5 ns (ours.py OFF, sa.py WT),
SA pT > 3 and L1 SA |deta|<0.3 |dphi|<0.1 (count.py objs), track |deta|<0.3 pre-cut, track pT > 3 (cone.py), regions 0.83, 1.24, SA pT bins 5, 10."""
import sys, os, itertools, numpy as np
IO = os.path.dirname(os.path.abspath(__file__)) + '/../../../io-match/'
T = dict(np.load(IO + '2026-12-15-light-standalone-build/out/constants.npz')); W = np.load(IO + '2026-12-17-sa-with-track/out/windows.npz')['W']
PAIRS = [p for p in itertools.combinations(range(9), 2) if p != (4, 5)]; NETA = 25
SC = dict(FLOOR=[1.5e-3, 1.5e-3, 1e-3], CHI2=[10., 20., 0.1, 8], TIME=[-0.174, -0.014, 12.5], SA=[3., 0.3, 0.1], TRK=[0.3, 3., 2.], REG=[0.83, 1.24], PTB=[5., 10.])
g = lambda x: ' '.join('%.17g' % v for v in np.ravel(x))
def write(out):
    with open(out, 'w') as f:
        f.write('# muhlt type 2 tables, export_tables.py. Stations 0-8 = MB1-4, ME1/1, ME1, ME2, ME3, ME4. Cells |eta| 0.1 wide, 25. nan = cell not filled\n')
        for k, v in SC.items(): f.write(f'{k} {g(v)}\n')
        f.write(f'PAIRS {len(PAIRS)}\n')
        for p, (a, b) in enumerate(PAIRS):
            f.write(f'PAIR {p} {a} {b} {int(T["use"][p])}\n')
            for e in range(NETA): f.write(f'CELL {p} {e} {g(T["A"][p, e])} {g(T["C1"][p, e])} {g(T["W"][p, e])}\n')
        for s in range(9):
            for e in range(NETA): f.write(f'BEND {s} {e} {g(T["g"][s, e])}\n')
        for r in range(3):
            for b in range(3): f.write(f'TWIN {r} {b} {g(W[r, b])}\n')
def readback(out):
    A = np.full_like(T['A'], np.nan); C1 = A.copy(); Wp = np.zeros_like(T['W']); G = np.full_like(T['g'], np.nan); U = np.zeros(len(PAIRS), bool); TW = np.zeros_like(W); sc = {}
    for l in open(out):
        x = l.split()
        if not x or x[0][0] == '#': continue
        if x[0] in SC: sc[x[0]] = [float(v) for v in x[1:]]
        elif x[0] == 'PAIR': U[int(x[1])] = bool(int(x[4])); assert PAIRS[int(x[1])] == (int(x[2]), int(x[3]))
        elif x[0] == 'CELL': p, e = int(x[1]), int(x[2]); v = np.array(x[3:], float); A[p, e] = v[:9].reshape(3, 3); C1[p, e] = v[9:18].reshape(3, 3); Wp[p, e] = v[18:24]
        elif x[0] == 'BEND': G[int(x[1]), int(x[2])] = np.array(x[3:], float)
        elif x[0] == 'TWIN': TW[int(x[1]), int(x[2])] = np.array(x[3:], float)
    eq = lambda a, b: a.shape == b.shape and bool(((a == b) | (np.isnan(a) & np.isnan(b)) if a.dtype.kind == "f" else (a == b)).all())
    r = dict(A=eq(A, T['A']), C1=eq(C1, T['C1']), W=eq(Wp, T['W']), g=eq(G, T['g']), use=eq(U, T['use']), windows=eq(TW, W), scalars=sc == {k: [float(v) for v in vv] for k, vv in SC.items()})
    return r
if __name__ == '__main__':
    write(sys.argv[1]); r = readback(sys.argv[1]); print('read back equal:', r); assert all(r.values()); print('cells filled', int(np.isfinite(T['A'][:, :, 0, 0]).sum()), 'of', T['A'].shape[0] * NETA); print('END ok')
