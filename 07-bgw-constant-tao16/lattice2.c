/* lattice2.c — exact r2(m) histogram over 0 < |k| <= R (CORRECTED).
 *
 * Lattice fix: lattice.c enumerated the quarter disk 0<=a<=R,
 * 0<=b<=sqrt(R^2-a^2) and gave axis points (a,0) and (0,a) weight 4 each, so
 * every axis orbit was counted twice (r2(1)=8 instead of 4) and every generic
 * orbit twice as well ((a,b) and (b,a) both enumerated, weight 8 each), while
 * diagonal orbits (a,a) were counted once (correct).  The result was a mixture,
 * not a uniform factor 2 (lat_4000.txt: "1 8", "2 4", "5 ..."), i.e. unusable.
 * Fix (same as the lead's fix in checker_lower.lattice_sums): enumerate the
 * triangle 0<=b<=a<=R, one representative per orbit, weights
 *      a>b>0 -> 8 ; a==b>0 -> 4 ; b==0, a>0 -> 4.
 * Memory: uint16 per m (max r2(m) <= ~3300 for m <= 2.6e8), so (R^2+1)*2 bytes:
 * R=8000 -> 128 MB, R=16000 -> 512 MB (fits the remote 1050M fence).
 *
 * Output: stdout, one "m r2(m)" line per m with r2(m)>0, ascending; stderr a
 * one-line summary "# points <n> m_max <M> R <R> checksum <S1int>".
 * The checksum is sum_{m} r2(m) (closed-disk point count) and must equal
 *   2*sum_{x=1..R}(2*isqrt(R^2-x^2)+1) + 2R
 * which the program computes and compares independently.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>

int main(int argc, char **argv) {
    if (argc != 2) { fprintf(stderr, "usage: %s R\n", argv[0]); return 2; }
    long R = atol(argv[1]);
    long M = R * R;
    uint16_t *h = calloc((size_t)M + 1, sizeof(uint16_t));
    if (!h) { fprintf(stderr, "alloc failed for R=%ld (%ld MB)\n", R,
                        (long)((M + 1) * 2 / 1000000)); return 3; }

    for (long a = 0; a <= R; a++) {
        long rem = M - a * a;
        long bmax = (long)floor(sqrt((double)rem));
        if (bmax > a) bmax = a;                 /* triangle only */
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
    long mmax = 0;
    for (long m = 1; m <= M; m++) if (h[m]) { total += h[m]; mmax = m; }
    /* count of points with 0<|k|<=R (origin excluded):
       2*sum_{x=1..R}(2*isqrt(M-x^2)+1) + (2R+1) - 1 */
    for (long x = 1; x <= R; x++) {
        long y = (long)floor(sqrt((double)(M - x * x)));
        while (y * y > M - x * x) y--;
        while ((y + 1) * (y + 1) <= M - x * x) y++;
        check += 2 * (2 * y + 1);
    }
    check += 2 * R;
    fprintf(stderr, "# points %llu disk %llu m_max %ld R %ld %s\n",
            total, check, mmax, R, total == check ? "COUNT_OK" : "COUNT_MISMATCH");
    for (long m = 1; m <= M; m++) if (h[m]) printf("%ld %u\n", m, (unsigned)h[m]);
    free(h);
    return total == check ? 0 : 4;
}
