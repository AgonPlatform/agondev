#include <math.h>

float fmaxf(float x, float y)
{
    if (x != y) return x < y ? y : x;
    return signbit(x) || isnan(x) ? y : x;
}

#ifndef AGON_WIDE
double fmax(double, double) __attribute__((alias("fmaxf")));
#endif
