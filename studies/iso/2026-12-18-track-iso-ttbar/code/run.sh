#!/bin/zsh
# full run: odd events all samples, even events W, Z, TTbar (for the 99% cuts)
S=~/csa28/exchange/muhlt/studies/iso/2026-12-18-track-iso-ttbar
source ~/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code/env.sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd $S
nice -19 python3 $S/code/cands.py 5 1 > $S/out/cands_1.log 2>&1
SAMPLES='WToMuNu ZMM TTbar' nice -19 python3 $S/code/cands.py 5 0 > $S/out/cands_0.log 2>&1
echo RUN DONE >> $S/out/cands_0.log
