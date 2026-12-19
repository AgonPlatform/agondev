#include "fdlibm.h"

long lrintl(long double x)
{
    return (long)rintl(x);
}

#ifdef AGON_WIDE
long lrint(double) __attribute__((alias("lrintl")));
#endif
