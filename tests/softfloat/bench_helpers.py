"""Profile isolated helpers and the same workloads as compare.py."""
from compare import ROOT, FUNCTIONS, benchmark

for op in ["add","sub","mul","div","compare","toint","fromint","arithmetic",*FUNCTIONS,"mixed"]:
    count = 1500 if op in ("add","sub","mul","div","compare","toint","fromint") else 500 if op=="arithmetic" else 10 if op=="mixed" else 100
    print(op,count,*benchmark(ROOT,op,count,3),flush=True)
