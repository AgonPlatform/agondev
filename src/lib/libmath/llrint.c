#include <math.h>

long long llrintf(float x)
{
    return rintf(x);
}

#ifndef AGON_WIDE
long long llrint(double) __attribute__((alias("llrintf")));
#endif
