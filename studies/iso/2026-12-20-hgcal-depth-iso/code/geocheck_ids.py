from DataFormats.FWLite import Events, Handle
S='/ceph/users/yagil/muhlt/menu-v1/geocheck-qcd-fall26'  # qcd/out.root, zmm/out.root from studies/menu/2026-12-20-v1/code/geocheck_cfg.py, 3 events each
ht=Handle('edmNew::DetSetVector<io_v1::Phase2TrackerCluster1D>'); hh=Handle('std::vector<io_v1::HGCRecHit>')
def per_event(n):
    out=[]
    for e in Events(f'{S}/{n}/out.root'):
        e.getByLabel('hltSiPhase2Clusters',ht)
        if not ht.isValid(): continue
        d={'tracker':set(ds.detId() for ds in ht.product())}
        for inst,sh in (('HGCEERecHits',10),('HGCHEFRecHits',10),('HGCHEBRecHits',9)):
            e.getByLabel('hltHGCalRecHit',inst,hh)
            d[inst]=set(h.id().rawId()>>sh for h in hh.product()) if hh.isValid() else set()
        out.append(d)
    return out
q=per_event('qcd'); z=per_event('zmm')
def c(a,b,k): A,B=a[k],b[k]; return f'{len(A-B)} of {len(A)} ({100*len(A-B)/max(len(A),1):.1f}%) not in the other'
for k in ('tracker','HGCEERecHits','HGCHEFRecHits','HGCHEBRecHits'):
    print(k,'| zmm ev2 vs zmm ev1:',c(z[1],z[0],k),'| qcd ev vs zmm ev1:',c(q[0],z[0],k),'| qcd ev vs zmm ev2:',c(q[0],z[1],k))
allz={k:z[0][k]|z[1][k] for k in z[0]}
print('ids (tracker modules; HGCAL silicon wafers; scintillator ring-layer) seen in qcd but never in either zmm event:', {k:len(q[0][k]-allz[k]) for k in allz})
