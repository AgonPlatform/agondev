#include "fdlibm.h"

long lroundl(long double x)
{
    return (long)roundl(x);
}

#ifdef AGON_WIDE
long lround(double) __attribute__((alias("lroundl")));
#endif
