# adds option skipOtherMuons to MuhltTrackIso.cc in the current src folder
f = 'Muhlt/TrackIso/plugins/MuhltTrackIso.cc'; s = open(f).read()
def r(a, b):
    global s; assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
r("// releaseR03 = False (default) keeps the module exactly as before.\n", """// releaseR03 = False (default) keeps the module exactly as before.
// Option skipOtherMuons (28 Dec 2026, his "yes, reopen muons for the isolation fix only.", relayed by hltmenu 12:00 PT): the tracks of all other
// candidates of "candidates" are left out of the sum too, as the release does (L3MuonCombinedRelativeIsolationProducer passes the vetoes of all
// muons to every muon). In the default branch by track key. In the releaseR03 branch by a veto of dR 1e-4 around each other candidate's track
// direction, which is that track alone, because the deposits carry no track key. False (default) keeps the module exactly as before.
""")
r('#include <cmath>\n', '#include <algorithm>\n#include <cmath>\n')
r('''    if (p.existsAs<edm::InputTag>("hgcal")) {''', '''    skipOther_ = p.existsAs<bool>("skipOtherMuons") && p.getParameter<bool>("skipOtherMuons");
    if (p.existsAs<edm::InputTag>("hgcal")) {''')
r('''    for (size_t k = 0; k < cands->size(); ++k) {
''', '''    std::vector<size_t> muKeys;   // tracks of all candidates, skipOtherMuons only
    if (skipOther_) for (const auto& c : *cands) {
      if (c.track().isNull() || c.track().id() != tracks.id()) throw cms::Exception("MuhltTrackIso") << "candidate track is not from the track collection given";
      muKeys.push_back(c.track().key());
    }
    for (size_t k = 0; k < cands->size(); ++k) {
''')
r('''      if (rel_) s = rel_->deposit(ev, es, *mu).depositWithin(0.3);
''', '''      if (rel_ && skipOther_) {
        reco::IsoDeposit::Vetos others;
        for (const size_t j : muKeys) if (j != mu.key()) others.emplace_back(reco::isodeposit::Direction((*tracks)[j].eta(), (*tracks)[j].phi()), 1.e-4);
        s = rel_->deposit(ev, es, *mu).depositWithin(0.3, others);
      }
      else if (rel_) s = rel_->deposit(ev, es, *mu).depositWithin(0.3);
''')
r('''        if (j == mu.key()) continue;
''', '''        if (j == mu.key()) continue;
        if (skipOther_ && std::find(muKeys.begin(), muKeys.end(), j) != muKeys.end()) continue;
''')
r('''  edm::EDGetTokenT<Map> hg_; bool useHg_ = false;''', '''  bool skipOther_ = false;
  edm::EDGetTokenT<Map> hg_; bool useHg_ = false;''')
open(f, 'w').write(s)
