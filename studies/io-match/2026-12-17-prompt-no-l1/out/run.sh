source ~/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code/env.sh >/dev/null 2>&1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
nice -n 19 python3 ~/csa28/exchange/muhlt/studies/io-match/2026-12-17-prompt-no-l1/code/nol1.py 8
