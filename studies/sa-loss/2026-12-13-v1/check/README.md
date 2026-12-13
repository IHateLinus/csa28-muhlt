Independent recomputation (fresh agent, Opus 5.5, report 12:08 PT 13 Dec 2026) from the four tables in tables-v1/ and the truth
ntuples only, own code. Agrees exactly: endcap 444 truth, 275 found, 169 lost, all six |eta| bins; overlap 134, 99, 35, 32 of 54
below |eta| 1.0 and 3 of 80 above; 33 lost overlap muons with an OMTF candidate within dR 0.1, 15 with 0 and 18 with 1 stub; DT
stub eta field holds z in cm (-650 to 652), 0 DT stubs pass the eta test; rerun SA = stored SA, 789 rows identical.
Differs by one or two muons from the study's breakdown of the lost endcap muons, because "near" is defined differently (study: in-time track
with quality > 3 inside |deta|,|dphi| < 0.3; check: nearest valid bx0 constrained track in dR):
  study: 168 of 169 near, 166 within dR 0.1; rels 126/120-125/98-119/<98 = 63/74/18/13; quality 14-15 for 165; 1 muon with a station-4 LCT only.
  check: 169 of 169 within dR 0.3, 167 within 0.1; at dR 0.3 rels 63/73/18/15, quality 14-15 for 162; 165 fail only the rels cut, 4 also fail quality (<= 3).
Also: sa_muons.csv covers 401 events (only events with SA rows), which explains "events in dump 401"; gmt_stubs.csv misses 1 event.
