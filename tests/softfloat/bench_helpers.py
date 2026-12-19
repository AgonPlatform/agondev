"""Profile isolated helpers and the same workloads as compare.py."""
import argparse
from compare import ROOT, FUNCTIONS, benchmark

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--binary32',action='store_true',help='profile binary32 kernels with five timed samples')
args=parser.parse_args()
if args.binary32:
    for op in ('add','sub','mul','div','compare','arithmetic','sqrt','mixed'):
        count={'arithmetic':1500,'mixed':12,'sqrt':400,'compare':30000}.get(op,3000)
        print(op,count,*benchmark(ROOT,op,count,5),flush=True)
    raise SystemExit(0)

for op in ["add","sub","mul","div","compare","toint","fromint","arithmetic",*FUNCTIONS,"mixed"]:
    count = 1500 if op in ("add","sub","mul","div","compare","toint","fromint") else 500 if op=="arithmetic" else 10 if op=="mixed" else 100
    print(op,count,*benchmark(ROOT,op,count,3),flush=True)
