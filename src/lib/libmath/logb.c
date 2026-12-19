#include <math.h>

float logbf(float x)
{
    return floorf(log2f(x));
}

#ifndef AGON_WIDE
double logb(double) __attribute__((alias("logbf")));
#endif
