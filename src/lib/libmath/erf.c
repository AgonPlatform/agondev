#include <math.h>

float erff(float x)
{
    return 1 - erfcf(x);
}

#ifndef AGON_WIDE
double erf(double) __attribute__((alias("erff")));
#endif

//long double erfl(long double x)
//{
//    return 1 - erfcl(x);
//}
