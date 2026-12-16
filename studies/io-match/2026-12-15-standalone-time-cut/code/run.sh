#!/bin/bash
# the study and the check of the production. usage: run.sh
D=$(cd $(dirname $0) && pwd); source $D/../../../timing/2026-12-15-two-paths-consistent/code/env.sh
nice -n 19 python3 $D/time_cut.py $D/../out 8 > $D/../out/run.log 2>&1; echo "rc $?" >> $D/../out/run.log
nice -n 19 python3 $D/verify.py 8 > $D/../out/verify.log 2>&1; echo "rc $?" >> $D/../out/verify.log
