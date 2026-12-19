import json, numpy as np
o=json.load(open('/ceph/users/yagil/muhlt/blind-2026-12-19-grey/part1.json'))
def pe(k,n):
    if n==0: return 'n/a'
    p=k/n; return f'{100*p:.1f} ± {100*np.sqrt(p*(1-p)/n):.1f}'
S=['R','L','All','L35','All35']; B=['3-4','4-5','5-10','above 10','all']
L=[]
for s in ['BsToMuMu','ZMM']:
    L.append(f'\n**{s}, true muons found** (odd events: {o[s]["n_events"]}). Each cell: found / N, then % found with binomial error.\n')
    L.append('| tp_pt bin (GeV) | N | '+' | '.join(S)+' |'); L.append('|---'*(len(S)+2)+'|')
    rng=range(5) if s=='BsToMuMu' else range(5)
    for b in rng:
        N=o[s]['true']['R']['N'][b]
        L.append(f'| {B[b]} | {N} | '+' | '.join(f"{o[s]['true'][x]['found'][b]} ({pe(o[s]['true'][x]['found'][b],N)})" for x in S)+' |')
for s in ['BsToMuMu','ZMM']:
    pass
L.append('\n**Signal pairs found**. Each cell: pairs found (% with binomial error).\n')
L.append('| sample | signal pairs N | '+' | '.join(S)+' |'); L.append('|---'*(len(S)+2)+'|')
for s in ['BsToMuMu','ZMM']:
    N=o[s]['pairs']['R']['N']
    L.append(f'| {s} | {N} | '+' | '.join(f"{o[s]['pairs'][x]['found']} ({pe(o[s]['pairs'][x]['found'],N)})" for x in S)+' |')
m=o['MinBias']; ne=m['n_events']
L.append(f'\n**MinBias fakes** ({ne} odd events). Fakes in bins of object pT (pt, kpt for displaced). Objects below 3 GeV: 0 in every set.\n')
L.append('| object set | all objects | fakes 3-4 | 4-5 | 5-10 | above 10 | fakes all | fakes per 1000 events |'); L.append('|---'*8+'|')
for x in S:
    f=m['fakes'][x]['fakes']
    L.append(f'| {x} | {m["fakes"][x]["objects"]} | {f[0]} | {f[1]} | {f[2]} | {f[3]} | {f[4]} | {1000*f[4]/ne:.1f} ± {1000*np.sqrt(f[4])/ne:.1f} |')
print('\n'.join(L))
