# Release barrel loss, SingleMuPt10 244 of 279 and ZMM 110 of 131 (13 Dec 2026)

Question. Why does the released GMT not find 35 of 279 prompt SingleMuPt10 barrel muons (true |eta| below 0.83)?

Inputs. Bypass tables of studies/sa-loss/2026-12-13-v2-bypass (singlemu-500-v2.csv, zmm-300-v2.csv) for the found flag, and the probe-v7 ntuples on /ceph for the released SA muons and the truth station positions. Found as in eff_fake.py, an SA muon within dR 0.1 of the truth position at ME2 or MB2, else ME1 or MB1.

Code. barrel_loss.py (per-muon table barrel_<sample>.csv, out-*.txt), categorise.py (categorise.txt). run.sh runs both under cmsenv of CMSSW_20_1_0_pre5-gmtbypass, CPU, one thread, about a minute.

Result, not independently checked (categorise.txt).
- SingleMuPt10, 35 lost. 6 in 3 events with no released SA muon. 18 have an SA muon at the right phi (|dphi| at most 0.034) with |deta| 0.1 or more, 10 at 0.1-0.2, 5 at 0.2-0.5, 3 at 0.5 or more. 17 of the 18 have the same eta sign as the truth, 14 of 18 have SA eta closer to 0, 5 of 18 are at truth |eta| 0.78 or more. 11 have SA muons in the event but none within 1.51 rad in phi. 9 of the 17 with no SA near are at truth |eta| 0.16 to 0.21.
- Comparing at MB1 in place of MB2 recovers none.
- ZMM, 21 lost. 1 with no SA in the event, 18 at the right phi and wrong eta, 2 with no SA near.

Not understood. Why the KMTF SA eta is off by 0.1 to 0.5 at the right phi below |eta| 0.78, and why no SA muon is made near 17 SingleMuPt10 muons, 9 of them near |eta| 0.2.
