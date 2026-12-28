# Which paths fired at all, and whether the gained events are those of the stored files. usage (env.sh): python3 -B compare2.py >> compare.txt
exec(open('compare.py').read().split("for s in ('etab', 'tt'):")[0])
for s in ('etab', 'tt'):
    A, B = read(s + '-off'), read(s + '-on'); P = [p for p in next(iter(A.values())) if p.startswith('HLT_')]
    print('%s: HLT_ paths with at least one accepted event %d of %d, accepted decisions in the HLT_ paths other than Mu17_Mu8 %d' % (s, sum(any(x[p] for x in A.values()) for p in P), len(P), sum(x[p] for x in A.values() for p in P if p != M)))
D = {k[:3]: v for k, v in pickle.load(open(W + '/iso/etab.pkl', 'rb'))[0].items()}; A, B = read('etab-off'), read('etab-on'); g = [k for k in A if B[k][M] and not A[k][M]]
print('etab: gained events %d, in the stored files %d, gained there too %d' % (len(g), sum(k in D for k in g), sum(k in D and D[k]['Mu17Mu8on'] and not D[k]['Mu17Mu8off'] for k in g)))
