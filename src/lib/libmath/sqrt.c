#include <math.h>
#include "binary32.h"

float sqrtf(float x)
{
    return (Value){.bits = f32_sqrt((Value){.f = x}.bits)}.f;
}

#ifndef AGON_WIDE
double sqrt(double) __attribute__((alias("sqrtf")));
#endif
