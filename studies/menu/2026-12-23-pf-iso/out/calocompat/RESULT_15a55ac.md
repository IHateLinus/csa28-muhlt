# Calo compatibility test, MuhltGlobalFit V7 (23 Dec 2026), NOT CHECKED

His words, relayed: "go for the calo compatibility build and 7 jobs" (08:14 PT) and "yes, type 2 off" (08:25 PT).
Run calocompat-15a55ac. 7 one-thread jobs, same events as the isolation test isotest-448f04e-vtxadd (1063 events, 1224 muons).
Settings: isolation on, calo compatibility on, type 2 off.
The comparison is against the isolation test, where calo compatibility is off and everything else is the same.
All 7 jobs exit 0 (/usr/bin/time), no fatal exception (exit_15a55ac.txt).

## Bottom line
- The barrel defect is fixed. TM2DCompatibilityTight for prompt muons at |eta| < 1.2 goes from 0/172 to 171/172.
- Prompt PF muons go from 310/315 to 315/315. 5 are gained in the barrel and none is lost.
- The weak spot: non-prompt and unmatched barrel muons gain as well, non-prompt 41 and no match 22.
  - The unmatched muons were mostly pileup in the earlier study (NOTE_unmatched.md).
  - Below |eta| 1.2, PF muons with no generator match go from 52/115 to 74/115.
- Above |eta| 1.52 nothing changes, as expected. The release returns 0.5 there and TM2D does not read it.
- Jets, MET and taus. No bin moves beyond its 16-84 % band (28 bins called, all "no difference").
  - No path decision changes.
  - Per event, MET changes in 55 of 1063 events, by -6.0 to +8.4 GeV.
- CPU. The job user time differs from the reference by 2 to 6 s out of 334 to 1181 s, slightly lower. That is within the noise, so the cost is below 1 %.

## Details
- caloCompatibility is filled for every muon. Below |eta| 1.2 the median is 0.98 for prompt muons, 0.90 for non-prompt and 0.74 for no match.
- In 1.2-1.52, 52 of 181 muons have no ECAL or HCAL deposit found and get the fixed value 0.12345.
  - [I] This is the barrel to endcap gap of EB and HB.
- Tables: compare_15a55ac.md (sections 1 to 3), offon_15a55ac.md (jets, MET, taus, paths), summary_15a55ac.txt (module counters).
- Code: code/pset_calocompat.py, run_calocompat.sh, post_calocompat.sh, calo.py, compare_calocompat.py. The PF reader is flow_freshagent.py, unchanged.

## For him
- Keep V7 on? The fix makes the release criteria work as designed. It also lets more non-prompt and pileup muons become PF muons in the barrel.
- Proposal: keep it on and report it upstream. Whether a PF muon from pileup matters downstream is a jet, MET and tau question, and those show no change within the intervals here.
