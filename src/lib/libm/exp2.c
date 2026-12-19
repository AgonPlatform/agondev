#include <math.h>

float exp2f(float x)
{
    return expf(x * (float)M_LN2);
}

#ifndef AGON_WIDE
double exp2(double) __attribute__((alias("exp2f")));
#endif
