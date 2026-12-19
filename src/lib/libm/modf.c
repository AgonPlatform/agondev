#include <math.h>
#include "binary32.h"

float modff(float x, float *whole)
{
    *whole = truncf(x);
    if (((Value){.f = x}.u & 0x7fffffffUL) == 0x7f800000UL)
        return copysignf(0, x);
    return copysignf(x - *whole, x);
}

#ifndef AGON_WIDE
double modf(double x, double *whole) __attribute__((alias("modff")));
#endif
