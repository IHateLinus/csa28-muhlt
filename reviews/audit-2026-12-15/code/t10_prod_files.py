"""Audit test 10. Every file of the v14 production list: state of its log, whether the ROOT file opens, entries against the v13 file."""
import uproot,os
O='/ceph/users/yagil/muhlt/probe-v14-prod-v1'; n={}
for l in open('/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-overall-eff-coord2/out/run-20261215-0853/file_list.txt'):
    lab,v13=l.split()[:2]; ds=os.path.basename(os.path.dirname(v13)); f=f'{O}/{ds}/{os.path.basename(v13)}'; lg=f[:-5]+'.log'
    if not os.path.exists(lg): st='not started'
    else:
        t=open(lg,errors='replace').read(); st='ok' if 'RUN END rc=0' in t else 'failed rc' if 'RUN END' in t else 'killed (log without RUN END)'
    e13=uproot.open(v13)['probe/t'].num_entries; e14='-'
    if st!='not started':
        try: e14=uproot.open(f)['probe/t'].num_entries
        except Exception as x: e14='unreadable: '+type(x).__name__
    if st=='ok' and e14!=e13: st='ok but entries differ'
    n[(lab,st)]=n.get((lab,st),0)+1
    if st not in('ok','not started'): print(lab,os.path.basename(f),st,'v13',e13,'v14',e14)
for k in sorted(n): print(k,n[k])
