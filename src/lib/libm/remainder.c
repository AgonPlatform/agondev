#include <math.h>
#include "binary32.h"

float remainderf(float x, float y)
{
    return (Value){.bits = f32_rem((Value){.f = x}.bits, (Value){.f = y}.bits)}.f;
}

#ifndef AGON_WIDE
double remainder(double, double) __attribute__((alias("remainderf")));
#endif
