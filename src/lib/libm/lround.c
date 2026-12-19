#include <math.h>

long lroundf(float x)
{
    return roundf(x);
}

#ifndef AGON_WIDE
long lround(double) __attribute__((alias("lroundf")));
#endif
