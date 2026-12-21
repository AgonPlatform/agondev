#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

extern char __heaptop;
extern volatile unsigned int _sbrkbase;
#define TOP ((uintptr_t)&__heaptop)
#define CHECK(x) do { if (!(x)) return __LINE__; } while (0)
typedef unsigned char byte;

static int filled(const byte *p, size_t n, byte value) {
    while (n--) if (*p++ != value) return 0;
    return 1;
}

static int boundaries(void) {
    uintptr_t base = _sbrkbase;
    free(NULL);
    CHECK(!malloc(SIZE_MAX));
    CHECK(!calloc(65537UL, 256));
    CHECK(!calloc(4096, 4096));
    byte *p = calloc(0, 100);
    CHECK(p);
    free(p);
    p = malloc(1);
    CHECK(p && _sbrkbase == base + 6);
    free(p);
    size_t n = TOP - base - 3;
    p = malloc(n);
    CHECK(p && _sbrkbase == TOP);
    p[0] = 11;
    p[n-1] = 22;
    CHECK(!malloc(1));
    CHECK(!realloc(p, n+1));
    CHECK(!realloc(p, SIZE_MAX));
    CHECK(p[0] == 11 && p[n-1] == 22);
    free(p);
    CHECK(_sbrkbase == base);
    return 0;
}

static int exhaust(void) {
    static byte *blocks[1024];       // covers the full 24-bit address space
    uintptr_t base = _sbrkbase;
    unsigned count = 0;
    byte *p;
    while ((p = malloc(16384)) != NULL) {
        CHECK(count < 1024);
        blocks[count++] = p;
        p[0] = 17;
        p[16383] = 33;
    }
    CHECK(count == (TOP - base) / 16387);
    while (count) {
        p = blocks[--count];
        CHECK(p[0] == 17 && p[16383] == 33);
        free(p);
    }
    CHECK(_sbrkbase == base);
    return 0;
}

static int reuse(void) {
    uintptr_t base = _sbrkbase;
    byte *a = malloc(32), *b = malloc(32), *c = malloc(32), *guard = malloc(8);
    CHECK(a && b && c && guard);
    uintptr_t first = (uintptr_t)a, high = _sbrkbase;
    memset(guard, 77, 8);
    free(a);
    free(c);
    free(b);                         // merge both neighbours
    a = malloc(16);
    CHECK((uintptr_t)a == first + 86);
    b = malloc(83);
    CHECK((uintptr_t)b == first && _sbrkbase == high);
    free(b);
    free(a);
    free(guard);
    CHECK(_sbrkbase == base);
    a = malloc(70000UL);
    CHECK(a);
    memset(a, 123, 70000UL);
    free(a);
    a = calloc(350, 200);
    CHECK(a && filled(a, 70000UL, 0));
    free(a);
    CHECK(_sbrkbase == base);
    return 0;
}

static int resize(void) {
    uintptr_t base = _sbrkbase;
    byte *p = realloc(NULL, 16);
    CHECK(p);
    memset(p, 42, 16);
    uintptr_t old = (uintptr_t)p;
    p = realloc(p, 64);
    CHECK((uintptr_t)p == old && filled(p, 16, 42));
    p = realloc(p, 16);
    CHECK((uintptr_t)p == old && _sbrkbase == base + 19);
    byte *q = malloc(80), *guard = malloc(20);
    CHECK(q && guard);
    memset(guard, 99, 20);
    free(q);
    p = realloc(p, 48);
    CHECK((uintptr_t)p == old && filled(p, 16, 42));
    p = realloc(p, 256);
    CHECK(p && (uintptr_t)p != old && filled(p, 16, 42));
    CHECK(filled(guard, 20, 99));
    p = realloc(p, 0);
    CHECK(p);
    free(p);
    free(guard);
    CHECK(_sbrkbase == base);
    return 0;
}

static int shortcuts(void) {
    uintptr_t base = _sbrkbase;
    static const size_t factors[][2] = {
        {255,255}, {256,255}, {1,65537UL}, {65537UL,1},
        {0,SIZE_MAX}, {SIZE_MAX,0}
    };
    for (unsigned i = 0; i < sizeof factors / sizeof factors[0]; i++) {
        size_t a = factors[i][0], b = factors[i][1], n = a*b;
        byte *p = calloc(a,b);
        CHECK(p && _sbrkbase == base + (n ? n+3 : 6));
        CHECK(filled(p,n,0));
        free(p);
    }

    // A cached miss must not hide smaller fits or a newly merged block.
    byte *a = malloc(16), *b = malloc(16), *guard = malloc(8);
    CHECK(a && b && guard);
    uintptr_t first = (uintptr_t)a;
    free(a);
    byte *x = malloc(32), *y = malloc(32);
    CHECK(x && y);
    a = malloc(16);
    CHECK((uintptr_t)a == first);
    free(a);
    free(b);
    b = malloc(32);
    CHECK((uintptr_t)b == first);
    free(b);
    free(guard);
    free(x);
    free(y);
    CHECK(_sbrkbase == base);
    return 0;
}

static int stress(void) {
    static byte *slots[32];
    static size_t lengths[32];
    uintptr_t base = _sbrkbase;
    unsigned seed = 123;
    for (unsigned step = 0; step < 3000; ++step) {
        seed = seed * 25173u + 13849u;
        unsigned i = (seed >> 8) & 31;
        byte *p = slots[i];
        size_t n = 1 + (seed & 511);
        if (p) CHECK(filled(p, lengths[i], i+1));
        if (p && (seed & 1)) {
            free(p);
            slots[i] = NULL;
            continue;
        }
        int existing = p != NULL;
        byte *q = p ? realloc(p, n) : malloc(n);
        CHECK(q);
        if (existing) CHECK(filled(q, n < lengths[i] ? n : lengths[i], i+1));
        memset(q, i+1, n);
        slots[i] = q;
        lengths[i] = n;
    }
    for (unsigned i = 0; i < 32; ++i) {
        if (slots[i]) CHECK(filled(slots[i], lengths[i], i+1));
        free(slots[i]);
    }
    CHECK(_sbrkbase == base);
    return 0;
}

int main(void) {
    int line = boundaries();
    if (!line) line = exhaust();
    if (!line) line = reuse();
    if (!line) line = resize();
    if (!line) line = shortcuts();
    if (!line) line = stress();
    if (line) printf("FAIL at main.c line %d\n", line);
    else puts("MALLOC PASS");
    return line != 0;
}
