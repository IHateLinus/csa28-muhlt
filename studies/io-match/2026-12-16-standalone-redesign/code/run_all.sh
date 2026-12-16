#!/bin/bash
# all steps, at most 14 processes, about 2 minutes
W=$(cd "$(dirname "$0")/.." && pwd); C=/ceph/users/yagil/muhlt/standalone-redesign-v1; . $W/../../timing/2026-12-15-two-paths-consistent/code/env.sh; cd $W; N="nice -n 19 python3"
$N code/sa.py even 14 $C/even1 base:cand:today:all base_old2:cand:today:old2 t_seg:seg:today:all t_segv:segv:today:all t_both:both:today:all t_none:none:today:all s_sup:seg:support:all s_split:seg:split:all s_splitk:seg:splitk:all base_f1:cand:today:free1 t_seg_f1:seg:today:free1 t_segv_f1:segv:today:free1 s_sup_f1:seg:support:free1 s_split_f1:seg:split:free1 s_splitk_f1:seg:splitk:free1 > out/sa_even1.log
$N code/steps12.py even1 even base t_seg t_segv t_both t_none s_sup s_split s_splitk > out/steps12_even1.log
$N code/sa.py even 14 $C/even2 $(cat out/setups.txt) > out/sa_even2.log; $N code/step3.py even2 even base time sup > out/step3_even.log
$N code/sa.py odd 14 $C/odd $(cat out/setups_odd.txt) > out/sa_odd.log; $N code/steps12.py odd odd base time sup > out/steps12_odd.log; $N code/step3.py odd odd base time sup > out/step3_odd.log
$N code/extra.py > out/extra.log
