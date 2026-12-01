/* lower_sums.c -- exact r2 histogram + fixed-point trial-function sums (low-memory path).
 *
 * Enumerates one representative per lattice orbit (triangle 0<=b<=a<=R, weights
 * a>b>0 -> 8, a==b>0 -> 4, b==0 -> 4), builds the exact r2(m) histogram in
 * memory, checks the disk point count, then accumulates
 *   S0 = sum r2(m) q / (m(q+pm))
 *   S1 = sum r2(m) q^2 / (m(q+pm)^2)
 *   S2 = sum r2(m) q^2 / (q+pm)^2
 * with every term floored in fixed point 10^-digits (digits <= 22 keeps the
 * u128 numerator inside range for m <= 2.56e8, r2 <= ~3300).
 *
 * usage: lower_sums R p q [digits]
 * stdout: "n s0 s1 s2 COUNT_OK|COUNT_MISMATCH" (n = number of m with r2>0)
 * exit 0 iff COUNT_OK.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>

typedef unsigned __int128 u128;

static void print_u128(u128 v) {
    char buf[64];
    int i = 0;
    if (v == 0) { putchar('0'); return; }
    while (v) { buf[i++] = (char)('0' + (int)(v % 10)); v /= 10; }
    while (i--) putchar(buf[i]);
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: %s R p q [digits]\n", argv[0]); return 2; }
    long R = atol(argv[1]);
    long long p = atoll(argv[2]);
    long long q = atoll(argv[3]);
    int digits = argc > 4 ? atoi(argv[4]) : 22;
    u128 D = 1;
    for (int i = 0; i < digits; i++) D *= 10;

    long M = R * R;
    uint16_t *h = calloc((size_t)M + 1, sizeof(uint16_t));
    if (!h) { fprintf(stderr, "OOM\n"); return 3; }

    for (long a = 0; a <= R; a++) {
        long rem = M - a * a;
        long bmax = (long)floor(sqrt((double)rem));
        if (bmax > a) bmax = a;
        while (bmax * bmax > rem) bmax--;
        while (bmax + 1 <= a && (bmax + 1) * (bmax + 1) <= rem) bmax++;
        for (long b = 0; b <= bmax; b++) {
            long m = a * a + b * b;
            if (m == 0) continue;
            unsigned w = (b == 0 || a == b) ? 4 : 8;
            h[m] = (uint16_t)(h[m] + w);
        }
    }

    unsigned long long total = 0, check = 0;
    for (long x = 1; x <= R; x++) {
        long y = (long)floor(sqrt((double)(M - x * x)));
        while (y * y > M - x * x) y--;
        while ((y + 1) * (y + 1) <= M - x * x) y++;
        check += 2 * (2 * y + 1);
    }
    check += 2 * R;

    u128 s0 = 0, s1 = 0, s2 = 0;
    long n = 0;
    for (long m = 1; m <= M; m++) {
        unsigned r2 = h[m];
        if (!r2) continue;
        total += r2; n++;
        u128 qm = (u128)q + (u128)p * (u128)m;
        u128 q2D = (u128)q * (u128)q * D;
        s0 += ((u128)r2 * (u128)q * D) / ((u128)m * qm);
        s1 += ((u128)r2 * q2D) / ((u128)m * qm * qm);
        s2 += ((u128)r2 * q2D) / (qm * qm);
    }
    free(h);

    int ok = (total == check);
    printf("%ld ", n);
    print_u128(s0); putchar(' ');
    print_u128(s1); putchar(' ');
    print_u128(s2); putchar(' ');
    printf("%s\n", ok ? "COUNT_OK" : "COUNT_MISMATCH");
    return ok ? 0 : 4;
}
