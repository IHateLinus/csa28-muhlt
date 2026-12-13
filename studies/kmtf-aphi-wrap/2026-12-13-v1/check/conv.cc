// Independent check: convert configured KMTF propagation coefficients to the ap types of KMTFCore.cc propagate()
#include <cstdio>
#include <cmath>
#include "ap_fixed.h"
static const int BITSPARAM = 14;
template <class T> void show(const char* name, const char* type, int i, double v, double lsb) {
  T t = v; double c = t.to_double(); double d = c - v;
  printf("%-9s[%d] %-18s cfg=% .16g  ap=% .10f  ap-cfg=% .3e  |diff|/LSB=%8.3f  %s\n", name, i, type, v, c, d,
         std::fabs(d) / lsb, std::fabs(d) < lsb ? "OK" : "LOST");
}
int main() {
  double aPhi[4] = {5.6533349391874275, 0.03477876333443834, 0.032506522838098864, 0.024752809174909053};
  double aPhiB[4] = {-2.02, -0.2994087741381382, -0.4033668521165302, -0.3592231728688621};
  double aPhiBNLO[4] = {9.04133e-05, 0, 0, 0};
  double bPhi[4] = {-1, .18245, .20898, .17286};
  double bPhiB[4] = {-1, 1.18245, 1.20898, 1.17286};
  for (int i = 0; i < 4; i++) show<ap_fixed<BITSPARAM + 1, 2> >("aPhi", "ap_fixed<15,2>", i, aPhi[i], std::pow(2., -13));
  for (int i = 0; i < 4; i++) show<ap_fixed<BITSPARAM + 1, 2> >("-bPhi", "ap_fixed<15,2>", i, -bPhi[i], std::pow(2., -13));
  for (int i = 0; i < 4; i++) show<ap_fixed<BITSPARAM, 1> >("aPhiB", "ap_fixed<14,1>", i, aPhiB[i], std::pow(2., -13));
  for (int i = 0; i < 4; i++) show<ap_ufixed<BITSPARAM + 1, 1> >("bPhiB", "ap_ufixed<15,1>", i, bPhiB[i], std::pow(2., -14));
  show<ap_fixed<10, 4> >("aPhiB", "ap_fixed<10,4>", 0, aPhiB[0], std::pow(2., -6));
  show<ap_ufixed<16, 0> >("aPhiBNLO", "ap_ufixed<16,0>", 0, aPhiBNLO[0], std::pow(2., -16));
  // verbose print path (line 587) uses ap_fixed<15,2> for aPhiB
  for (int i = 0; i < 4; i++) show<ap_fixed<BITSPARAM + 1, 2> >("aPhiB(v)", "ap_fixed<15,2>", i, aPhiB[i], std::pow(2., -13));
  return 0;
}
