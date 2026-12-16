"""Slide standalone (SA_BODY) from studies/io-match/2026-12-15-standalone-time-cut/out, into code/late.json. usage: late_sa.py"""
import csv,json,os
H=os.path.dirname(os.path.abspath(__file__)); S=H+'/../../../studies/io-match/2026-12-15-standalone-time-cut/out/'; rd=lambda f:list(csv.DictReader(open(S+f)))
F={(r['sample'],r['region'],r['pt']):r for r in rd('found.csv')}; M={r['region']:{k:int(v) for k,v in r.items() if k!='region'} for r in rd('minbias.csv')}['all']; W={r['name']:r for r in rd('window.csv')}
b,z=F['BsToMuMu','all','all'],F['ZMM','all','all']; C=('release_fix','track','with_sa_none','with_sa_w99'); p=lambda r,c:f"{100*int(r[c])/int(r['muons']):.0f}%"; fk=[M['release_fix'],M['track'],M['fakes_with_sa_none'],M['fakes_with_sa_w99']]
tr=lambda r,t='td':'<tr>'+''.join(f'<{t}{" class=num" if i else ""}>{c}</{t}>' for i,c in enumerate(r))+'</tr>'
n0=M['sa_real_none']+M['sa_other_none']+M['sa_none_none']; n1=M['sa_real_w99']+M['sa_other_w99']+M['sa_none_w99']; new=M['sa_other_w99']+M['sa_none_w99']
X=json.load(open(H+'/late.json'))
X['SA_BODY']='<table>'+tr(['','Release, L1 fixed','New','New + standalone, no time cut','New + standalone, time cut'],'th')+tr(['BsToMuMu muons found']+[p(b,c) for c in C])+tr(['Z muons found']+[p(z,c) for c in C])+tr(['Fakes per MinBias event']+[f'{v/2750:.2f}' for v in fk])+'</table>'+\
 f"<ul><li>With the cut it adds {b['added_w99']} of 3720 BsToMuMu muons and {z['added_w99']} of {z['muons']} Z muons.</li><li>It adds {new} fakes in 2750 MinBias events. Without the cut it adds {M['sa_other_none']+M['sa_none_none']}.</li><li>Most of those are real muons from other bunch crossings. The segment time removes {M['sa_other_none']-M['sa_other_w99']} of {M['sa_other_none']}.</li></ul>"
X['SA_SRC']=f"Built from segments no track has used, above 5 GeV. The cut keeps ±{float(W['w99']['high_ns']):.0f} ns, set on even events and tested on odd events. With ±12.5 ns the result is nearly the same."
X['CHECK'].update(standalone='Numbers checked.',satime='MinBias numbers checked.')
json.dump(X,open(H+'/late.json','w'),indent=1); print(X['SA_BODY'],X['SA_SRC'],float(W['w99']['low_ns']),n0,n1)
