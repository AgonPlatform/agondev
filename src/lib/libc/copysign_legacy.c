#include <math.h>
#if __SIZEOF_DOUBLE__ == 4
double copysign(double x, double y) { return copysignf(x,y); }
#endif
