#include <math.h>
#include "binary32.h"

float scalbnf(float x, int n)
{
    return ldexpf(x, n);
}

#ifndef AGON_WIDE
double scalbn(double x, int n) __attribute__((alias("scalbnf")));
#endif
