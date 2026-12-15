#!/bin/bash
# l1-fix-misses: start one cmsRun job detached at low priority. usage: launch.sh <job name: lost or miss>
C=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-fix-misses
setsid nohup nice -n 19 $C/code/run_job.sh $1 > /dev/null 2>&1 < /dev/null &
echo "launched $1 pid $!"
