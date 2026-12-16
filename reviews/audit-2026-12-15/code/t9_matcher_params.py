# Audit test 9: what the release matcher module timed at 49.9 ms is configured to do
from HLTrigger.Configuration.HLT_75e33.modules.hltPhase2L3MuonsNoID_cfi import hltPhase2L3MuonsNoID as m
for k in sorted(m.parameterNames_()):
    v=getattr(m,k)
    if k in('TrackAssociatorParameters',): 
        for kk in sorted(v.parameterNames_()): print('  TAP',kk,getattr(v,kk))
    elif 'PSet' in type(v).__name__ and k not in ('MuonCaloCompatibility','TimingFillerParameters','TrackExtractorPSet','CaloExtractorPSet','JetExtractorPSet'): print(k,v)
    elif 'PSet' in type(v).__name__: print(k,'<PSet>')
    else: print(k,v)
