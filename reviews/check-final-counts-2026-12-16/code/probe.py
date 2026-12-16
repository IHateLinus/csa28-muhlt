import sys;sys.path.insert(0,'/ceph/users/yagil/muhlt/blind-2026-12-16-final/check/code')
import proc as P,numpy as np,collections
L=[l.split() for l in open(P.INP+'files.txt')]
for f in (0,50,70):
    A=collections.defaultdict(list)
    for E in P.events(L[f][1]):
        for k in E: A[k].append(np.atleast_1d(E[k]))
    A={k:np.concatenate(v) for k,v in A.items()}
    d=A['ms_det'];hz=A['ms_haszed'];print(L[f][0])
    for n,m in (('DT z',(d==1)&(hz==1)),('DT noz',(d==1)&(hz!=1)),('CSC',d==2)):
        print(n,m.sum(),{k:np.round(np.percentile(A['ms_'+k][m],[0,16,50,84,100]),4).tolist() for k in('x','y','xerr','yerr','dxdzerr','dydzerr','time')})
    print('DT4 with z',((d==1)&(A['ms_st']==4)&(hz==1)).sum(),'hasy and yerr=0',(((d==2)|(hz==1))&(A['ms_yerr']==0)).sum(),'DT time==0',((d==1)&(A['ms_time']==0)).sum(),'DT<=-998',((d==1)&(A['ms_time']<=-998)).sum(),'hasphi!=1',(A['ms_hasphi']!=1).sum())
    print('trk eta max',np.abs(A['trk_eta']).max(),'pt min',A['trk_pt'].min(),'ntrk>3',(A['trk_pt']>3).sum(),'of which |eta|>2.4',((A['trk_pt']>3)&(abs(A['trk_eta'])>2.4)).sum(),'l1 pt min',A['l1tkfix_pt'].min(),'io_ch_x/y range',A['io_ch_x'].min(),A['io_ch_x'].max(),A['io_ch_y'].min(),A['io_ch_y'].max())
