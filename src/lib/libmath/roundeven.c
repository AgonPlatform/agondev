#include <math.h>
#include "binary32.h"

float roundevenf(float x)
{
    Value input = {.f = x};
    Value result = {.bits = f32_roundToInt(input.bits, softfloat_round_near_even, false)};
    return result.f;
}

#ifndef AGON_WIDE
double roundeven(double) __attribute__((alias("roundevenf")));
#endif
