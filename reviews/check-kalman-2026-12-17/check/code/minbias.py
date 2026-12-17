"""Tables M1, M2 for MinBias."""
from load import *
import csv
TH=(3,5,10,20,30)
def flags(d,C):
    ev=index(d['ev'],C[:,:2]); out={}
    def near(g,m,r):
        idx=np.where(m)[0]; idx=idx[np.argsort(d[g+'_i'][idx],kind='stable')]; st=np.searchsorted(d[g+'_i'][idx],np.arange(len(d['ev'])+1))
        return np.array([bool((dR(C[j,3],C[j,4],d[g+'_eta'][a],d[g+'_phi'][a])<r).any()) if len(a:=idx[st[ev[j]]:st[ev[j]+1]]) else False for j in range(len(C))])
    return ev,near('l1sa',np.ones(len(d['l1sa_i']),bool),.3),near('tp',d['tp_pt']>2,.5),near('pumu',(d['pumu_pt']>2)&(d['pumu_bx']==0),.5)
def main():
    d=ntuple('MinBias'); C=np.load(IN+'candidates_minbias.npz')['C']; ev,l1,tp,pu=flags(d,C); real=tp|pu; n=len(d['ev'])
    np.savez_compressed(OUT+'minbias_flags.npz',C=C,ev=ev,l1=l1,tp=tp,pu=pu)
    SEL=dict(any=np.ones(len(C),bool),l1sa=l1,notreal=~real,real=real,l1sa_notreal=l1&~real)
    m1=[];m2=[]
    for f in(0,1):
        for p in('1','2','either'):
            P=(C[:,7]==f)&((C[:,8]==1)if p=='1' else(C[:,8]==2) if p=='2' else np.ones(len(C),bool))
            for s,S in SEL.items():
                for x in TH:
                    z={}
                    for m,c in(('A',5),('B',6)):
                        w=P&S&(1/abs(C[:,c])>x); z[m]=np.bincount(ev[w],minlength=n)>0; k=z[m].sum()
                        m1.append([f,p,s,x,m,n,k,round(np.sqrt(k*(n-k)/n),2),round(100*k/n,3),w.sum()])
                    g=(z['B']&~z['A']).sum(); l=(z['A']&~z['B']).sum(); e=np.sqrt(g+l-(g-l)**2/n)
                    m2.append([f,p,s,x,n,z['A'].sum(),z['B'].sum(),g,l,g-l,round(e,2)])
    for nme,h,r in(('M1','form,pass,selection,pt_above,method,events,n_events_pass,err,percent,n_candidates_pass',m1),('M2','form,pass,selection,pt_above,events,A,B,gained,lost,B_minus_A,paired_err',m2)):
        with open(OUT+nme+'.csv','w',newline='') as o: w=csv.writer(o); w.writerow(h.split(',')); w.writerows(r)
if __name__=='__main__': main()
