import numpy as np, glob
for f in sorted(glob.glob('/ceph/users/yagil/muhlt/check-final-2026-12-17/*.npz')):
    d=np.load(f, allow_pickle=True)
    print(f.split('/')[-1])
    for k in d.files:
        a=d[k]; print('  ',k,a.dtype,a.shape, a[:2] if a.ndim else a)
