"""Own grouping of the modules (15 Dec 2026). Reads out/my_modules.csv, writes out/my_groups.csv and out/my_module_group.csv."""
import csv,re,collections
O='/home/users/yagil/csa28/exchange/muhlt/reviews/check-two-paths-2026-12-15/out/'
def group(m,t):
    if m in('source','other','cleanup','eventsetup','idle','out','TriggerResults') or t.startswith('PathStatusInserter'): return 'z framework (not in sums)'
    if m in('hltMuonCSCDigis','hltMuonDTDigis','hltMuonGEMDigis'): return '1 unpacking'
    if m in('hltCsc2DRecHits','hltCscSegments','hltDt1DRecHits','hltDt4DSegments','hltRpcRecHits'): return '2 CSC DT RPC local'
    if m in('hltGemRecHits','hltGemSegments'): return '3 GEM local'
    if m.startswith('hltL2Muon'): return '4 standalone (L2)'
    if m=='muhltMuons': return '6 matching, fits, muon ID'
    if re.match(r'hltPhase2L3Muons.*Iso',m): return '8b isolation, calorimeter and sums'
    if re.match(r'hltPhase2L3Muon(PixelTracks|PixelVertices|InitialStep|HighPtTripletStep|GeneralTracks)',m): return '8a isolation tracking'
    if re.match(r'hlt(Hgcal|HGCal|Ecal|Hcal|Hbhe|Hf|Ho|ParticleFlow|MergeLayer|FixedGridRho)',m): return '8b isolation, calorimeter and sums'
    if re.match(r'hlt(Phase2L3FromL1TkMuon|Iter0Phase2L3FromL1TkMuon|Iter2Phase2L3FromL1TkMuon|Phase2L3OI|Phase2PixelFitter|Phase2PixelTrackFilter)',m): return '5 tracking made for muons'
    if m in('hltPhase2L3MuonFilter','hltPhase2L3MuonMerged'): return '5 tracking made for muons'
    if m in('hltPhase2L3GlbMuon','hltPhase2L3MuonsNoID','hltPhase2L3Muons','hltPhase2L3MuonCandidates'): return '6 matching, fits, muon ID'
    if re.match(r'hlt(SiPixel|SiPhase2|Phase2SiPixel|MeasurementTrackerEvent|TrackerClusterCheck|Phase2OnlineBeamSpot|OnlineBeamSpot)',m): return '7 tracker local reconstruction'
    if re.match(r'hlt(L3|SingleTkMuon|TriggerType|BoolEnd|BunchSpacing)',m): return '9 filters and small'
    return 'UNASSIGNED '+m
g=collections.defaultdict(float); w=csv.writer(open(O+'my_module_group.csv','w')); w.writerow(['path','sample','module','type:events','mean_ms','group'])
for r in csv.DictReader(open(O+'my_modules.csv')):
    k=group(r['module'],r['type']); g[(r['path'],r['sample'],k)]+=float(r['mean_ms']); g[(r['path'],r['sample'],'r1',k)]+=float(r['r1_ms']); g[(r['path'],r['sample'],'r2',k)]+=float(r['r2_ms']); w.writerow([r['path'],r['sample'],r['module'],r['type'],r['mean_ms'],k])
ks=sorted({k[-1] for k in g}); w=csv.writer(open(O+'my_groups.csv','w')); w.writerow(['group','A bs','B bs','A mb','B mb'])
T=[('R','bs'),('N','bs'),('R','mb'),('N','mb')]
for k in ks: w.writerow([k]+['%.2f'%g[(p,s,k)] for p,s in T])
mu=[k for k in ks if k[0] in '123456']
w.writerow(['SUM groups 1-6 (muon chain, no tracker local, no isolation)']+['%.2f'%sum(g[(p,s,k)] for k in mu) for p,s in T])
for r in('r1','r2'): w.writerow([f'  same, repeat {r}']+['%.2f'%sum(g[(p,s,r,k)] for k in mu) for p,s in T])
w.writerow(['SUM groups 1-7 (with tracker local reconstruction)']+['%.2f'%sum(g[(p,s,k)] for k in mu+[x for x in ks if x[0]=='7']) for p,s in T])
w.writerow(['SUM all modules but framework']+['%.2f'%sum(g[(p,s,k)] for k in ks if k[0]!='z') for p,s in T])
