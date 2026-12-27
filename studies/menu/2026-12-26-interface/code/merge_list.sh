#!/bin/bash
# sha256 of every Muhlt file for the merge queue, and whether demo-dev has it (new, changed, same)
cd /home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code; D=/ceph/users/yagil/hltmenu/demo-dev/CMSSW_20_1_0_pre5/src
echo "# muhlt merge list, 26 Dec 2026. Source csa28-muhlt, studies/menu/2026-12-20-v1/code. sha256, state against demo-dev, file"
find Muhlt/PromptMuons Muhlt/TrackIso Muhlt/GlobalFit Muhlt/HgcalDepthIso -type f ! -name '*.pyc' | sort | while read f; do
  if [ ! -e $D/$f ]; then s=new; elif cmp -s $f $D/$f; then s=same; else s=changed; fi; echo "$(sha256sum $f | cut -d' ' -f1) $s $f"; done
echo "# hltmenu/muhlt/customiseMuhlt.py at hltmenu ddff99e, the patched copy and the patch"; cd ../../2026-12-26-interface/code; sha256sum base/customiseMuhlt.py patched/customiseMuhlt.py customiseMuhlt_iface.patch
