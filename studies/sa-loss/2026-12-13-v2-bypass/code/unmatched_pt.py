# Unmatched SA muons per event above SA pT thresholds, per variant and sample (from eff_fake.py outputs).
import pandas as pd
for s, f, n in [('SingleMuPt10', 'tables-bypass/singlemu-500-v2_unmatched.csv', 500), ('ZMM', 'tables-bypass/zmm-300-v2_unmatched.csv', 260), ('TTbar', 'tables-bypass/ttbar-200-v2_unmatched.csv', 200)]:
    u = pd.read_csv(f)
    rows = []
    for c in ['rel', 'r0', 'r120', 'bz', 'om0', 'r120bz', 'r0bz']:
        x = u[u.coll == c]
        rows.append({'coll': c, **{f'pT>{t} (EMTF/OMTF/BMTF)': f"{int(((x.pt > t) & x.tf.isin([3,4])).sum())}/{int(((x.pt > t) & x.tf.isin([1,2])).sum())}/{int(((x.pt > t) & (x.tf == 0)).sum())}" for t in [0, 10, 20]}})
    print(f'--- {s} ({n} events): unmatched SA counts above SA pT threshold, EMTF/OMTF/BMTF')
    print(pd.DataFrame(rows).to_string(index=False))
