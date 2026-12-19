#include "fdlibm.h"

long double roundevenl(long double x)
{
    return (Wide){.bits=f64_roundToInt((Wide){.f=x}.bits, softfloat_round_near_even, false)}.f;
}

#ifdef AGON_WIDE
double roundeven(double) __attribute__((alias("roundevenl")));
#endif
