source /ceph/users/yagil/muhlt/blind-2026-12-17-timecut-pairs/check/code/setup.sh
mkdir -p $W/work/fast $W/work/slow
for v in fast slow; do
awk -v v=$v -v w=$W '{n=$2;sub(/.*\//,"",n);sub(/.root/,"",n);print $1,$2,w"/work/"v"/"$1"_"n".npz",v}' ../../inputs/files.txt | xargs -P 10 -L1 nice -19 python3 stage1_match.py
echo done $v $(date); done
