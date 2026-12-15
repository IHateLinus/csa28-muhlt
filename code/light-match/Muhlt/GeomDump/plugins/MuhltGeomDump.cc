// Writes the plane of every DT and CSC chamber (position, rotation, half sizes) to a csv. Input of the light track-to-segment matching.
#include <fstream>
#include "FWCore/Framework/interface/one/EDAnalyzer.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/EventSetup.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "Geometry/DTGeometry/interface/DTGeometry.h"
#include "Geometry/CSCGeometry/interface/CSCGeometry.h"
#include "Geometry/Records/interface/MuonGeometryRecord.h"
#include "DataFormats/GeometrySurface/interface/TrapezoidalPlaneBounds.h"
class MuhltGeomDump : public edm::one::EDAnalyzer<> {
public:
  explicit MuhltGeomDump(const edm::ParameterSet& p) : out_(p.getParameter<std::string>("out")), dt_(esConsumes()), csc_(esConsumes()) {}
  void analyze(const edm::Event&, const edm::EventSetup& es) override {
    std::ofstream f(out_); f.precision(9);
    f << "id,det,st,ring,ch,px,py,pz,xx,xy,xz,yx,yy,yz,zx,zy,zz,hwbot,hwtop,hlen\n";
    auto w = [&](uint32_t id, int d, int s, int r, int c, const BoundPlane& b) {
      const auto& p = b.position(); const auto& R = b.rotation(); float b0 = b.bounds().width() / 2, b1 = b0, hl = b.bounds().length() / 2;
      if (auto t = dynamic_cast<const TrapezoidalPlaneBounds*>(&b.bounds())) { b0 = t->parameters()[0]; b1 = t->parameters()[1]; hl = t->parameters()[3]; }
      f << id << ',' << d << ',' << s << ',' << r << ',' << c << ',' << p.x() << ',' << p.y() << ',' << p.z() << ',' << R.xx() << ',' << R.xy() << ',' << R.xz() << ','
        << R.yx() << ',' << R.yy() << ',' << R.yz() << ',' << R.zx() << ',' << R.zy() << ',' << R.zz() << ',' << b0 << ',' << b1 << ',' << hl << '\n'; };
    for (auto c : es.getData(dt_).chambers()) w(c->id().rawId(), 1, c->id().station(), c->id().wheel(), c->id().sector(), c->surface());
    for (auto c : es.getData(csc_).chambers()) w(c->id().rawId(), 2, c->id().station(), c->id().ring(), c->id().chamber(), c->surface());
  }
private:
  std::string out_;
  edm::ESGetToken<DTGeometry, MuonGeometryRecord> dt_;
  edm::ESGetToken<CSCGeometry, MuonGeometryRecord> csc_;
};
DEFINE_FWK_MODULE(MuhltGeomDump);
