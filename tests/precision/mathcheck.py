"""Generate host reference cases, run a MOS program and compare ULP errors."""
import math
import os
from pathlib import Path
import random
import struct
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'softfloat'))
from compare import ROOT, execute, FUNCTIONS, BINARY, cases


def build(card,code,cpp=False):
    (card/'src').mkdir()
    (card/('src/main.cpp' if cpp else 'src/main.c')).write_text(code)
    (card/'Makefile').write_text((HERE/'Makefile').read_text())
    env=dict(os.environ,PATH=str(ROOT/'release/bin')+os.pathsep+os.environ['PATH'])
    subprocess.run(['make','-s'],cwd=card,env=env,check=True,stdout=subprocess.DEVNULL)
    (card/'bin/autoexec.txt').write_text('test\n')
    return (card/'bin/test.bin').stat().st_size


def raw(x):
    return struct.unpack('>Q',struct.pack('>d',x))[0]


def check(kind,count):
    rng=random.Random(911)
    word='unsigned long long' if kind!='float' else 'unsigned long'
    suffix={'float':'f','double':'','long double':'l'}[kind]
    code=f'''#include <math.h>
#include <stdio.h>
typedef union {{ {kind} f; {word} u; }} Bits;
static volatile {kind} a,b;
static void emit({kind} v) {{
    {word} w = (Bits){{.f=v}}.u;
    putchar('@');
    for (int i=sizeof(w)*8-4;i>=0;i-=4) putchar("0123456789abcdef"[(w>>i)&15]);
    putchar(10);
}}
int main(void) {{
'''
    expect=[]
    for name in FUNCTIONS+['sqrt','remainder']:
        binary=name in BINARY or name=='remainder'
        if kind=='float' and name in FUNCTIONS:
            rows=list(cases(name,False))[:count]
        else:
            lo,hi={'acos':(-1,1),'asin':(-1,1),'pow':(.1,5),'tan':(-1.5,1.5),'sqrt':(.01,100),'log':(.01,50),'log10':(.01,50)}.get(name,(-5,5))
            rows=[]
            for _ in range(count):
                x,y=rng.uniform(lo,hi),rng.uniform(.1,3)
                fmt='>f' if kind=='float' else '>d'
                def val(z):
                    return struct.unpack(fmt,struct.pack(fmt,z))[0]
                z=getattr(math,name)(val(x),val(y)) if binary else getattr(math,name)(val(x))
                rows.append(tuple(int.from_bytes(struct.pack(fmt,v),'big') for v in (x,y,z)))
        table=','.join('{%#xULL,%#xULL}'%(x,y) for x,y,z in rows)
        expect.extend((name,x,y,z) for x,y,z in rows)
        args='a,b' if binary else 'a'
        code+=f'''{{ static const {word} t[][2]={{{table}}};
        for(int i=0;i<{len(rows)};i++) {{
            a=(Bits){{.u=t[i][0]}}.f; b=(Bits){{.u=t[i][1]}}.f;
            emit({name}{suffix}({args}));
        }} }}
'''
    code+='puts("DONE"); return 0;}'
    with tempfile.TemporaryDirectory() as tmp:
        card=Path(tmp)
        size=build(card,code)
        got=[int(s,16) for _,s in execute(card,180)]
    assert len(got)==len(expect),(len(got),len(expect))
    worst={}
    for (name,x,y,z),g in zip(expect,got):
        delta=abs(z-g)
        if delta>3 and worst.get(name,0)<=3:
            print(name,hex(x),hex(y),hex(z),hex(g))
        worst[name]=max(delta,worst.get(name,0))
    print(kind,size,len(got),worst,flush=True)
    return max(worst.values())


if __name__=='__main__':
    errors=[check(k,12) for k in ('float','double','long double')]
    raise SystemExit(max(errors)>3)
