#include <math.h>
#include "binary32.h"

float fabsf(float x)
{
    Value v = {.f = x};
    v.u &= 0x7fffffffUL;
    return v.f;
}

#ifndef AGON_WIDE
double fabs(double x) __attribute__((alias("fabsf")));
#endif
