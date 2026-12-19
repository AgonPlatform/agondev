#include <math.h>
#include "binary32.h"

float roundf(float x)
{
    Value input = {.f = x};
    Value result = {.bits = f32_roundToInt(input.bits, softfloat_round_near_maxMag, false)};
    return result.f;
}

#ifndef AGON_WIDE
double round(double) __attribute__((alias("roundf")));
#endif
