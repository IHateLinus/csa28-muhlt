import FWCore.ParameterSet.Config as cms

# l1Matched (26 Dec 2026, his "yes to all three muon points" relayed by the HLT menu session 15:22 PT): a muon with no L1 tracker muon (type 4) or with
# an L1 standalone only (type 2) is no leg of a path seeded by L1 tracker muons. The path filters, the path isolation and the DZ origin tags read
# muhltL3Muons:l1Matched (type 1 only). Everything else (PF, MuhltGlobalFit) keeps muhltL3Muons. Call it after the paths are built. Not applied by default.
READERS = {'HLTMuonTrkL1TkMuFilter': ('inputMuonCollection', 'inputCandCollection'), 'HLTMuonIsoFilter': ('CandTag',), 'HLT2MuonMuonDZ': ('originTag1', 'originTag2'),
           'MuhltTrackIso': ('candidates',), 'MuhltHgcalDepthIso': ('candidates',)}

def apply(process, label='muhltL3Muons', instance='l1Matched'):
    getattr(process, label).l1Matched = cms.bool(True)
    new, moved, kept = cms.InputTag(label, instance), [], []
    for name, m in list(process.producers_().items()) + list(process.filters_().items()):
        for par in READERS.get(m.type_(), ()):
            v = getattr(m, par)
            if isinstance(v, cms.VInputTag):
                if [cms.InputTag(x) if isinstance(x, str) else x for x in v] == [cms.InputTag(label)]:
                    setattr(m, par, cms.VInputTag(new)); moved.append(name + '.' + par)
            elif v == cms.InputTag(label):
                setattr(m, par, new); moved.append(name + '.' + par)
        if name != label and '"%s"' % label in m.dumpPython().replace("'", '"').replace('"%s","%s"' % (label, instance), ''):
            kept.append(name)
    if not moved:
        raise RuntimeError('l1Matched: no module reads %s' % label)
    print('muhlt l1Matched: now read %s:%s' % (label, instance), sorted(moved)); print('muhlt l1Matched: still read all muons', sorted(kept))
    return process

# seedMatched (same decision, point 3): apply() first, then every HLTMuonTrkL1TkMuFilter that reads the l1Matched muons becomes a MuhltL1SeedMuFilter,
# so the leg's own L1 tracker muon must be one that fired the seed of the path. Not applied by default.
def seedMatched(process, label='muhltL3Muons', instance='l1Matched'):
    apply(process, label, instance)
    done = []
    for name, m in list(process.filters_().items()):
        if m.type_() == 'HLTMuonTrkL1TkMuFilter' and m.inputCandCollection == cms.InputTag(label, instance):
            new = cms.EDFilter('MuhltL1SeedMuFilter', l1Index=cms.InputTag(label, instance + 'L1'), l1TkMuons=getattr(process, label).l1TkMuons, **m.parameters_())
            process.globalReplace(name, new); done.append(name)
    if not done:
        raise RuntimeError('seedMatched: no HLTMuonTrkL1TkMuFilter reads %s:%s' % (label, instance))
    print('muhlt seedMatched: own L1 muon must have fired the seed in', sorted(done))
    return process
