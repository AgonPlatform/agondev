#include "fdlibm.h"

long double logbl(long double x)
{
    if (x==0) return -1.0L/fabsl(x);
    if (!isfinite(x)) return x*x;
    return ilogbl(x);
}

#ifdef AGON_WIDE
double logb(double) __attribute__((alias("logbl")));
#endif
