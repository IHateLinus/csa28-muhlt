"""Muons pT 3-10 still above chi2 10 with the corrected errors and 3 starts, even events, final table (same events as the table). NOT CHECKED."""
from model2 import *
z=load(); ok=z['old_cell']==1; z={k:v[ok] for k,v in z.items()}; w=z['window']==1; M=dict(np.load(CE+'table_corr_3_starts.npz')); c=curv2(z['y'],z['D'],M,z['P'],z['e'],starts=(0.,-.28,.28))[2]
sl=((z['st_a']<4)&(z['nphi_a']<=4))|((z['st_b']<4)&(z['nphi_b']<=4)); imp=z['own']<.9; i=permuon(z,w,c); a=(z['b'][i]>=0)&(z['b'][i]<3)
for r in range(3):
    for nm,h in(('above 10',c[i]>10),('below 10',c[i]<=10)):
        x=i[a&(z['r'][i]==r)&h]; print(RG[r],nm,len(x),'best pair has a DT segment with 3-4 phi hits',sl[x].sum(),'| hits of others >10%',imp[x].sum(),'| either',(sl[x]|imp[x]).sum(),'| pT 3-4, 4-5, 5-10',np.bincount(z['b'][x],minlength=3))
    g=w&~sl&~imp; k=permuon(z,g,c); k=k[(z['b'][k]>=0)&(z['b'][k]<3)&(z['r'][k]==r)]; print(RG[r],'only pairs of good segments: muons',len(k),'below 10: %.1f%%'%(100*(c[k]<10).mean()),'99.5%% point %.1f'%np.percentile(c[k],99.5))
    for nm,v in(('today',z['chi2']),('corrected',c)): x=v[i][a&(z['r'][i]==r)] if nm=='corrected' else v[permuon(z,w,v)][(lambda q:(z['b'][q]>=0)&(z['b'][q]<3)&(z['r'][q]==r))(permuon(z,w,v))]; print('  ',RG[r],nm,'number above 10:',(x>10).sum(),'of',len(x))
