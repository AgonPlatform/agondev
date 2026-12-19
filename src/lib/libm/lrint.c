#include <math.h>

long lrintf(float x)
{
    return rintf(x);
}

#ifndef AGON_WIDE
long lrint(double) __attribute__((alias("lrintf")));
#endif
