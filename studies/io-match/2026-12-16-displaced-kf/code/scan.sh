# scan of the fixed errors and the outlier cut of allfit.py on EVEN events. usage: scan.sh "FB FP CUT" ...
source $(dirname $0)/../../../timing/2026-12-15-two-paths-consistent/code/env.sh >/dev/null 2>&1; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PAR=0
E=/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-16-displaced-kf/code
nice python3 $E/allfit.py 8
for c in "$@"; do set -- $c; echo "=== FB $1 FP $2 CUT $3 EVEN"; FB=$1 FP=$2 CUT=$3 nice python3 $E/try.py | grep -E "PROMPT|GUN|(barrel|endcap|overlap) (0-99|20-50) " | awk -F'|' '{print $1"|"$3"|"$4"|"$5"||"$8"|"$9}'; done
