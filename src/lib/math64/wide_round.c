#include "fdlibm.h"

long double roundl(long double x)
{
    return (Wide){.bits=f64_roundToInt((Wide){.f=x}.bits, softfloat_round_near_maxMag, false)}.f;
}

#ifdef AGON_WIDE
double round(double) __attribute__((alias("roundl")));
#endif
