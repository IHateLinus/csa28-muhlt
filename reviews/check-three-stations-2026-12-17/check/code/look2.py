import uproot,numpy as np,awkward as ak
L=[l.split() for l in open("/ceph/users/yagil/muhlt/blind-2026-12-17-three-stations/inputs/files.txt") if l.strip() and not l.startswith("#")]
seen=set()
for l in L:
    t=uproot.open(l[-1]+":probe/t")
    ev=t.arrays(["lumi","evt"],library="np")
    k=set(zip(ev["lumi"],ev["evt"]))
    print(l[0],l[-1].split("/")[-2],t.num_entries,len(k),np.unique(ev["lumi"]),int(ev["evt"].min()),int(ev["evt"].max()))
    if l[0] not in seen:
        seen.add(l[0]); 
        for b in t.keys():
            if b in("lumi","evt","run") or b.startswith(("tp_","pumu","l1sa")): print("   ",b,t[b].typename)
        a=t.arrays([b for b in t.keys() if b.startswith(("tp_","pumu","l1sa"))],entry_stop=200)
        for b in a.fields:
            f=ak.flatten(a[b],axis=None); print("      ",b,len(f), (ak.min(f),ak.max(f)) if len(f) else "")
