#include <math.h>

long long llroundf(float x)
{
    return roundf(x);
}

#ifndef AGON_WIDE
long long llround(double) __attribute__((alias("llroundf")));
#endif
