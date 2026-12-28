source /ceph/users/yagil/muhlt/muon-iso-2026-12-28/env.sh; cd /ceph/users/yagil/muhlt/muon-iso-2026-12-28/full
for i in 0 1; do export ISOSKIP=$i ISODUMP=$PWD/dump-$i.py; python3 -B pset_iso.py menu=ours role=rate loose=0 threads=4 maxEvents=1 inputFiles_load=in-etab.txt > dump-$i.log 2>&1; echo rc $?; tail -1 dump-$i.log; done
diff dump-0.py dump-1.py
grep -n 'muhltIso040' dump-1.py | cut -c1-300
