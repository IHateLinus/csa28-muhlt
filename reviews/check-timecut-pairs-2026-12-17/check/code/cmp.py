"""compare fast and slow versions: cmp.py fast_glob_dir slow_dir"""
import numpy as np,glob,sys,os
W='/ceph/users/yagil/muhlt/blind-2026-12-17-timecut-pairs/check/work/'
tot=dis=td=0;sm=0
for f in sorted(glob.glob(W+'slow/*.npz')):
    a=np.load(f)['st'];b=np.load(f.replace('/slow/','/fast/'))['st']
    d=a!=b; tot+=a.size; dis+=d.sum(); sm+=a.sum(); td+=d.any((0,2)).sum()
print('files',len(glob.glob(W+'slow/*.npz')),'track-station-option decisions',tot,'of them matched',sm,'disagree',dis,'tracks with any disagreement',td)
