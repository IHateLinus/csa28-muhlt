// Every conversion of a gmtKMTFMuons_cfi value to an ap type in KMTFCore.cc / Phase2L1TGMTKMTFProducer.cc (CMSSW_20_1_0_pre5)
#include <cstdio>
#include "ap_fixed.h"
#define P(label, T, x) printf("%-48s %-22s in=% .8f  out=% .8f  %s\n", label, #T, (double)(x), T(x).to_double(), (fabs(T(x).to_double()-(x))>0.5)?"<-- WRAP/SAT":"")
#include <cmath>
typedef ap_fixed<15,2> F15_2; typedef ap_fixed<14,1> F14_1; typedef ap_ufixed<15,1> U15_1;
typedef ap_fixed<10,4> F10_4; typedef ap_ufixed<16,0> U16_0; typedef ap_ufixed<17,0> U17_0;
typedef ap_ufixed<16,5> U16_5; typedef ap_ufixed<14,1> U14_1; typedef ap_fixed<8,2> F8_2;
typedef ap_ufixed<18,0> U18_0; typedef ap_ufixed<8,1> U8_1;
int main() {
  double aPhi[4] = {5.6533349391874275, 0.03477876333443834, 0.032506522838098864, 0.024752809174909053};
  double aPhiB[4] = {-2.02, -0.2994087741381382, -0.4033668521165302, -0.3592231728688621};
  double bPhi[4] = {-1, .18245, .20898, .17286};
  double bPhiB[4] = {-1, 1.18245, 1.20898, 1.17286};
  double zdR[4] = {445.0, 526.0-445.0, 635.0-526.0, 730.0-635.0};
  char l[64];
  for (int i=0;i<4;++i){ sprintf(l,"L570 aPhi[%d]",i); P(l,F15_2,aPhi[i]); }
  for (int i=0;i<4;++i){ sprintf(l,"L572 -bPhi[%d]",i); P(l,F15_2,-bPhi[i]); }
  for (int i=0;i<4;++i){ sprintf(l,"L582 aPhiB[%d]",i); P(l,F14_1,aPhiB[i]); }
  for (int i=0;i<4;++i){ sprintf(l,"L584 bPhiB[%d]",i); P(l,U15_1,bPhiB[i]); }
  P("L615 aPhiB[0] (vertex step, 2nd order)",F10_4,aPhiB[0]);
  P("L616 aPhiBNLO[0]",U16_0,9.04133e-05);
  P("L557 eLoss[0]",U17_0,6.77765e-05);
  P("L100/533 phiB scale",U16_5,28.5205658);
  for (int i=0;i<4;++i){ sprintf(l,"L599 zdeltaR[%d]*2/1500",i); P(l,U14_1,zdR[i]*2.0/1500.0); }
  double cp[6]={-0.323,-0.508,-0.578,-0.228,-0.343,-0.100}, cd[6]={0.241,0.575,0.892,0.347,0.707,0.336};
  double ebp[6]={5*0.009,5*0.016,5*0.012,5*0.013,5*0.055,5*0.01}, ebd[6]={5*0.108,5*0.161,5*0.148,5*0.146,5*0.189,5*0.100};
  for(int i=0;i<6;++i){ sprintf(l,"L1383 chiSquarePrompt[%d]",i); P(l,F8_2,cp[i]); }
  for(int i=0;i<6;++i){ sprintf(l,"L1383 chiSquareDisp[%d]",i); P(l,F8_2,cd[i]); }
  for(int i=0;i<6;++i){ sprintf(l,"L1382 chiSquareErrBPrompt[%d]",i); P(l,F8_2,ebp[i]); }
  for(int i=0;i<6;++i){ sprintf(l,"L1382 chiSquareErrBDisp[%d]",i); P(l,F8_2,ebd[i]); }
  P("L1250 eta m",U18_0,0.03602); P("L1251 eta b",U18_0,0.66840);
  P("Producer L103 z0 scale",U18_0,(1500.0/65536)/(1.6*16)); P("Producer L131 dxy scale",U8_1,1.606);
  return 0;
}
