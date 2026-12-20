#!/bin/bash
# HGCAL depth isolation rerun (20 Dec 2026). Go: messages/to-cc/go-depthiso-keepclusters.txt. One 1-thread menu_cfg.py job per file,
# fixed L1, all events, keepTopclus=1 (TOPCLUS EM1, EM2, HAD1, HAD2 kept), hadronic 2 from CE-H layer 8 (menu_cfg since 14:08 PT).
# NPAR jobs in parallel. Output /ceph/users/yagil/muhlt/menu-v1/depthiso-l8/<dataset>/<file id>/. usage: rerun_keepclusters.sh
NPAR=14
B=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5; O=/ceph/users/yagil/muhlt/menu-v1/depthiso-l8
C=/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code
mkdir -p $O
for d in RelValZMM_14 RelValWToMuNu_14TeV RelValTTbar_14TeV; do
  for f in $(find $B/$d -name "*.root" | sort); do echo "$O/$d/$(basename $f .root) $f"; done
done > $O/jobs.txt
echo "$(date) START $(wc -l < $O/jobs.txt) jobs"
cat $O/jobs.txt | xargs -P $NPAR -L 1 bash -c 'mkdir -p $0; KTC=1 '$C'/run_menu.sh $0 $1 1 -1 > $0/job.log 2>&1'
echo "$(date) ALL DONE"
