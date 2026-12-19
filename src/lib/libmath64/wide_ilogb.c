#include "fdlibm.h"

int ilogbl(long double x)
{
    int e;
    if (x==0) return FP_ILOGB0;
    if (!isfinite(x)) return FP_ILOGBNAN;
    frexpl(x,&e);
    return e-1;
}

#ifdef AGON_WIDE
int ilogb(double) __attribute__((alias("ilogbl")));
#endif
