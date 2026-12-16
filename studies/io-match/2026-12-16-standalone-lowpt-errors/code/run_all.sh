#!/bin/bash
# all steps in order, at most 14 processes, a few minutes. Large files in /ceph/users/yagil/muhlt/standalone-lowpt-errors-v1
W=$(cd "$(dirname "$0")/.." && pwd); C=/ceph/users/yagil/muhlt/standalone-lowpt-errors-v1; . $W/../../timing/2026-12-15-two-paths-consistent/code/env.sh; cd $W; N="nice -n 19 python3"
$N code/extract.py $C/pairs_even.npz 12 > out/extract.log
for s in pulls explain closure scan_E compare_even growth scan_E2 compare_even2 endcap_hits overlap_E make_tables leftover_tail; do $N code/$s.py > out/$s.log; done
# make_tables.py writes candidates.json without the three rules tested later (reach, hybrid), use out/candidates_frozen.json for count_even2
$N code/count_corr.py even 14 count_even3 "today:stored:10:10" "barrel 20:stored:20:10" "stored 3st:stored 3 starts:10:10" "stored 3st 20:stored 3 starts:20:10" "corr 3st:corr 3 starts:10:10" "corr 3st 99.5:corr 3 starts:69.9:25.0" > out/count_even3.log
$N code/count_corr.py odd 14 count_odd "today:stored:10:10" "barrel 20:stored:20:10" "stored 3st 20:stored 3 starts:20:10" "corr 3st:corr 3 starts:10:10" "corr 3st 99.5:corr 3 starts:69.9:25.0" > out/count_odd.log
$N code/extract.py $C/pairs_odd.npz 12 1 > out/extract_odd.log; $N code/test_pairs.py pairs_odd.npz > out/test_pairs_odd.log
