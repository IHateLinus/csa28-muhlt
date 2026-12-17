// Text dump of the outer tracker clusters, for the check of the barrel yield. lumi evt subdet rawid r phi z size
#include "FWCore/Framework/interface/one/EDAnalyzer.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/EventSetup.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "DataFormats/Common/interface/DetSetVectorNew.h"
#include "DataFormats/Phase2TrackerCluster/interface/Phase2TrackerCluster1D.h"
#include "Geometry/CommonDetUnit/interface/GeomDet.h"
#include "Geometry/CommonDetUnit/interface/PixelGeomDetUnit.h"
#include "Geometry/CommonTopologies/interface/PixelTopology.h"
#include "Geometry/Records/interface/TrackerDigiGeometryRecord.h"
#include "Geometry/TrackerGeometryBuilder/interface/TrackerGeometry.h"
#include <fstream>
class MuhltClusterDump : public edm::one::EDAnalyzer<> {
public:
  explicit MuhltClusterDump(const edm::ParameterSet& p)
      : c_(consumes<Phase2TrackerCluster1DCollectionNew>(p.getParameter<edm::InputTag>("clusters"))), g_(esConsumes()), of_(p.getParameter<std::string>("output")) {}
  void analyze(const edm::Event& e, const edm::EventSetup& es) override {
    const auto& g = es.getData(g_);
    for (const auto& d : e.get(c_)) {
      const auto* u = dynamic_cast<const PixelGeomDetUnit*>(g.idToDetUnit(DetId(d.detId())));
      if (!u)
        continue;
      for (const auto& c : d) {
        const auto q = u->surface().toGlobal(u->specificTopology().localPosition(MeasurementPoint(c.center(), c.column() + 0.5)));
        of_ << e.luminosityBlock() << " " << e.id().event() << " " << DetId(d.detId()).subdetId() << " " << d.detId() << " " << q.perp() << " " << float(q.phi()) << " " << q.z() << " " << c.size() << "\n";
      }
    }
  }
private:
  const edm::EDGetTokenT<Phase2TrackerCluster1DCollectionNew> c_;
  const edm::ESGetToken<TrackerGeometry, TrackerDigiGeometryRecord> g_;
  std::ofstream of_;
};
DEFINE_FWK_MODULE(MuhltClusterDump);
