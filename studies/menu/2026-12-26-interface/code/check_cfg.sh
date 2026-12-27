#!/bin/bash
# check_cfg.py for the unpatched and patched customiseMuhlt.py, python only, 16 loads side by side
source /home/users/yagil/csa28/hltmenu/rates-2026-12-26/env.sh; cd $(dirname $(readlink -f $0)); export PYTHONDONTWRITEBYTECODE=1
one() { nice -n 19 python3 -B check_cfg.py "$@" > ../out/cfg_$1_$2.txt 2>&1; }
for v in base patched; do
  one $v S7 & one $v pf HM_MUHLTPF=1 & one $v pf_isocalo HM_MUHLTPF=1 HM_MUHLTISO=1 HM_MUHLTCALO=1 & one $v m1iso_pf HM_MUHLTM1=mu50,isomu20 HM_MUHLTPF=1 &
  one $v m1all_pf HM_MUHLTM1=1 HM_MUHLTPF=1 & one $v m1all_pf_drop HM_MUHLTM1=1 HM_MUHLTPF=1 HM_MUHLTDROPOLD=1 & one $v pf_noticl HM_MUHLTPF=1 HM_NOTICL=1 & one $v tau tau &
done; wait
