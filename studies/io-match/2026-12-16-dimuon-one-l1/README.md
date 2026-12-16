# Two muons with the L1 match asked of one only, after charge, dz and mass cuts. 16 Dec 2026. NOT CHECKED
Decided by A. Yagil, 16 Dec, "yes to all". Definitions in the header of code/dimuon.py. The counts before cuts (25, 78, 130 MinBias events) equal the blind check.
dz cut 0.71 cm, 99.5% of the true pairs, even events. No vertex fit, the ntuple has no track covariance. The L1 menu is not applied.
| odd, opposite charge and dz | Bs pairs of 1365 | Z pairs of 254 | MinBias events of 2750 | MinBias in mass 4.5-6.5 | Bs in mass 4.5-6.5 |
|---|---|---|---|---|---|
| release | 902 | 237 | 7 | 0 | 894 |
| ours, L1 on both | 876 | 235 | 3 | 0 | 868 |
| ours, L1 on one, two stations for the other | 1014 | 250 | 12 | 0 | 1003 |
| same with the 12.5 ns window | 1006 | 250 | 7 | 0 | 995 |
Even events, ours, L1 on both 877 / 6, on one 1003 / 7, with window 988 / 7 (Bs of 1371 / MinBias).
MinBias counts include real muons. out/dimuon.csv, dimuon.log, pairs.npz.
