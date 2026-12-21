#!/bin/bash
# usage: run_list.sh <job list> <n parallel>. Each line: <outdir> <xrootd URL>. Go: messages/to-cc/go-depthiso-more-zw.txt
echo "$(date) START $(wc -l < $1) jobs from $1"
cat $1 | xargs -P $2 -L 1 bash -c 'mkdir -p $0; KTC=1 /home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code/run_menu.sh $0 $1 1 -1 > $0/job.log 2>&1'
echo "$(date) ALL DONE $1"
