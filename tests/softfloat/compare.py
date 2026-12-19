"""Measure the same target programs against two agondev builds."""
import argparse
import math
import os
from pathlib import Path
import random
import selectors
import shutil
import statistics
import struct
import subprocess
import tempfile
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FUNCTIONS = "acos asin atan atan2 cos cosh exp expm1 log log10 pow sin sinh tan tanh".split()
BINARY = {"atan2", "pow"}


def bits(x):
    try:
        return struct.unpack(">I", struct.pack(">f", x))[0]
    except OverflowError:
        return bits(math.copysign(math.inf, x))


def single(x):
    return struct.unpack(">f", struct.pack(">I", bits(x)))[0]


def cases(name, extended):
    rng = random.Random(804)
    lo, hi = {
        "asin": (-1, 1), "acos": (-1, 1), "log": (0.01, 50),
        "log10": (0.01, 50), "pow": (0.1, 5), "tan": (-1.5, 1.5)
    }.get(name, (-5, 5))
    pairs = [(rng.uniform(lo, hi), rng.uniform(-3, 3)) for _ in range(48)]
    if extended:
        pairs.append((0.6875, 1.125))  # Timed workload operands
        values = [0., -0., 2**-149, 2**-24, 0.5, 1., -1., math.inf, -math.inf, math.nan]
        if name in ("sin", "cos", "tan"):
            values += [single(math.pi/2) + i*2**-23 for i in (-2,-1,1,2)]
            values += [math.ldexp(rng.uniform(-1,1),e) for e in range(8,128,3)]
            values += [math.pi/2, math.pi, 1e5, 1e10, -1e20, 3.4028234e38]
        if name in ("exp", "expm1", "sinh", "cosh", "tanh"):
            values += [-104., -100., -80., 80., 88., 89., 100.]
        if name in ("log", "log10"):
            values += [1-2**-24, 1+2**-23, 2**-126, 3.4028234e38]
        pairs += [(x, 2.) for x in values]
        if name in ("asin","acos"):
            pairs += [(sign*(1+i*2**-24),2.) for sign in (-1,1) for i in (-2,-1,2)]
        if name == "atan2":
            pairs += [(y,x) for x in (-0.,0.,-1.,math.inf,-math.inf)
                      for y in (-0.,0.,math.inf,-math.inf)]
        if name == "pow":
            pairs += [(2,n) for n in (-151,-150,-149,-126,127,128)]
            pairs += [(-2,3),(-2,-3),(-2,.5),(0,-1),(1,math.nan),(math.nan,0)]
    for x,y in pairs:
        x,y = single(x),single(y)
        try:
            z = getattr(math,name)(x,y) if name in BINARY else getattr(math,name)(x)
        except ValueError:
            if x == 0 and name in ("log","log10"):
                z = -math.inf
            elif x == 0 and name == "pow" and y < 0:
                z = math.inf
            else:
                z = math.nan
        yield bits(x), bits(y), bits(z)


def build(root, card, code):
    (card/"src").mkdir()
    (card/"src/main.c").write_text(code)
    shutil.copy(HERE/"Makefile", card)
    env = dict(os.environ, PATH=str(root/"release/bin")+os.pathsep+os.environ["PATH"])
    subprocess.run(["make","-s"],cwd=card,env=env,stdout=subprocess.DEVNULL,check=True)
    (card/"bin/autoexec.txt").write_text("test\n")
    return (card/"bin/test.bin").stat().st_size


def execute(card, timeout=60):
    cli = Path(os.environ["EM"])/"agon-cli-emulator" if "EM" in os.environ else Path(shutil.which("agon-cli-emulator"))
    mos = os.getenv("MOS", cli.parent/"firmware/mos_platform.bin")
    with subprocess.Popen([cli,"-u","--mos",mos,"--sdcard",card/"bin"],
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT) as p:
        with selectors.DefaultSelector() as sel:
            sel.register(p.stdout,selectors.EVENT_READ)
            data = b""
            deadline = time.monotonic()+timeout
            try:
                while sel.select(max(0,deadline-time.monotonic())):
                    chunk = os.read(p.stdout.fileno(),4096)
                    stamp = time.perf_counter()
                    if not chunk:
                        break
                    data += chunk
                    while b"\n" in data:
                        line,data = data.split(b"\n",1)
                        line = line.strip().decode(errors="replace")
                        if line == "DONE":
                            return
                        if line.startswith("@"):
                            yield stamp,line[1:]
                raise RuntimeError("MOS completion marker missing: "+repr(data[-120:]))
            finally:
                p.kill()


HEADER = """#include <math.h>
#include <stdio.h>
typedef union { float f; unsigned long u; } Bits;
static volatile float a=0.6875f,b=1.125f,sink;
"""


