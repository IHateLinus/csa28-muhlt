# Why today's L3 muons match only 25 of 50 barrel generator muons in the PF probe. 22 Dec 2026, 09:17 PT. NOT CHECKED

Asked by hltmenu 09:07 PT (his words "ok, go w muhlt two steps but the 1st one is critical").
Sample: ZMM D128 PU200, file 1245615f, 81 events, CMSSW_20_1_0_pre5 + cms-sw#52259 (menu-v1-52259), lostFixes=1. Generator muons are prompt, pT > 20 GeV, |eta| < 1.2.

## Cause
The menu as run (fixL1=0) reads the L1 GMT tracker muons as stored, and the stored barrel ones carry the barrel stub eta bug. Today's L3 chain seeds from them (L2 seeds, iter2 L1 regions, final L3 filter). A barrel muon whose L1 tracker muon has a wrong eta gets no today's L3 muon. Our chain does not need the L1 muon to find a muon.
This is the effect already measured 15 Dec in studies/io-match/2026-12-15-release-fixed-l1 (release ZMM found 68.7% with the L1 as stored, 95.5% with the fixed L1).

## Evidence
1. It is not a matching problem (code/diag_release_barrel.py, out/diag_release_barrel.txt). For the 25 unmatched barrel generator muons there is no today's L3 muon within dR 0.1. The nearest one is 0.79 to 3.79 away, which is the other Z muon or a low-pT muon. There are no duplicates, and no muons within 0.1. In the endcap, 47 of 47 match.
2. The L1 input (code/diag_release_barrel_l1.py, out/diag_release_barrel_l1.txt). Nearest L1 tracker muon with |delta eta| < 0.1 to the generator muon:

| barrel generator muons | N | stored L1 (the menu) | L1 with the barrel eta fix |
|---|---|---|---|
| with a today's L3 muon | 25 | 25 | 25 |
| without a today's L3 muon | 25 | 2 | 23 |

For 23 of the 25 unmatched muons, the nearest stored L1 muon sits 0.35 to 2.56 off in eta. The other two:
- In event 12921 the stored L1 muon is in place (dR 0.003), yet today's chain has no muon. The fixed L1 has none there.
- In the second, the nearest stored L1 muon has the right eta but is 1.13 off in phi.
Neither is understood.
3. Rerun of the probe with the fixed L1 (fixL1=1, /ceph/users/yagil/muhlt/menu-v1-52259/pfprobe-c4416d2-52259-fixL1-1, out/pfprobe_fixL1-1.txt). Today's L3 muons in the barrel go from 25 matched to 56 matched. The collection is present for 58 of 61 barrel muons with the fixed L1 and for 50 of 61 with the stored L1, because the paths stop earlier.

## The probe's PF counts with the fixed L1
The fractions do not change. Ours stay at 0.

| PF test | today barrel | today endcap | muhlt barrel | muhlt endcap |
|---|---|---|---|---|
| stored L1, matched N | 25 | 47 | 49 | 47 |
| isMuon | 21 (84%) | 47 (100%) | 0 | 0 |
| isLooseMuon | 22 (88%) | 40 (85%) | 0 | 0 |
| fixed L1, matched N | 56 | 47 | 57 | 48 |
| isMuon | 47 (84%) | 47 (100%) | 0 | 0 |
| isLooseMuon | 49 (88%) | 40 (85%) | 0 | 0 |

With the fixed L1, today's barrel PF muons pass only through GlobalTight (47 of 56). TrackerTight is 0 in the barrel and 32 of 47 in the endcap, as before.

## Caveats
- One file, 81 events. Counts, not rates.
- fixL1 is his choice. The menu runs with the L1 as stored.
- The fixed-L1 run also points our chain's L1 input to the fixed L1. That changes our matched barrel count from 49 to 57 (8 more muons have the collection present).
