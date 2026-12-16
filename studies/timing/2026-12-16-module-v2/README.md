# Matching module version 2. 16 Dec 2026
Copy of MuhltLightMatchDir with the new z table (2026-12-16-z-table, scale 0.95) and the station rule of A. Yagil, one station in barrel and overlap, two in the endcap. The old module is not changed.
Check against python, 300 BsToMuMu and 300 MinBias events, out/compare_module.txt. 1127849 tracks, no different station mask. 559 and 129 muons, the same in both, with the same segments and L1 label. The L1 label uses the L1 as released.
code/build.sh, run_check.sh. Build in /ceph/users/yagil/muhlt/two-paths-v2. The times in out/timing are from these check jobs and are not a timing result. The standalone is not in the module.
