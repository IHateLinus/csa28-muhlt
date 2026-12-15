"""unseeded-io: MinBias muon objects per event, seeded vs unseeded inside-out (15 Dec 2026). Not checked.
Objects = tracks pT > thr with (OI: B) or (IO seeded: in_l1tkc1_c025 and io) or (IO unseeded: io); union = OI or IO.
Seeded numbers must reproduce overall-eff-coord2 run-20261215-0853 ana-l1tkc1/minbias_objects.csv (validation).
real muon = track linked to a truth muon (trk_tp >= 0)."""
import sys, pandas as pd
T = pd.read_csv(sys.argv[1] + '/tracks.csv'); E = pd.read_csv(sys.argv[1] + '/per_event.csv'); n = len(E)
rows = []
for thr in (3, 5, 10, 20):
    t = T[T.pt > thr]
    oi = t.B == 1; ios = (t.in_l1tkc1_c025 == 1) & (t.io == 1); iou = t.io == 1
    for name, m in [('OI', oi), ('IO seeded', ios), ('IO all tracks', iou), ('union seeded', oi | ios), ('union all tracks', oi | iou)]:
        k = int(m.sum()); r = int((m & (t.trk_tp >= 0)).sum())
        nl1 = int((m & (t.in_l1tkc1_c025 == 1)).sum())
        rows.append(dict(pt_gt=thr, kind=name, objects=k, per_event=k / n, truth_muon=r, with_L1_tkmu=nl1,
                         barrel=int((m & (t.eta.abs() < 0.83)).sum())))
R = pd.DataFrame(rows); print(f'MinBias events {n}'); print(R.to_string(index=False, float_format=lambda v: f'{v:.4f}'))
R.to_csv(sys.argv[2], index=False)
