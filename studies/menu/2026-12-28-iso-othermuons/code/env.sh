source /cvmfs/cms.cern.ch/cmsset_default.sh >/dev/null 2>&1
cd /ceph/users/yagil/muhlt/muon-iso-2026-12-28/CMSSW_20_1_0_pre7/src && export SCRAM_ARCH=el8_amd64_gcc14 && eval $(scram runtime -sh) >/dev/null 2>&1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= PYTHONDONTWRITEBYTECODE=1
cd - >/dev/null
