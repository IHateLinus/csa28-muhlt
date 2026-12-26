# cross-check of type4_legs.py: distinct type 4 muons stored by any filter of the six muon paths, all events, against the 24 Dec README (W 1, Z' 3, tt-bar 22, QCDmu 80-120 6)
import pickle, math, glob
D = lambda a, b, c, d: math.hypot(a - c, (b - d + math.pi) % (2 * math.pi) - math.pi)
for f in sorted(glob.glob('/ceph/users/yagil/hltmenu/muon-default-2026-12-23-v1/ana/events_ours-fixL1_*.pkl')):
    n = nf = 0
    for e in pickle.load(open(f, 'rb'))['events']:
        for m in e['mu'] or []:
            if m['type'] != 4: continue
            k = sum(any(D(m['eta'], m['phi'], o[1], o[2]) < 1e-3 and abs(m['pt'] / o[0] - 1) < 1e-3 for o in v) for x, v in e['fobj'].items() if x.startswith('muhlt')); n += k > 0; nf += k
    print(f.split('fixL1_')[1][:-4], 'type 4 muons in a filter', n, '| counted once per filter', nf)
