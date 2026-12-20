# Agondev C and C++ data types

Agondev targets the eZ80 in ADL mode. **An `int` and a pointer each occupy 3 bytes.** A byte is 8 bits, and multibyte values use little-endian byte order. The lengths below are the sizes of individual objects. Structures can include padding.

## Integers

Include `<stdint.h>` for the fixed-width names. The 24-bit and 48-bit names are Agondev extensions. Plain `char` is signed by default and is a distinct type from `signed char`.

| Type | Length | Fixed-width name | Minimum | Maximum |
|---|---:|---|---:|---:|
| `bool` (C++), `_Bool` (C) | 1 byte (8 bits) | — | 0 | 1 |
| `char`, `signed char` | 1 byte (8 bits) | `int8_t` for `signed char` | −128 | 127 |
| `unsigned char` | 1 byte (8 bits) | `uint8_t` | 0 | 255 |
| `short` | 2 bytes (16 bits) | `int16_t` | −32,768 | 32,767 |
| `unsigned short` | 2 bytes (16 bits) | `uint16_t` | 0 | 65,535 |
| **`int`** | **3 bytes (24 bits)** | `int24_t` | −8,388,608 | 8,388,607 |
| `unsigned int` | 3 bytes (24 bits) | `uint24_t` | 0 | 16,777,215 |
| `long` | 4 bytes (32 bits) | `int32_t` | −2,147,483,648 | 2,147,483,647 |
| `unsigned long` | 4 bytes (32 bits) | `uint32_t` | 0 | 4,294,967,295 |
| `__int48` | 6 bytes (48 bits) | `int48_t` | −140,737,488,355,328 | 140,737,488,355,327 |
| `unsigned __int48` | 6 bytes (48 bits) | `uint48_t` | 0 | 281,474,976,710,655 |
| `long long` | 8 bytes (64 bits) | `int64_t` | −9,223,372,036,854,775,808 | 9,223,372,036,854,775,807 |
| `unsigned long long` | 8 bytes (64 bits) | `uint64_t` | 0 | 18,446,744,073,709,551,615 |

In C, include `<stdbool.h>` to use `bool`. Use `<limits.h>` for limits such as `INT_MAX` and `<stdint.h>` for limits such as `UINT32_MAX`.

**Widen before arithmetic.** Two `uint16_t` operands promote to signed 24-bit `int`. Their product can overflow before assignment to a 32-bit variable. Cast one operand first, as in `uint32_t area = (uint32_t)width * height;`. For a 32-bit bit mask, use `1UL << 24` because `1 << 24` shifts by the full width of `int`.

## Floating point

| Type | Length | IEEE 754 format | Significand bits | Decimal digits guaranteed | Smallest positive normal | Largest finite value | C example |
|---|---:|---|---:|---:|---:|---:|---|
| `float` | 4 bytes (32 bits) | binary32 | 24 | 6 | ≈ 1.17549 × 10⁻³⁸ | ≈ 3.40282 × 10³⁸ | `sinf(0.5f)` |
| `double` | 8 bytes (64 bits) | binary64 | 53 | 15 | ≈ 2.22507 × 10⁻³⁰⁸ | ≈ 1.79769 × 10³⁰⁸ | `sin(0.5)` |
| `long double` | 8 bytes (64 bits) | binary64 | 53 | 15 | ≈ 2.22507 × 10⁻³⁰⁸ | ≈ 1.79769 × 10³⁰⁸ | `sinl(0.5L)` |

- Agondev uses software floating point. For single-precision calculations in C, use `f`-suffixed literals and functions such as `sqrtf` from `<math.h>`. An unsuffixed floating-point literal has type `double`.
- `long double` has the same precision as `double`. Subnormal values extend below the normal minima shown above. See `<float.h>` for the implementation limits.
- For a binary-to-decimal-to-binary round trip, print 9 significant digits for `float` and 17 for either binary64 type. With `printf`, use `%.9g`, `%.17g` and `%.17Lg` respectively. Variadic calls promote `float` to `double`.
- With `scanf`, use `%f` for `float *`, `%lf` for `double *` and `%Lf` for `long double *`.

## Pointers and common typedefs

| Type | Length | Representation | Typical use |
|---|---:|---|---|
| `void *` | 3 bytes (24 bits) | Object pointer | Generic memory address |
| `size_t` | 3 bytes (24 bits) | `unsigned int` | Object sizes and the result of `sizeof` |
| `ptrdiff_t` | 3 bytes (24 bits) | `int` | Difference between pointers into the same array |
| `intptr_t`, `uintptr_t` | 3 bytes (24 bits) | `int`, `unsigned int` | Round-trip conversion of a `void *` through an integer |
| `intmax_t`, `uintmax_t` | 8 bytes (64 bits) | `long long`, `unsigned long long` | Widest standard integer values |
| `wchar_t` | 2 bytes (16 bits) | Signed 16-bit value | Wide characters |

Include `<stddef.h>` for `size_t`, `ptrdiff_t` and C's `wchar_t`. The pointer-sized and maximum-width integer types come from `<stdint.h>`.
