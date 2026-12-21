# Allocator regression test

Build the library with `make release/lib/libagon.a` at the repository root.
With the checkout's release/bin first on PATH, run `make` here and run
`bin/malloctest.bin` under MOS. Success prints `MALLOC PASS`. A failure
prints the first failing line in src/main.c.

The test assumes an initially empty heap with at least 70,003 bytes free.
It checks exact-fit and repeated 16 KiB exhaustion, overflow, zeroing over
64 KiB, minimum block size, high-end splitting, coalescing, heap trimming,
in-place and moving realloc, failed growth, byte and wide calloc products, cached misses, and 3,000 deterministic mixed
operations with payload checks. Builtins are disabled to exercise libc.

Allocated blocks have a three-byte total size and at least three payload
bytes. Free blocks use those first three payload bytes for the next link.
Zero-size requests use the minimum block, including realloc(p, 0).
The allocator assumes valid pointers and single-threaded access.

The linker reserves 4 KiB below an in-RAM stack top by default. Override
with the linker's `--defsym=STACK_RESERVE=...` before the linker script
for programs with different stack needs. There is no runtime stack guard.
