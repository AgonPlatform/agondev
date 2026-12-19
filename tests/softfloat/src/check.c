#include <fenv.h>
#include <stdio.h>
#include <math.h>
typedef union { float f; unsigned long u; } Bits;
static volatile Bits tiny={.u=1}, inf={.u=0x7f800000}, negzero={.u=0x80000000};
static volatile float a=3, b=2, x=1.00000011920928955078125f, y=0.99999988079071044921875f;
static volatile long n=-12345;
static volatile unsigned long u=0xffffffffUL;
static volatile unsigned long long wide=0xffffffffffffffffULL;
static volatile long long signed_wide=-4294967296LL;
static volatile float half=0.5f, zero=0, huge=0x1p63f;
static int errors;
#define CHECK(expr) do { if (!(expr)) { puts("FAIL " #expr); errors++; } } while(0)
#define RAW(v) ((Bits){.f=(v)}.u)
int main(void) {
    CHECK(RAW(a+b)==0x40a00000);
    CHECK(RAW(a-b)==0x3f800000);
    CHECK(RAW(a*b)==0x40c00000);
    CHECK(RAW(a/b)==0x3fc00000);
    CHECK(RAW(b/a)==0x3f2aaaab);
    CHECK(RAW(tiny.f+tiny.f)==2);
    CHECK(RAW(negzero.f*b)==0x80000000);
    CHECK(RAW(a/negzero.f)==0xff800000);
    CHECK(RAW(inf.f+b)==0x7f800000);
    CHECK(RAW((float)n)==0xc640e400);
    CHECK(RAW((float)u)==0x4f800000);
    CHECK((long)(-a/b)==-1);
    CHECK((unsigned long)a==3);
    CHECK(a>b && -a < -b);
    CHECK(negzero.f==0);
    CHECK(RAW(sqrtf(b))==0x3fb504f3);
    CHECK(RAW(fmaf(x,y,-1))==0xa8800000);
    CHECK(RAW(remainderf(a,b))==0xbf800000);
    CHECK(RAW((float)wide)==0x5f800000);
    CHECK(RAW((float)signed_wide)==0xcf800000);
    CHECK((long long)(-a/b)==-1LL);
    CHECK((unsigned long long)huge==0x8000000000000000ULL);
    CHECK(RAW(-zero)==0x80000000);
    CHECK(RAW(ceilf(-half))==0x80000000);
    CHECK(floorf(-half)==-1);
    CHECK(roundf(-half)==-1);
    CHECK(truncf(-a/b)==-1);
    CHECK(nearbyintf(half)==0);
    CHECK(rintf(a/b)==2);
    CHECK((RAW(sqrtf(-a)) & 0x7fc00000)==0x7fc00000);
    CHECK(a>=b && b<=a && a!=b && !(a<b));
    feclearexcept(FE_ALL_EXCEPT);
    CHECK(RAW(b/zero)==0x7f800000);
    CHECK(fetestexcept(FE_DIVBYZERO));
    fesetround(FE_DOWNWARD);
    CHECK(RAW(b/a)==0x3f2aaaaa);
    fesetround(FE_TONEAREST);
    volatile union { long double f; unsigned long long u; } extended;
    extended.f = a;
    CHECK(extended.u==0x4008000000000000ULL);
    CHECK(RAW((float)extended.f)==0x40400000);
    extended.f = tiny.f;
    CHECK(RAW((float)extended.f)==1);
    int exponent;
    float whole;
    CHECK(frexpf(tiny.f, &exponent)==half && exponent==-148);
    CHECK(RAW(ldexpf(half,-148))==1);
    CHECK(RAW(fabsf(negzero.f))==0);
    CHECK(fmodf(a,b)==1);
    CHECK(fmodf(-a,b)==-1);
    CHECK(modff(-a/b,&whole)==-half && whole==-1);
    CHECK(RAW(modff(-b,&whole))==0x80000000);
#ifdef REFERENCE_VECTORS
    static const unsigned long vectors[][6] = {
#include "vectors.inc"
    };
    for (unsigned i=0; i<sizeof vectors/sizeof vectors[0]; i++) {
        const unsigned long *v = vectors[i];
        volatile Bits lhs={.u=v[0]}, rhs={.u=v[1]};
        int before=errors;
        CHECK(RAW(lhs.f+rhs.f)==v[2]);
        CHECK(RAW(lhs.f-rhs.f)==v[3]);
        CHECK(RAW(lhs.f*rhs.f)==v[4]);
        CHECK(RAW(lhs.f/rhs.f)==v[5]);
        if (i==127) puts("VECTORS_DONE");
        if (errors!=before) {
            printf("vector %u\n", i);
            break;
        }
    }
#endif
    puts(errors ? "SF_FAILED" : "SF_PASS");
    return errors;
}
