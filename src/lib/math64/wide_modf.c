#include "fdlibm.h"

long double modfl(long double x, long double * y)
{
    *y=truncl(x);
    if (isinf(x)) return copysignl(0,x);
    return copysignl(x-*y,x);
}

#ifdef AGON_WIDE
double modf(double, double *) __attribute__((alias("modfl")));
#endif
