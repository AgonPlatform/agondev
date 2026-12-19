#include <math.h>

float scalblnf(float x, long exp)
{
    return x * exp2f(exp);
}

#ifndef AGON_WIDE
double scalbln(double, long) __attribute__((alias("scalblnf")));
#endif
