#include <math.h>
#include "binary32.h"

float fmaf(float x, float y, float z)
{
    return (Value){.bits = f32_mulAdd((Value){.f = x}.bits, (Value){.f = y}.bits, (Value){.f = z}.bits)}.f;
}

#ifndef AGON_WIDE
double fma(double, double, double) __attribute__((alias("fmaf")));
#endif
