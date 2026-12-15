# Claim 1: every branch present in both ntuples is identical, event by event, element by element.
# Events matched by (run, lumi, evt). NaN counted equal to NaN (reported separately).
import sys, math, uproot, awkward as ak
P13="/ceph/users/yagil/muhlt/probe-v13-pilot/"
pairs=[("smu100 v12(v13-pilot dir) vs v13", P13+"v12-smu100-02de6b58-n100_numEvent100.root", P13+"v13-smu100-02de6b58-n100_numEvent100.root"),
       ("mb v12(v13-pilot dir) vs v13", P13+"v12-mb-001505d3-n100_numEvent100.root", P13+"v13-mb-001505d3-n100_numEvent100.root"),
       ("mb v12(v12-pilot dir) vs v13", "/ceph/users/yagil/muhlt/probe-v12-pilot/v12-mb-001505d3-n100_numEvent100.root", P13+"v13-mb-001505d3-n100_numEvent100.root"),
       ("mb v12(v12-pilot dir) vs v12(v13-pilot dir)", "/ceph/users/yagil/muhlt/probe-v12-pilot/v12-mb-001505d3-n100_numEvent100.root", P13+"v12-mb-001505d3-n100_numEvent100.root")]
def eq(a,b,stat):
    if isinstance(a,list):
        if not isinstance(b,list) or len(a)!=len(b): return False
        return all(eq(x,y,stat) for x,y in zip(a,b))
    if isinstance(a,float) and isinstance(b,float) and math.isnan(a) and math.isnan(b):
        stat['nan']+=1; return True
    stat['n']+=1
    return a==b and type(a)==type(b)
for name,fa,fb in pairs:
    ta=uproot.open(fa)["probe/t"]; tb=uproot.open(fb)["probe/t"]
    ka=set(ta.keys()); kb=set(tb.keys())
    common=sorted(ka&kb)
    print(f"=== {name}\n A={fa}\n B={fb}")
    print(f" entries A={ta.num_entries} B={tb.num_entries}; branches A={len(ka)} B={len(kb)} common={len(common)}")
    print(f" only in A: {sorted(ka-kb)}\n only in B: {sorted(kb-ka)}")
    tyd=[k for k in common if ta[k].typename!=tb[k].typename]
    print(f" common branches with different type: {tyd}")
    ida=list(zip(*[ta[k].array(library='np').tolist() for k in ("run","lumi","evt")]))
    idb=list(zip(*[tb[k].array(library='np').tolist() for k in ("run","lumi","evt")]))
    print(f" unique ids A={len(set(ida))} B={len(set(idb))}; same order={ida==idb}")
    ia={x:i for i,x in enumerate(ida)}; ib={x:i for i,x in enumerate(idb)}
    cev=[x for x in ida if x in ib]
    print(f" common events={len(cev)}")
    nsame=0; diffs=[]; tot={'n':0,'nan':0}
    for k in common:
        va=ak.to_list(ta[k].array()); vb=ak.to_list(tb[k].array())
        bad=[]; st={'n':0,'nan':0}
        for x in cev:
            if not eq(va[ia[x]],vb[ib[x]],st): bad.append(x)
        tot['n']+=st['n']; tot['nan']+=st['nan']
        if bad:
            x=bad[0]; diffs.append(k)
            print(f"  DIFF {k}: {len(bad)}/{len(cev)} events differ; first {x}: A={str(va[ia[x]])[:300]} B={str(vb[ib[x]])[:300]}")
        else: nsame+=1
    print(f" branches compared={len(common)} identical={nsame} differing={len(diffs)} {diffs}")
    print(f" leaf values compared={tot['n']} (plus NaN==NaN pairs={tot['nan']})\n")
