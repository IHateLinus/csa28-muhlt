# Matching module version 3. 16 Dec 2026
Version 2 with the two decisions of A. Yagil of 16 Dec. (1) Station rule, one station in barrel and overlap and two in the endcap for a track matched to L1, two stations without L1. (2) Segments more than 12.5 ns from the crossing are dropped, DT segments without a valid time are kept.
Check against python, 300 BsToMuMu and 300 MinBias events, out/compare_module.txt. 1127849 tracks, no different station mask. 452 and 53 muons, the same in both, with the same segments and L1 label. The L1 label uses the L1 as released.
Build in /ceph/users/yagil/muhlt/two-paths-v3. Times in out/timing are from these check jobs and are not a timing result. The standalone is not in the module. earlier-v2-out holds the outputs of version 2.
