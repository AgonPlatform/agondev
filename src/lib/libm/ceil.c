#include <math.h>
#include "binary32.h"

float ceilf(float x)
{
    Value input = {.f = x};
    Value result = {.bits = f32_roundToInt(input.bits, softfloat_round_max, false)};
    return result.f;
}

#ifndef AGON_WIDE
double ceil(double) __attribute__((alias("ceilf")));
#endif
