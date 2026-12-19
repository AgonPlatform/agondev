# Agondev floating-point types

Run `make` in the toolchain root to build the release, or `make libraries`
for just `libagon.a`. Run `make` in a project to build into `bin/`.
The bundled compiler reads `ez80-none-elf-clang.cfg` beside its executable.
Keep the two files together in custom installations.

C and C++ use binary32 for `float` and binary64 for both `double` and
`long double`. Rebuild all project libraries and check assembly interfaces
that pass or return doubles. The linker cannot detect all ABI mismatches.
Use `1.0f` and `sinf` for single precision in C. Variadic calls promote
float to double. With scanf, use float *, double * and long double * for
%f, %lf and %Lf respectively.

## Reproducing the tests

Set EM to the directory containing agon-cli-emulator and firmware. MOS
can override the firmware path. From the repository root run

```sh
python3 -B tests/precision/run.py
python3 -B tests/precision/bench.py > precision.csv
python3 -B tests/precision/bench.py --profile > operators.csv
python3 -B tests/precision/bench.py --binary64 > binary64.csv
python3 -B tests/softfloat/run.py
python3 -B tests/softfloat/compare.py
```

The Python driver uses temporary SD cards and builds fresh executables.
It checks C and C++ calls, float promotion, 64-bit arithmetic,
integer conversions, rounding modes, classification, special values,
formatted output, scanning and parsing. The 561 deterministic finite pairs
give 2,244 arithmetic checks per build against host binary64. Twelve samples
also round-trip through decimal text. The math sweep covers 17 functions
with 32 cases each for each of the three types. A
difference above three ULP fails the sweep. Host math supplies a sampled
reference and is not an exhaustive correctness proof. Building the C
program directly runs only the fixed probes.

The benchmark records linked MOS executable bytes and host milliseconds
between output markers in unlimited CPU mode. It discards one warm-up,
then reports five-sample medians and ranges. Inputs are volatile 0.6875
and 1.125. Arithmetic executes add, subtract, multiply and divide. Mixed
executes each of the 15 elementary functions from tests/softfloat/compare.py.
These measurements depend on the host and input path.

## Limits

The existing comparison flags do not fully represent unordered NaN
predicates. Compiler folding can bypass the runtime rounding environment.
The formatter handles up to 36 fractional or significant digits and
uses a 352-byte conversion buffer plus up to 770 bytes of decimal scratch
space. Binary64 parsing uses two 480-byte integer buffers. Allow for
additional call frames on small stacks. Decimal I/O rounds to nearest,
ties to even, independent of fesetround. Legacy strtof retains its earlier conversion algorithm. Math exception
flags and errno behavior are not certified for all library functions.

## Binary64 regression testing

Save the reference build's entire release directory under a separate
directory before rebuilding. Run
`python3 -B tests/precision/differential.py /path/to/reference` with that
parent directory. Both builds must use the same binary64 ABI. The test
compares raw results and exception flags for four rounding modes, including
special values, arithmetic, comparisons and square roots. The second sweep
tests four significands at every finite exponent.

The `--binary64` benchmark uses 2,000 iterations per arithmetic operator,
10,000 comparisons, 500 arithmetic groups, 300 square roots and eight
mixed math groups per sample. Times include loop and volatile access costs.
