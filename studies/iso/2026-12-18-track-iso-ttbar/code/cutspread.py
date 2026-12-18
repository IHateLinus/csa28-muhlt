"""How stable is the 99% cut from ttbar W muons (even events)? Largest values, and bootstrap spread of the 99% quantile. NOT CHECKED."""
import csv,os,numpy as np
O=os.path.dirname(os.path.abspath(__file__))+'/../out/'
for f,s,c in (('cands_0.csv','TTbar','W'),('cands_0.csv','WToMuNu+ZMM','prompt'),('cands_1.csv','TTbar','W')):
    r=[x for x in csv.DictReader(open(O+f)) if x['sample'] in s.split('+') and x['class']==c]; v=np.sort([float(x['reliso_dz005']) for x in r])
    print(f,s,c,'N',len(v),'largest 6:',np.round(v[-6:],3).tolist(),'99% (higher):',round(float(np.quantile(v,.99,method='higher')),4))
    rng=np.random.default_rng(1); b=[np.quantile(rng.choice(v,len(v)),.99,method='higher') for _ in range(2000)]
    print('   bootstrap 2000, 99% quantile: 16-84%',np.round(np.percentile(b,[16,84]),3).tolist(),' 2.5-97.5%',np.round(np.percentile(b,[2.5,97.5]),3).tolist())
