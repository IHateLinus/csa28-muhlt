#!/bin/bash
# One worker per input file: runs the menu job over the file in chunks of CHUNK events, one output folder per chunk, so that finished
# chunks are usable while the rest still reads (20 Dec 2026: Fall26 DY files read over xrootd at about 3 MB/s, about 1 event per minute).
# usage: run_chunks.sh <outdir> <xrootd URL> <n events in file> <chunk>
O=$1; U=$2; N=$3; K=$4
for ((s=0; s<N; s+=K)); do d=$O/chunk$(printf %04d $s); mkdir -p $d; [ -f $d/done ] && continue
  KTC=1 SKIP=$s /home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code/run_menu.sh $d $U 1 $K > $d/job.log 2>&1 && grep -q "RUN END rc=0" $d/job.log && touch $d/done
done
echo "$(date) WORKER DONE $O"
