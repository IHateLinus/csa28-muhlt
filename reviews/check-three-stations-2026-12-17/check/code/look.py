import numpy as np
for f in ["objects_gun1","objects_gun2","candidates_minbias"]:
    z=np.load("/ceph/users/yagil/muhlt/blind-2026-12-17-three-stations/inputs/"+f+".npz",allow_pickle=False)
    for k in z.files:
        a=z[k]; print(f,k,a.shape,a.dtype)
        if a.ndim==2:
            for j in range(a.shape[1]):
                c=a[:,j]; print("   col",j,"min",np.nanmin(c),"max",np.nanmax(c),"nan",np.isnan(c).sum(),"nuniq",len(np.unique(c)))
            print(a[:3])
        else: print(a[:20])
