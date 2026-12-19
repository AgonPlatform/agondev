# Binary32 migration plan

1. Build with the checkout's release/bin first in PATH. Run python3 tests/softfloat/run.py with agon-cli-emulator on PATH or EM pointing at its distribution. Keep the firmware alongside the executable. Record legacy failures before replacing helpers.
2. Keep the current register ABI. Test arithmetic and conversions against exact bit patterns, including ties and gradual underflow. Check the archive for unresolved dependencies.
3. Replace square root, fused multiply-add and IEEE remainder. Rebuild and rerun the same tests. Exercise existing float, fdiv and printf clients.
4. Audit comparisons separately. Only investigate LLVM lowering changes if the existing flags cannot express unordered comparisons.

## Running the regression suite

From the repository root, build with make -j8 release/lib/libagon.a and run
EM=/path/to/fab-agon-emulator python3 tests/softfloat/run.py.
Python 3 generates 128 deterministic pairs (512 arithmetic comparisons)
using host binary64 rounded to binary32. These are regression samples,
not an exhaustive rounding oracle. The runner also requires 44 fixed checks
and both completion markers. MOS overrides the default firmware path.
The ordinary test Makefile builds only the fixed checks without generated inputs.

## Scope and next steps

The original 18 checks failed on tiny addition, negative zero multiplication,
division by negative zero, UINT32_MAX conversion, zero comparison and fused
cancellation. Keep these cases when adding more vectors.
The compiler uses sign and zero flags from __fcmp. Unordered operands cannot
be distinguished from ordered greater-than by all existing branches. Before
changing LLVM, add a predicate matrix for NaNs and inspect each branch.
The current adapter returns positive for unordered. Do not assume IEEE
semantics for all NaN comparisons. Compiler folding can also bypass fenv.
For binary64 runtime, C++ and I/O coverage, see [the precision suite](../precision/README.md).

## Elementary function accuracy and timing

Set EM to the directory containing agon-cli-emulator and firmware, then run
`python3 tests/softfloat/compare.py` from the repository root. This checks 15
float functions against Python math evaluated on binary32 inputs and rounded
back to binary32. The 1,122 cases include large argument reduction, poles,
signed zeros, subnormals, infinities and NaNs. A sign mismatch (including
zero), a wrong infinity or NaN class, or an error above three ULP fails the
run. NaN payloads are ignored. Host math is a regression reference, not a
correct-rounding proof.

To compare against the original build without changing this checkout, run
the following with a clean temporary directory and the same release tools.

```sh
baseline=$(mktemp -d)
git archive 8bb149f Makefile src release/include release/config | tar -xf - -C "$baseline"
cp -R release/bin "$baseline/release/"
make -C "$baseline" -j8 release/lib/libagon.a
make -j8 release/lib/libagon.a
python3 tests/softfloat/compare.py --baseline "$baseline"
```

The two 720-case runs use identical finite inputs. Extended cases run only
on the candidate. The benchmark links separate MOS programs for each
function, basic arithmetic and a combined workload. Each program uses
volatile inputs 0.6875 and 1.125 and writes a volatile result. The host
timestamps output markers in unlimited CPU mode. One warm-up is excluded.
Sizes include startup and marker code. Host scheduling, output buffering
and the selected inputs affect these measurements. Use hardware for cycle
or real-time budgets. The original atan2 returns pi/2 on these inputs,
making its unusually short time misleading.

## Profiling and differential testing

Use a separate copy of the pre-optimization release tree for reference.
The directory passed to differential.py must contain release/bin,
release/config, release/include and release/lib/libagon.a with fenv support.
Set EM as above. Run these commands from the optimized repository root.

    python3 tests/softfloat/bench_helpers.py
    python3 tests/softfloat/differential.py /path/to/reference
    python3 tests/softfloat/compare.py --baseline /path/to/reference

bench_helpers.py prints the operation, repetitions, linked program bytes,
median, minimum and maximum milliseconds for three samples after warm-up.
It uses smaller batches than compare.py to make per-edit reruns practical.
Compare only rows with identical repetition counts. Short timings can be
sensitive to host scheduling. differential.py requires identical result
bits and exception flags, including NaNs, for the sampled inputs.

Use `python3 tests/softfloat/bench_helpers.py --binary32` for the focused
profile of arithmetic, comparison, sqrtf and mixed math. It uses five timed
samples and a longer comparison loop to reduce timing noise. The differential
suite includes 9,196 sqrtf results and flags across four rounding modes,
with inputs from every finite exponent and selected special values.
