#!/bin/bash
# copy_files.sh <filelist> <first line> <last line>
# Copies /store files with xrdcp from the global redirector to /ceph/users/yagil/samples/relval/<release>/<dataset>/,
# keeping the /store sub-path below the dataset. Skips a file that already exists with the right size.
# Run detached (setsid nohup), low priority, with a log file.
LIST=$1; A=$2; B=$3
source /cvmfs/cms.cern.ch/cmsset_default.sh
export X509_USER_PROXY=${X509_USER_PROXY:-/tmp/x509up_u$(id -u)}
sed -n "${A},${B}p" $LIST | while read f; do
  rel=$(echo $f | cut -d/ -f4); ds=$(echo $f | cut -d/ -f5); rest=$(echo $f | cut -d/ -f6-)
  out=/ceph/users/yagil/samples/relval/$rel/$ds/$rest
  mkdir -p $(dirname $out)
  size=$(timeout 300 dasgoclient -query="file file=$f" -json 2>/dev/null | grep -o '"size":[0-9]*' | head -1 | cut -d: -f2)
  if [ -f "$out" ] && [ -n "$size" ] && [ "$(stat -c %s $out)" == "$size" ]; then echo "$(date) exists $out"; continue; fi
  echo "$(date) start $f (DAS size $size)"
  nice -n 15 xrdcp -f --nopbar root://cms-xrd-global.cern.ch/$f $out.part && mv $out.part $out
  echo "$(date) done rc=$? size $(stat -c %s $out 2>/dev/null) expected $size $out"
done
echo "$(date) all done"
