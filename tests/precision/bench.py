"""Measure standalone arithmetic and mixed math for each floating-point type."""
from mathcheck import FUNCTIONS, BINARY, Path, build, execute, tempfile
import statistics
import csv
import sys
import argparse

OPERATORS = {"add": "+", "sub": "-", "mul": "*", "div": "/"}


def measure(kind,group,binary64=False):
    suffix={'float':'f','double':'','long double':'l'}[kind]
    if group=='compare':
        expressions=['a<b']
        count=10000
    elif group=='mixed':
        expressions=[n+suffix+('(a,b)' if n in BINARY else '(a)') for n in FUNCTIONS]
        count=8
    elif group in OPERATORS:
        expressions=['a'+OPERATORS[group]+'b']
        count=2000 if binary64 else 1000
    elif group=='arithmetic':
        expressions=['a+b','a-b','a*b','a/b']
        count=500
    else:
        expressions=[group+suffix+'(a)']
        count=300 if binary64 else 100
    body=''.join('sink='+expr+';' for expr in expressions)
    if group=='compare':
        body='flag=a<b;'
    code=f'''#include <math.h>
#include <stdio.h>
static volatile int flag;
static volatile {kind} a=0.6875,b=1.125,sink;
int main(void) {{
    puts("@START");
    for(int j=0;j<6;++j) {{
        for(int i=0;i<{count};++i) {{
            {body}
        }}
        puts("@TICK");
    }}
    puts("DONE");
    return 0;
}}'''
    with tempfile.TemporaryDirectory() as tmp:
        card=Path(tmp)
        size=build(card,code)
        marks=list(execute(card,180))
    if [m for t,m in marks]!=['START']+['TICK']*6:
        raise RuntimeError(marks)
    times=[(y[0]-x[0])*1000 for x,y in zip(marks[1:],marks[2:])]
    if min(times)<=0:
        raise RuntimeError('Buffered output')
    return [kind,group,count,size,*[round(x,3) for x in
            (statistics.median(times),min(times),max(times))]]


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--binary64',action='store_true',help='profile double operators, comparison, sqrt and mixed math')
    mode.add_argument('--profile', action='store_true', help='time each arithmetic operator separately')
    args=parser.parse_args()
    profile=args.profile
    writer=csv.writer(sys.stdout)
    writer.writerow(['type','workload','iterations','linked_bytes','median_ms','min_ms','max_ms'])
    groups=OPERATORS if profile else ('arithmetic','sqrt','mixed')
    kinds=('float','double') if profile else ('float','double','long double')
    if args.binary64:
        groups=(*OPERATORS,'compare','arithmetic','sqrt','mixed')
        kinds=('double',)
    for group in groups:
        for kind in kinds:
            writer.writerow(measure(kind,group,args.binary64))
            sys.stdout.flush()
