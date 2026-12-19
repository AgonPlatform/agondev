#include "fdlibm.h"

long double truncl(long double x)
{
    return (Wide){.bits=f64_roundToInt((Wide){.f=x}.bits, softfloat_round_minMag, false)}.f;
}

#ifdef AGON_WIDE
double trunc(double) __attribute__((alias("truncl")));
#endif
