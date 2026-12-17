"""Turn-on curves. usage: plot.py. From out/count-displaced.npz and, when there, out/count-prompt.npz. ODD events. Share of all true muons with an object above the cut, so finding is included. Bars = 68% binomial (Wilson)."""
import os,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__)); plt.rcParams.update({'font.size':24,'axes.linewidth':1.6}); reg=lambda e:np.select([np.abs(e)<.83,np.abs(e)<1.24],[0,1],2)
def wil(k,n): p=k/n; c=(p+.5/n)/(1+1/n); s=np.sqrt(p*(1-p)/n+.25/n**2)/(1+1/n); return np.maximum(p-(c-s),0),np.maximum(c+s-p,0)
ST={'ours beam':('#999999','s','ours, beam line'),'pair free + pass 2':('#56B4E9','P','ours, free, best pair'),'all free + pass 2':('#0072B2','o','ours, free, all stations'),'kf beam':('#E69F00','v','Kalman, beam spot'),'kfd':('#D55E00','^','Kalman, displaced'),'kf':('#009E73','D','Kalman, no beam spot')}
def fig(lab,cut,dl,dh,kinds,B,ttl,out):
    z=np.load(f'{H}/../out/count-{lab}.npz'); R=z['R']; NM=list(z['names']); R=R[(R[:,6]==1)&(np.abs(R[:,3])>=dl)&(np.abs(R[:,3])<dh)]; fg,ax=plt.subplots(1,3,figsize=(24,9),sharey=True); B=np.array(B); x=(B[1:]+B[:-1])/2
    for g in range(3):
        for s,k in enumerate(kinds):
            c,mk,l=ST[k]; w=8+2*NM.index(k); n=np.histogram(R[reg(R[:,1])==g,0],B)[0]; q=np.histogram(R[(reg(R[:,1])==g)&(R[:,w]>cut),0],B)[0]; h=n>=15; ax[g].errorbar((x+(s-2)*.1*(B[1:]-B[:-1]))[h],(q[h]/n[h]),yerr=wil(q[h],n[h]),fmt=mk+'-',color=c,ms=11,lw=2.5,label=l)
        ax[g].axvline(cut,color='k',ls=':',lw=2); ax[g].set_title(['Barrel','Overlap','Endcap'][g]); ax[g].set_xlabel('True pT [GeV]'); ax[g].set_ylim(0,1.05); ax[g].grid(alpha=.3); ax[g].set_xlim(B[0],B[-1])
    ax[0].set_ylabel(f'Share with pT above {cut} GeV'); fg.suptitle(ttl); h,l=ax[0].get_legend_handles_labels(); fg.legend(h,l,loc='lower center',ncol=len(kinds),frameon=False); fg.tight_layout(rect=(0,.07,1,.97)); fg.savefig(f'{H}/../out/{out}.png',dpi=70); plt.close(fg)
K4=['ours beam','pair free + pass 2','all free + pass 2','kf beam','kfd']; BD=[3,7,10,15,20,25,30,45,65,100]
for cut in(10,20): fig('displaced',cut,20,50,K4,BD,f'Displaced muons, dxy 20 to 50 cm, no pileup, cut {cut} GeV',f'turnon-dxy20-50-cut{cut}'); fig('displaced',cut,5,20,K4,BD,f'Displaced muons, dxy 5 to 20 cm, no pileup, cut {cut} GeV',f'turnon-dxy5-20-cut{cut}')
if os.path.exists(f'{H}/../out/count-prompt.npz'):
    for cut in(10,20): fig('prompt',cut,0,9,['ours beam','pair free + pass 2','all free + pass 2','kf beam','kfd'],[2,5,7,8,9,10,11,12,14,16,18,20,22,24,27,30,35,40],f'Prompt muons, no pileup, cut {cut} GeV',f'turnon-prompt-cut{cut}')
