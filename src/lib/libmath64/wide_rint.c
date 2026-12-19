#include "fdlibm.h"

long double rintl(long double x)
{
    return (Wide){.bits=f64_roundToInt((Wide){.f=x}.bits, softfloat_roundingMode, true)}.f;
}

#ifdef AGON_WIDE
double rint(double) __attribute__((alias("rintl")));
#endif
