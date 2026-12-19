#include <math.h>

float fdimf(float x, float y)
{
    return fmaxf(x - y, 0);
}

#ifndef AGON_WIDE
double fdim(double, double) __attribute__((alias("fdimf")));
#endif
