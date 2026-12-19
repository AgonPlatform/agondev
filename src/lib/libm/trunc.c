#include <math.h>
#include "binary32.h"

float truncf(float x)
{
    Value input = {.f = x};
    Value result = {.bits = f32_roundToInt(input.bits, softfloat_round_minMag, false)};
    return result.f;
}

#ifndef AGON_WIDE
double trunc(double) __attribute__((alias("truncf")));
#endif
