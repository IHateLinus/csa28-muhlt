#!/bin/bash
# Writes one job script per RAW file for the PF calorimeter isolation tables, using exactly the RAW files of our ntuples
# (/ceph/users/yagil/muhlt/probe-v15-prod-v1/<sample>/*.sh). usage: make_jobs.sh <outdir> <maxEvents> [one]  ("one" = first file per sample)
OUT=$1; N=$2; ONE=$3
CFG=/home/users/yagil/csa28/exchange/muhlt/studies/iso/2026-12-19-pf-calo-iso/code/pf_cfg.py
for S in RelValZMM_14 RelValWToMuNu_14TeV RelValTTbar_14TeV RelValMinBias_14TeV RelValBsToMuMu_14TeV; do
  mkdir -p $OUT/$S
  for sh in /ceph/users/yagil/muhlt/probe-v15-prod-v1/$S/*.sh; do
    in=$(grep -o 'inputFiles=file:[^ ]*' $sh | head -1)
    b=$(basename $sh .sh)
    cat > $OUT/$S/$b.sh <<JOB
#!/bin/bash
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /ceph/users/yagil/muhlt/v15/CMSSW_20_1_0_pre5/src && eval \$(scramv1 runtime -sh)
cd $OUT/$S
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
/usr/bin/time -v cmsRun $CFG $in outputFile=$OUT/$S/$b.root maxEvents=$N nThreads=1
echo "RUN END rc=\$?"
JOB
    chmod +x $OUT/$S/$b.sh
    [ "$ONE" = one ] && break
  done
done
ls $OUT/*/*.sh | wc -l
