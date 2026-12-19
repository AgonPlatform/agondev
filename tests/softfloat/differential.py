"""Compare target results and sticky flags to a built pre-optimization tree."""
import argparse
from pathlib import Path
import random
import tempfile
from compare import ROOT, HEADER, build, execute


def operands():
    edges = [0,1,2,0x7fffff,0x800000,0x800001,0x3f000000,0x3f7fffff,
             0x3f800000,0x3f800001,0x40000000,0x7f7fffff,0x7f800000,
             0x7fc00001,0x7f800001,0x80000000,0x80000001,0xbf800000,
             0xff800000,0xffc00001]
    for x in edges:
        for y in edges:
            yield x,y
    rng = random.Random(0x24ad1)
    for _ in range(624):
        yield rng.getrandbits(32),rng.getrandbits(32)


def program(pairs):
    data = ",".join("{%#xUL,%#xUL}"%v for v in pairs)
    return HEADER + """
#include <fenv.h>
static const unsigned long pairs[][2] = {""" + data + r"""};
static void emit(unsigned long x) {
    for (int i=28;i>=0;i-=4) putchar("0123456789abcdef"[(x>>i)&15]);
}
#define TEST(expr) do { \
    feclearexcept(FE_ALL_EXCEPT); \
    sink=(expr); \
    unsigned flags=fetestexcept(FE_ALL_EXCEPT); \
    emit((Bits){.f=sink}.u); emit(flags); \
} while(0)
int main(void) {
    for (int i=0;i<sizeof pairs/sizeof pairs[0];i++) {
        a=(Bits){.u=pairs[i][0]}.f;
        b=(Bits){.u=pairs[i][1]}.f;
        for (int mode=0;mode<4;mode++) {
            fesetround(mode);
            putchar('@');
            TEST(a+b); TEST(a-b); TEST(a*b); TEST(a/b);
            TEST(a<b); TEST(a==b);
            volatile unsigned shift=(i+mode)&31;
            volatile unsigned long word=pairs[i][0];
            emit(word>>shift);
            putchar(10);
        }
    }
    puts("DONE");
    return 0;
}
"""


def run(root, code):
    with tempfile.TemporaryDirectory() as tmp:
        build(root,Path(tmp),code)
        return [s for _,s in execute(Path(tmp),120)]


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline",type=Path)
    args=parser.parse_args()
    pairs=list(operands())
    code=program(pairs)
    before=run(args.baseline.resolve(),code)
    after=run(ROOT,code)
    if len(before)!=4*len(pairs) or len(before)!=len(after):
        raise SystemExit(f"Incomplete output: {len(before)}, {len(after)}")
    for i,(old,new) in enumerate(zip(before,after)):
        x,y=pairs[i//4]
        expected=x>>((i//4+i%4)&31)
        if old!=new or len(new)!=104 or int(new[-8:],16)!=expected:
            raise SystemExit(f"Mismatch {x:08x} {y:08x} mode {i%4}\n{old}\n{new}")
    print(f"{len(after)} rows matched, including flags and integer shifts")

    # Exercise the multi-term pi/2 reduction path, including neighbors
    # of powers of two throughout the finite binary32 exponent range.
    angles = [(exp << 23) + offset for exp in range(135,255)
              for offset in (-1,0,1,0x345678)]
    angles += [x | 0x80000000 for x in angles]
    table = ",".join(f"0x{x:08x}UL" for x in angles)
    trig = code[:code.index("int main")] + """
static const unsigned long angles[] = {""" + table + """};
int main(void) {
    for (int i=0;i<sizeof angles/sizeof angles[0];i++) {
        a=(Bits){.u=angles[i]}.f;
        putchar('@');
        TEST(sinf(a)); TEST(cosf(a)); TEST(tanf(a));
        putchar(10);
    }
    puts("DONE");
    return 0;
}
"""
    before=run(args.baseline.resolve(),trig)
    after=run(ROOT,trig)
    if len(before)!=len(angles) or len(before)!=len(after):
        raise SystemExit("Incomplete trigonometric output")
    for x,old,new in zip(angles,before,after):
        if len(new)!=48 or old!=new:
            raise SystemExit(f"Trig mismatch {x:08x}\n{old}\n{new}")
    print(f"{len(after)} large angles matched for sin, cos, tan and flags")

    # Sample every finite exponent, including both ends of each binade.
    rng = random.Random(384)
    roots = [x for x,y in pairs]
    roots.extend((exp<<23)|m for exp in range(255)
                 for m in (0,1,0x7ffffe,0x7fffff,rng.getrandbits(23)))
    table = ",".join(f"0x{x:08x}UL" for x in roots)
    sqrt = code[:code.index("int main")] + "static const unsigned long roots[]={" + table + """};
int main(void) {
    for (int i=0;i<sizeof roots/sizeof roots[0];i++) {
        a=(Bits){.u=roots[i]}.f;
        for (int mode=0;mode<4;mode++) {
            fesetround(mode);
            putchar('@');
            TEST(sqrtf(a));
            putchar(10);
        }
    }
    puts("DONE");
    return 0;
}
"""
    before=run(args.baseline.resolve(),sqrt)
    after=run(ROOT,sqrt)
    if len(before)!=4*len(roots) or len(before)!=len(after):
        raise SystemExit("Incomplete sqrtf output")
    for i,(old,new) in enumerate(zip(before,after)):
        if len(new)!=16 or old!=new:
            raise SystemExit(f"sqrtf mismatch {roots[i//4]:08x} mode {i%4} {old} {new}")
    print(f"{len(after)} sqrtf results and flags matched")
