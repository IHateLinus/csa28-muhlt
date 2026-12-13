#include <cstdio>
#include "ap_fixed.h"
int main() {
  double a[4] = {5.6533349391874275, 0.03477876333443834, 0.032506522838098864, 0.024752809174909053};
  double b[4] = {-1, .18245, .20898, .17286};
  for (int i = 0; i < 4; ++i)
    printf("aPhi[%d] = %.6f -> ap_fixed<15,2> = %.6f ; -bPhi -> %.6f\n", i, a[i], ap_fixed<15, 2>(a[i]).to_double(), ap_fixed<15, 2>(-b[i]).to_double());
  return 0;
}
