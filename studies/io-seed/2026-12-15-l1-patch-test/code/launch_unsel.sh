#!/bin/bash
# l1-patch-test unselected run: start one cmsRun job detached at low priority. usage: launch_unsel.sh <tag>
C=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-15-l1-patch-test
setsid nohup nice -n 19 $C/code/run_job_unsel.sh $1 > /dev/null 2>&1 < /dev/null &
echo "launched $1 pid $!"
