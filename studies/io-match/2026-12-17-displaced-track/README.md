# Displaced muons, tracker track added when found. 17 Dec 2026. NOT CHECKED
A. Yagil, 17 Dec, "i would add it when found but not require it." and "freeze for now, do diplaced and show on its own  then we combine."
Our displaced standalone muon with its one pass Kalman fit is the start of the displaced outside-in tracking of the offline release (DisplacedMuonSeededStep_cff, unchanged except the muon cut, pT > 3 where offline has 10). Track of a muon = most valid hits, then lowest chi2/ndof. Plugins code/Muhlt/DispTrk, jobs rungun.sh and runmb.sh, counts gun.py, count2.py, seeds.py. Output /ceph/users/yagil/muhlt/displaced-track-v1.
Gun, no pileup, odd events, true pT > 3. With L1 standalone within 0.6, 2873 of 4326 found, 1179 of them with a tracker track (41%). Barrel 183 of 1252, overlap 133 of 485, endcap 863 of 1136. Without L1, ours 1904 of 3969, offline 1053 of 4232 (offline starts at 10 GeV).
pT over true, half of the 16 to 84% range, true pT > 10, the 2182 muons found by ours with L1 and by offline.
| region | N | has a track | standalone pT | track pT when found | offline |
|---|---|---|---|---|---|
| barrel | 922 | 17% | 32% | 29% | 23% |
| overlap | 349 | 33% | 44% | 30% | 25% |
| endcap | 911 | 79% | 42% | 11% | 16% |
| all | 2182 | 45% | 36% | 21% | 21% |
Muons with a track, 991 above 10 GeV, spread 6% with the track.
MinBias PU200, 5500 events, with L1. Above 3, 5, 10, 20 GeV 28, 16, 1, 1 events, before and after the track. 25 of the 28 have a track.
OPEN. (1) Barrel. 60 to 65% of the candidates get a first tracker hit, 15% a track of 5 hits. Offline is as low. Cause not known (seeds.log). Looked at on 17 Dec and stopped by A. Yagil ("no / these are diplaced / its expected..."). What was seen before stopping, barrel.log and layers.log. The same search gives a track to 75% of prompt barrel muons (one file, 365), and to 15% of displaced ones. By outer tracker layers crossed after the start (approximate), 4 layers 9%, 5 layers 24%, 6 layers 35%. The comparison with the tracker hits (code/notused) was not finished. (2) Wrong tracks at pileup 200. The gun has none. In MinBias 27 of 38 candidates above 10 GeV without L1 also get a track, so a track alone is no proof of a real muon.
Lesson. echo "$(date) rc=$?" prints the code of date, always 0. Corrected here. The older job scripts of 2026-12-17-kalman-on-ours and -offline-with-inout have the same line, so their rc=0 says nothing.