def accuracy(root, extended):
    rows = []
    code = HEADER + """
static void emit(float x) {
    unsigned long word = (Bits){.f=x}.u;
    putchar('@');
    for (int i=28;i>=0;i-=4) putchar("0123456789abcdef"[(word>>i)&15]);
    putchar(10);
}
int main(void) {
"""
    for name in FUNCTIONS:
        vectors = list(cases(name,extended))
        rows.extend((name,*v) for v in vectors)
        table = ",".join("{%#xUL,%#xUL}"%(x,y) for x,y,z in vectors)
        args = "a,b" if name in BINARY else "a"
        code += f"""
    {{
        static const unsigned long v[][2] = {{{table}}};
        for (int i=0;i<{len(vectors)};i++) {{
            a=(Bits){{.u=v[i][0]}}.f;
            b=(Bits){{.u=v[i][1]}}.f;
            emit({name}f({args}));
        }}
    }}
"""
    code += '    puts("DONE"); return 0; }'
    with tempfile.TemporaryDirectory() as tmp:
        build(root,Path(tmp),code)
        got = [int(s,16) for _,s in execute(Path(tmp))]
    if len(got)!=len(rows):
        raise RuntimeError(f"received {len(got)} of {len(rows)}")
    errors = {name:[] for name in FUNCTIONS}
    for (name,x,y,z),g in zip(rows,got):
        mag = lambda u: u & 0x7fffffff
        if g==z or min(mag(g),mag(z))>0x7f800000:
            delta=0
        elif (g^z)>>31 or max(mag(g),mag(z))>=0x7f800000:
            delta=math.inf
        else:
            delta=abs(g-z)
        errors[name].append(delta)
        if extended and delta>3:
            print(f"{name} {x:08x} {y:08x} expected {z:08x} got {g:08x}")
    for name,ds in errors.items():
        print(name,len(ds),sum(d==0 for d in ds),sum(d<=3 for d in ds),max(ds))
    return max(map(max,errors.values()))


def benchmark(root, group, loop, samples, attempts=3):
    ops = {"add":"a+b","sub":"a-b","mul":"a*b","div":"a/b",
           "compare":"a<b","toint":"(long)a","fromint":"(float)integer"}
    if group in ops:
        expressions=[ops[group]]
    elif group=="arithmetic":
        expressions=["a+b","a-b","a*b","a/b"]
    elif group=="mixed":
        expressions=[n+"f("+("a,b" if n in BINARY else "a")+")" for n in FUNCTIONS]
    else:
        expressions=[group+"f("+("a,b" if group in BINARY else "a")+")"]
    body="\n".join("sink="+expr+";" for expr in expressions)
    if group in ("compare","toint"):
        body=body.replace("sink=","integer=")
    code=HEADER+("static volatile long integer=12345;" if group in ("compare","toint","fromint") else "")+f"""
int main(void) {{
    puts("@START");
    for (int j=0;j<{samples+1};j++) {{
        for (int i=0;i<{loop};i++) {{
            {body}
        }}
        puts("@TICK");
    }}
    puts("DONE");
    return 0;
}}
"""
    with tempfile.TemporaryDirectory() as tmp:
        size=build(root,Path(tmp),code)
        marks=list(execute(Path(tmp),120))
    if [m for t,m in marks]!=["START"]+["TICK"]*(samples+1):
        raise RuntimeError(marks)
    times=[(b[0]-a[0])*1000 for a,b in zip(marks[1:],marks[2:])]
    if min(times)<=0 and attempts>1:
        return benchmark(root,group,loop,samples,attempts-1)
    if min(times)<=0:
        raise RuntimeError("buffered emulator output")
    return size,statistics.median(times),min(times),max(times)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline",type=Path,help="Separate built agondev tree with original libagon.a")
    parser.add_argument("--samples",type=int,default=5)
    args=parser.parse_args()
    if args.samples < 1:
        parser.error("at least one sample required")
    print("function cases exact within_3_ulp max_ulp")
    if args.baseline:
        base=args.baseline.resolve()
        for root in [base,ROOT]:
            print(root,(root/"release/lib/libagon.a").stat().st_size)
            accuracy(root,False)
        print("workload iterations bytes median_ms min_ms max_ms (baseline then candidate)")
        for name in ["arithmetic",*FUNCTIONS,"mixed"]:
            loops=3000 if name=="arithmetic" else 40 if name=="mixed" else 400
            for root in [base,ROOT]:
                print(name,loops,*benchmark(root,name,loops,args.samples),flush=True)
    print("extended candidate")
    raise SystemExit(accuracy(ROOT,True)>3)
