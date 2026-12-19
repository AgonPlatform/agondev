"""Run ABI probes, integer-bit arithmetic vectors and math accuracy checks."""
import random
import re
import struct
import subprocess
import tempfile
from collections import Counter
from pathlib import Path
from mathcheck import HERE, ROOT, build, check, execute, raw


def check_exports():
    """Catch missing or duplicate public functions, including stale aliases."""
    release = ROOT / "release"
    header = (release / "include/math.h").read_text()
    functions = set(re.findall(
        r"^(?:double|long double|float|int|long|long long)\s+(\w+)\(", header, re.M))
    if not functions:
        raise RuntimeError("No math declarations found")
    archive = "libagon.a"
    nm = release / "bin/ez80-none-elf-nm"
    text = subprocess.check_output(
        [nm, "-g", release / "lib" / archive], text=True)
    counts = Counter(re.findall(r"^[0-9a-fA-F]+ T _(\w+)$", text, re.M))
    wrong = {name: counts[name] for name in functions if counts[name] != 1}
    if wrong:
        raise RuntimeError(f"{archive} export counts: {wrong}")
    print(archive, len(functions), "unique math exports")


def promoted_arguments():
    # Keep one float live while the other widens for a variadic call.
    # Losing A in __ftod corrupts the sign and exponent of the next value.
    code = r'''
#include <stdio.h>
int main(void) {
    for (float f=0; f<=300; f+=20) {
        float c=(5.0/9.0)*(f-32);
        printf("@%3.0f %6.1f\n",f,c);
    }
    puts("DONE");
    return 0;
}
'''
    with tempfile.TemporaryDirectory() as tmp:
        card = Path(tmp)
        build(card,code)
        actual = [text for _,text in execute(card)]
    expected = [f"{f:3.0f} {(f-32)*5/9:6.1f}" for f in range(0,301,20)]
    if actual != expected:
        raise SystemExit(f"Promotion regression: {actual}")
    print("promoted argument pairs", len(actual))


def vectors():
    rng=random.Random(0x6464)
    def operand():
        bits=rng.randrange(1,0x7ff0000000000000) | rng.getrandbits(1)<<63
        return struct.unpack('>d',bits.to_bytes(8,'big'))[0]
    pairs=[(operand(),operand()) for _ in range(256)]
    # Dense products, cancellation, exponent boundaries and exact quotients.
    edge=[2.0**-1074, 2.0**-1022, 1.0-2.0**-53, 1.0, 1.0+2.0**-52,
          2.0-2.0**-52, float.fromhex('0x1.fffffffffffffp1023')]
    pairs.extend((x,y) for x in edge for y in edge)
    pairs.extend((rng.uniform(1,2),rng.uniform(1,2)) for _ in range(256))
    for a,b in pairs:
        yield '{'+','.join(f'0x{raw(z):016x}ULL' for z in (a,b,a+b,a-b,a*b,a/b))+'}'


def probe(cpp):
    source=(HERE/('check.cpp' if cpp else 'src/check.c')).read_text()
    if not cpp:
        source=source.replace('/* VECTORS */','''
    static const uint64_t cases[][6]={'''+',\n'.join(vectors())+'''};
    for (unsigned i=0;i<sizeof cases/sizeof cases[0];++i) {
        const uint64_t *v=cases[i];
        volatile long double x=(Word){.bits=v[0]}.f;
        volatile long double y=(Word){.bits=v[1]}.f;
        CHECK(RAW(x+y)==v[2]);
        CHECK(RAW(x-y)==v[3]);
        CHECK(RAW(x*y)==v[4]);
        CHECK(RAW(x/y)==v[5]);
        if (i<12) {
            snprintf(out,sizeof out,"%.17Lg",x);
            CHECK(RAW(strtold(out,0))==v[0]);
        }
        if (bad) { printf("@vector %u\\n",i); break; }
    }
    puts("@VECTORS");
''')
    with tempfile.TemporaryDirectory() as tmp:
        card=Path(tmp)
        build(card,source,cpp=cpp)
        lines=[s for _,s in execute(card,180)]
    print('C++' if cpp else 'C',lines,flush=True)
    if lines!=(['PASS'] if cpp else ['VECTORS','PASS']):
        raise SystemExit(1)


if __name__=='__main__':
    check_exports()
    promoted_arguments()
    probe(False)
    probe(True)
    for kind in ('float','double','long double'):
        if check(kind,32)>3:
            raise SystemExit(1)
