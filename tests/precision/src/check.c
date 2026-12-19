#include <fenv.h>
#include <stdio.h>
#include <math.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
_Static_assert(sizeof(float)==4 && sizeof(double)==8 && sizeof(long double)==8,"ABI");
typedef union { long double f; uint64_t bits; } Word;
#define RAW(x) ((Word){.f=(x)}.bits)
#define CHECK(x) do { if (!(x)) { puts("@FAIL " #x); bad++; } } while (0)
static volatile long double a=3, b=2, one=1, ulp=0x1p-52L;
static volatile long n=-12345;
static volatile unsigned long u=0xffffffffUL;
static volatile long long w=-4294967297LL;
static volatile unsigned long long m=0xffffffffffffffffULL;
int main(void) {
    int bad=0;
    CHECK(RAW(a+b)==0x4014000000000000ULL);
    CHECK(RAW(a-b)==0x3ff0000000000000ULL);
    CHECK(RAW(a*b)==0x4018000000000000ULL);
    CHECK(RAW(b/a)==0x3fe5555555555555ULL);
    CHECK(RAW(one+ulp)==0x3ff0000000000001ULL);
    CHECK(a>b && b<a && b!=a && one==one && -a < -b);
    CHECK(RAW(-a)==0xc008000000000000ULL);
    CHECK((long)(-a/b)==-1);
    CHECK((unsigned long)a==3);
    CHECK((long long)(-a)==-3);
    CHECK((unsigned long long)b==2);
    CHECK(RAW((long double)n)==0xc0c81c8000000000ULL);
    CHECK(RAW((long double)u)==0x41efffffffe00000ULL);
    CHECK((long long)(long double)w==w);
    CHECK(RAW((long double)m)==0x43f0000000000000ULL);
    volatile double d=1, step=0x1p-52;
    CHECK(RAW(d+step)==(0x3ff0000000000001ULL));
    CHECK(RAW(sqrtl(b))==0x3ff6a09e667f3bcdULL);
    CHECK(RAW(fmal(one+ulp,one-ulp,-one))==0xb970000000000000ULL);
    CHECK(remainderl(a,b)==-1);
    CHECK(floorl(-a/b)==-2 && ceill(-a/b)==-1);
    CHECK(RAW(ldexpl(one,-1074))==1);
    CHECK(RAW(nextafterl(one,b))==0x3ff0000000000001ULL);
    CHECK(isinf(one/(one-one)) && isnan(sqrtl(-one)) && isfinite(ulp));
    CHECK(isnormal(one) && !isnormal(0x1p-1074L));
    CHECK(RAW(strtold("1.0000000000000002",0))==0x3ff0000000000001ULL);
    CHECK(RAW(strtold("0x1.0000000000001p0",0))==0x3ff0000000000001ULL);
    CHECK(RAW(strtold("4.9406564584124654e-324",0))==1);
    CHECK(RAW(strtold("1.7976931348623157e308",0))==0x7fefffffffffffffULL);
    CHECK(RAW(strtod("1.0000000000000002",0))==RAW(d+step));
    CHECK(RAW(atof("1.0000000000000002"))==RAW(d+step));
    float ff=0;
    double dd=0;
    long double ll=0;
    int tail=0;
    CHECK(sscanf("2.5 1.0000000000000002 1.0000000000000002 17","%f %lf %Lf %d",&ff,&dd,&ll,&tail)==4);
    CHECK(ff==2.5f && dd==d+step && ll==one+ulp && tail==17);
    char out[96];
    snprintf(out,sizeof out,"%.2f %.17g %.17Lg %d",ff,d+step,one+ulp,17);
    CHECK(!strcmp(out,"2.50 1.0000000000000002 1.0000000000000002 17"));
    snprintf(out,sizeof out,"%a %.2Le %.0Lf",d+step,a/b,2.5L);
    CHECK(!strcmp(out,"0x1.0000000000001p+0 1.50e+00 2"));
    snprintf(out,sizeof out,"%.17Lg",0x1p-1074L);
    CHECK(!strcmp(out,"4.9406564584124654e-324"));
    CHECK(RAW(strtold(out,0))==1);
    CHECK(RAW(sinl(0x1p80L))==0xbfeb7727fa80ca37ULL);
    CHECK(fmodl(a,b)==1);
    CHECK(RAW(sqrtl(0x1p-1000L))==RAW(0x1p-500L));
    CHECK((double)(float)(one+ulp)==1);
    CHECK((one+ulp)>one && ((float)one+ulp)>one);
    volatile long double halfstep=0x1p-53L;
    feclearexcept(FE_ALL_EXCEPT);
    CHECK(RAW(one+halfstep)==RAW(one));
    CHECK(fetestexcept(FE_INEXACT));
    volatile double tiny=0x1p-1074, next=0x1.0000000000001p0;
    CHECK(RAW(tiny/b)==0);
    CHECK(RAW(next*next)==0x3ff0000000000002ULL);
    fesetround(FE_UPWARD);
    CHECK(RAW(tiny/b)==1);
    CHECK(RAW(next*next)==0x3ff0000000000003ULL);
    CHECK(RAW(b/a)==0x3fe5555555555556ULL);
    CHECK(RAW(one+halfstep)==0x3ff0000000000001ULL);
    fesetround(FE_DOWNWARD);
    CHECK(RAW(-one-halfstep)==0xbff0000000000001ULL);
    fesetround(FE_TOWARDZERO);
    CHECK(RAW(b/a)==0x3fe5555555555555ULL);
    fesetround(FE_TONEAREST);
    CHECK(nexttowardf(1,one+ulp)==0x1.000002p0f);
    CHECK(strtold("0x1.8p+2",0)==6);
    CHECK(strtold("1e100",0)==1e100L);
    CHECK(strtold("1e-300",0)==1e-300L);
    snprintf(out,sizeof out,"%.17Lg",1.7976931348623157e308L);
    CHECK(!strcmp(out,"1.7976931348623157e+308"));
    snprintf(out,sizeof out,"%+.1Lf %.1Lf %.0Lf",-0.0L,0.125L,9.5L);
    CHECK(!strcmp(out,"-0.0 0.1 10"));
    /* VECTORS */
    puts(bad ? "@FAILED" : "@PASS");
    puts("DONE");
    return bad;
}
