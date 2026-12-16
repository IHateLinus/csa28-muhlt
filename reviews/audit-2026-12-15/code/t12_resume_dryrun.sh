#!/bin/bash
# Audit test 12. Read-only dry run of the skip and slot logic of code/jobs/probe_v14_prod_v1.sh on the present output folder. Starts nothing.
OUT=/ceph/users/yagil/muhlt/probe-v14-prod-v1
FL=/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-overall-eff-coord2/out/run-20261215-0853/file_list.txt
MAXJ=10
running() { local n=0; for l in $OUT/*/*.log; do [ -f "$l" ] && ! grep -q "RUN END" "$l" && n=$((n+1)); done; echo $n; }
echo "cmsRun processes of the production alive now: $(ps -u yagil -o args= | grep -c '[p]robe-v14/Muhlt/Probe/test/probe_cfg.py')"
echo "running() as the script counts it: $(running)   (MAXJ=$MAXJ, so free slots: $((MAXJ-$(running))))"
skip=0; start=0; skipbad=0
for v13 in $(awk '{print $2}' $FL); do
  ds=$(basename $(dirname $v13)); id=$(basename $v13 .root)
  if [ -f $OUT/$ds/$id.log ]; then skip=$((skip+1)); grep -q 'RUN END rc=0' $OUT/$ds/$id.log || skipbad=$((skipbad+1)); else start=$((start+1)); fi
done
echo "a rerun would skip $skip files, of which $skipbad have no 'RUN END rc=0' (killed, never redone), and start $start"
echo "final wait loop 'while [ \$(running) -gt 0 ]' would end: $([ $(running) -gt 0 ] && echo never, running stays $(running) || echo yes)"
