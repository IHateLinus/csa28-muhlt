"""Read an AssociationMap<OneToValue<RecoChargedCandidateCollection, float>> with FWLite. Iterating the map in python returns stale values
from the first event read (found 20 Dec 13:36 PT); map() is refreshed per event and is keyed by the candidate objects, so the values are
assigned to the candidate collection by matching pT and eta. Returns {index in cands: value}."""
def values(m, cands):
    out = {}
    for p in m.map():
        c = p.first
        idx = [i for i, k in enumerate(cands) if abs(k.pt() - c.pt()) < 1e-6 * max(1., c.pt()) and abs(k.eta() - c.eta()) < 1e-6]
        if len(idx) != 1:
            raise RuntimeError('candidate of the map not matched once: %d matches' % len(idx))
        out[idx[0]] = p.second
    if len(out) != len(cands):
        raise RuntimeError('map has %d candidates, collection %d' % (len(out), len(cands)))
    return out
