"""Measure standalone arithmetic and mixed math for each floating-point type."""
from mathcheck import FUNCTIONS, BINARY, Path, build, execute, tempfile
import statistics
import csv
import sys
import argparse

OPERATORS = {"add": "+", "sub": "-", "mul": "*", "div": "/"}


def measure(kind,group):
    suffix={'float':'f','double':'','long double':'l'}[kind]
    if group=='mixed':
        expressions=[n+suffix+('(a,b)' if n in BINARY else '(a)') for n in FUNCTIONS]
        count=8
    elif group in OPERATORS:
        expressions=['a'+OPERATORS[group]+'b']
        count=1000
    elif group=='arithmetic':
        expressions=['a+b','a-b','a*b','a/b']
        count=500
    else:
        expressions=[group+suffix+'(a)']
        count=100
    body=''.join('sink='+expr+';' for expr in expressions)
    code=f'''#include <math.h>
#include <stdio.h>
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
    parser.add_argument('--profile', action='store_true', help='time each arithmetic operator separately')
    profile=parser.parse_args().profile
    writer=csv.writer(sys.stdout)
    writer.writerow(['type','workload','iterations','linked_bytes','median_ms','min_ms','max_ms'])
    groups=OPERATORS if profile else ('arithmetic','sqrt','mixed')
    kinds=('float','double') if profile else ('float','double','long double')
    for group in groups:
        for kind in kinds:
            writer.writerow(measure(kind,group))
            sys.stdout.flush()
