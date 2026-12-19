"""Compare binary64 results and FP flags across two built agondev trees."""
from pathlib import Path
import argparse
import random
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'softfloat'))
from compare import ROOT, build, execute

def pairs():
    edges=[0,1,2,0xfffffffffffff,0x10000000000000,0x3fefffffffffffff,
           0x3ff0000000000000,0x3ff0000000000001,0x4000000000000000,
           0x7fefffffffffffff,0x7ff0000000000000,0x7ff0000000000001,
           0x7ff8000000000000,0x8000000000000000,0x8000000000000001,
           0xbff0000000000000,0xfff0000000000000,0xfff8000000000000]
    for x in edges:
        for y in edges:
            yield x,y
    rng=random.Random(6401)
    for _ in range(188):
        yield rng.getrandbits(64),rng.getrandbits(64)

def run(root,code):
    with tempfile.TemporaryDirectory() as tmp:
        build(root,Path(tmp),code)
        return [s for _,s in execute(Path(tmp),180)]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline',type=Path,help='Reference checkout with a built release directory')
    baseline=parser.parse_args().baseline.resolve()
    data=list(pairs())
    table=','.join('{%#xULL,%#xULL}'%p for p in data)
    code='''#include <stdint.h>
#include <stdio.h>
#include <math.h>
#include <fenv.h>
typedef union { double x; uint64_t u; unsigned char b[8]; } Word;
static const uint64_t pairs[][2]={'''+table+'''};
static volatile double a,b;
static void emit(unsigned char x) {
    const char *digits="0123456789abcdef";
    putchar(digits[x>>4]); putchar(digits[x&15]);
}
#define TEST(expr) do { feclearexcept(FE_ALL_EXCEPT); Word w={.x=(expr)}; emit(fetestexcept(FE_ALL_EXCEPT)); for(int k=7;k>=0;k--) emit(w.b[k]); } while(0)
int main(void) {
    for(int i=0;i<sizeof pairs/sizeof pairs[0];i++) {
        a=(Word){.u=pairs[i][0]}.x; b=(Word){.u=pairs[i][1]}.x;
        for(int m=0;m<4;m++) {
            fesetround(m);
            putchar('@');
            TEST(a+b); TEST(a-b); TEST(a*b); TEST(a/b); TEST(sqrt(a));
            TEST(a<b); TEST(a==b);
            putchar(10);
        }
    }
    puts("DONE");
    return 0;
}'''
    before=run(baseline,code)
    after=run(ROOT,code)
    if len(before)!=4*len(data) or len(before)!=len(after):
        raise SystemExit(f'Incomplete output {len(before)}, {len(after)}')
    for i,(x,y) in enumerate(zip(before,after)):
        if len(x)!=126 or x!=y:
            raise SystemExit(f'Mismatch {data[i//4]} mode {i%4} {x} {y}')
    print(len(after),'binary64 rows matched including flags')

    # Cover all finite exponents without embedding a large table on target.
    roots=code[:code.index("int main")] + """
int main(void) {
    static const uint64_t fractions[]={0,1,0x5555555555555ULL,0xfffffffffffffULL};
    for (int exp=0;exp<2047;exp++) {
        for (int j=0;j<4;j++) {
            a=(Word){.u=((uint64_t)exp<<52)|fractions[j]}.x;
            putchar('@');
            for(int m=0;m<4;m++) {
                fesetround(m);
                TEST(sqrt(a));
            }
            putchar(10);
        }
    }
    puts("DONE");
    return 0;
}
"""
    before=run(baseline,roots)
    after=run(ROOT,roots)
    if len(before)!=2047*4 or len(before)!=len(after):
        raise SystemExit("Incomplete sqrt output")
    for i,(x,y) in enumerate(zip(before,after)):
        if len(x)!=72 or x!=y:
            raise SystemExit(f"sqrt mismatch at exponent {i//4} fraction index {i%4} {x} {y}")
    print(len(after)*4,'sqrt results and flags matched')

if __name__=='__main__':
    main()
