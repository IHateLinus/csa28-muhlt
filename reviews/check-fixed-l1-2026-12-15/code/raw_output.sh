#!/bin/bash
# Appends the commands and raw output to REPORT.md. usage: bash code/raw_output.sh >> REPORT.md   (run from the review folder)
P=/ceph/users/yagil/muhlt/release-fixed-l1-v1
L=/ceph/users/yagil/muhlt/check-fixed-l1/logs
B='```'
echo; echo "## Commands and raw output"
echo "All run after source code/env.sh (CMSSW_20_1_0_pre5, 1 thread, no GPU), with nice 19."
echo; echo "### 4 processes of: python3 perfile.py i 4 (first 2 lines of each log)"; echo "$B"; head -q -n 2 $L/perfile_*.log; echo "$B"
echo; echo "### python3 summarize.py"; echo "$B"; cat out/summarize.log; echo "$B"
echo; echo "### python3 compare.py (prints only the cells that differ, then the total)"; echo "$B"; cat out/compare.log; echo "$B"
echo; echo "### python3 cfgdump.py 0, then 1, then menu, then cmp"; echo "$B"; cut -c1-1500 out/cfgcmp.txt; echo "$B"
echo; echo "### chain inputs and order"; echo "$B"; cat out/cfg_inputs.txt; echo "$B"
echo; echo "### production and pilot logs (grep counts over $P/prod/*/*.log)"; echo "$B"
echo "logs: $(ls $P/prod/*/*.log | wc -l)  with RUN START and fixL1=1: $(grep -l 'RUN START.*fixL1=1' $P/prod/*/*.log | wc -l)  with RUN END rc=0: $(grep -l 'RUN END rc=0' $P/prod/*/*.log | wc -l)"
grep -h "muhlt modules still reading" $P/prod/*/*.log | sort | uniq -c
grep -h "muhlt chain of" $P/prod/*/*.log | sort | uniq -c
grep -h "muhlt repointed" $P/prod/*/*.log | sort | uniq -c
grep -h "Exit status" $P/prod/*/*.log | sort | uniq -c
grep -h "^events" $P/prod/*/*.log | awk '{e+=$2;m+=$5;f+=$9}END{print "sum events",e,"HLT muons",m,"fixed L1",f}'
grep -h "muhlt odd events" $P/prod/*/*.log | awk '{o+=$4;a+=$6}END{print "odd",o,"of",a}'
echo "logs with exception, segmentation, fatal or killed: $(grep -liE 'exception|segmentation|fatal|killed' $P/prod/*/*.log | wc -l)"
tail -n 1 $P/production.log
echo "pilot.log and pilot-fix1.log:"; cat $P/pilot.log $P/pilot-fix1.log
for f in $P/pilot/*.log; do echo "$(basename $f): $(grep -E 'RUN END|^events' $f | tr '\n' ' ')"; done
echo "$B"
echo; echo "### python3 pilot.py"; echo "$B"; cat out/pilot.log; echo "$B"
echo; echo "### control job (control_cfg.py, 1 thread, 54 events), then python3 control_read.py"; echo "$B"; cat out/control.log; echo "$B"
echo; echo "### python3 slidechecks.py"; echo "$B"; cat out/slidechecks.log; echo "$B"
