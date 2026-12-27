#!/bin/bash
# usage: run_one.sh <zmm|wmunu|zpmm|etab> <release|ours> <threads> [maxEvents]. CPU only, nice 19, 59 min cap, then dump_sig.py.
H=/home/users/yagil/csa28/hltmenu; HERE=$(dirname $(readlink -f $0)); A=/ceph/users/yagil/muhlt/sigeff-2026-12-27
O=$A/$1-$2${4:+-pilot$4}; mkdir -p $O; cd $O
if [ $2 = release ]; then
  source /cvmfs/cms.cern.ch/cmsset_default.sh >/dev/null 2>&1; export SCRAM_ARCH=el8_amd64_gcc14
  cd /cvmfs/cms.cern.ch/el8_amd64_gcc14/cms/cmssw/CMSSW_20_1_0_pre5/src && eval $(scram runtime -sh) >/dev/null 2>&1; cd $O
  X="$H/release-pre5-timing-2026-12-27/pset_release.py"
else source $H/integration-2026-12-26/env.sh; export MENU_CFG=$H/switch/menu_all_cfg.py; X="$H/integration-2026-12-26/pset_allon.py variant=allA"; fi
for k in $(env | grep -o '^HM_[A-Z0-9_]*'); do unset $k; done
export CUDA_VISIBLE_DEVICES= PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
echo "START $1 $2 $(date +%F_%T) base $CMSSW_BASE hltmenu $(git -C $H rev-parse --short HEAD) pset $X" > code-version.txt
nice -n 19 timeout 3540 /usr/bin/time -v -o time.txt cmsRun $X threads=$3 maxEvents=${4:--1} inputFiles_load=$HERE/../inputs/$1.txt outDir=. > cmsrun.log 2>&1
rc=$?; echo "END rc $rc $(date +%F_%T)" >> code-version.txt
[ $rc = 0 ] && nice -n 19 python3 $HERE/dump_sig.py out.root $A/dumps/$1-$2${4:+-pilot$4}.pkl > dump.log 2>&1; echo "DUMP rc $? $(tail -1 dump.log)" >> code-version.txt
