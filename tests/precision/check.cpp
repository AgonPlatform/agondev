#include <cmath>
#include <limits>
#include <cstdlib>
#include <stdio.h>
static_assert(sizeof(double)==8 && sizeof(float)==4 && sizeof(long double)==8,"ABI");
static_assert(std::numeric_limits<double>::digits==(53),"precision");
static_assert(std::numeric_limits<float>::max_digits10==9,"float decimal digits");
static_assert(std::numeric_limits<double>::max_digits10==(17),"double decimal digits");
static_assert(std::numeric_limits<long double>::max_digits10==17,"long double decimal digits");
int main() {
    volatile float x=4;
    volatile double y=4;
    volatile long double z=4;
    bool ok=std::isfinite(y) && std::isnormal(z) && std::pow(x,0.5)==2
        && std::sqrt(4)==2 && std::pow(2,3)==8 && std::sqrt(x)==2 && std::sqrt(y)==2 && std::sqrt(z)==2
        && std::strtold("1.0000000000000002",nullptr)>1;
    puts(ok ? "@PASS" : "@FAIL");
    puts("DONE");
    return 0;
}
