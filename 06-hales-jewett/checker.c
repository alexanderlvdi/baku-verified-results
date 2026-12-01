/*
 * checker.c -- exact Hales-Jewett lower-bound checker for r = 2 (and general r).
 *
 * Faithful C port of the frozen Python checker (code/checker.py, sha256
 * f707926f...94624) used for the HJ(t,2) Rabung difference-set certificates:
 *
 *   certificate (r, p, g, S) with p prime, g a primitive root mod p, and
 *   S a subset of Z_p, |S| = t, of mixed parity, such that for every y in Z_p
 *   the set of colours  ind_g(y+s) mod r  (s in S, y+s != 0)  has size >= 2.
 *   Then HJ(t, r) >= p + 1   (Proposition 3 of arXiv:2611.22205).
 *
 * This is the same accept/reject logic and the same PASS/FAIL strings as the
 * frozen checker.  It is a line-by-line port of code/checker_c.c, itself a
 * faithful port of checker.py; the ind[] table is int32 (4p bytes) instead of
 * a Python dict.
 *
 * build:  gcc -O3 -o checker checker.c
 * usage:  ./checker r p g s1,s2,...
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int isprime(long n) {
    if (n < 2) return 0;
    for (long i = 2; i * i <= n; i++)
        if (n % i == 0) return 0;
    return 1;
}

int main(int argc, char **argv) {
    if (argc < 5) {
        fprintf(stderr, "usage: %s r p g s1,s2,...\n", argv[0]);
        return 2;
    }
    long r = atol(argv[1]);
    long p = atol(argv[2]);
    long g = atol(argv[3]);

    long S[64];
    int t = 0;
    {
        char *buf = strdup(argv[4]);
        char *save = NULL;
        for (char *tok = strtok_r(buf, ",", &save); tok && t < 64;
             tok = strtok_r(NULL, ",", &save))
            S[t++] = atol(tok);
        free(buf);
    }

    if (!isprime(p) || (p - 1) % r) {
        printf("FAIL prime/r\n");
        return 0;
    }

    /* primitive root: first e with g^e == 1 must be p-1 */
    {
        long x = 1;
        int bad = 0;
        for (long e = 1; e < p; e++) {
            x = x * g % p;
            if (x == 1) {
                if (e != p - 1) bad = 1;
                break;
            }
        }
        if (bad) {
            printf("FAIL g not primitive\n");
            return 0;
        }
    }

    /* ind[x] = e with g^e = x  (int32, 4p bytes) */
    int32_t *ind = malloc(sizeof(int32_t) * (size_t)p);
    if (!ind) {
        fprintf(stderr, "OOM ind\n");
        return 3;
    }
    {
        long x = 1;
        for (long e = 0; e < p - 1; e++) {
            ind[x] = (int32_t)e;
            x = x * g % p;
        }
    }

    long SS[64];
    for (int i = 0; i < t; i++) {
        long v = S[i] % p;
        if (v < 0) v += p;
        SS[i] = v;
    }

    /* distinct */
    for (int i = 0; i < t; i++)
        for (int j = i + 1; j < t; j++)
            if (SS[i] == SS[j]) {
                printf("FAIL distinct\n");
                return 0;
            }

    /* parity: both residues mod 2 must occur */
    {
        int e0 = 0, e1 = 0;
        for (int i = 0; i < t; i++) {
            if (SS[i] % 2) e1 = 1;
            else e0 = 1;
        }
        if (!(e0 && e1)) {
            printf("FAIL parity\n");
            return 0;
        }
    }

    /* (R): every translate y+S must hit at least two colours */
    unsigned char *seen = malloc((size_t)r);
    if (!seen) {
        fprintf(stderr, "OOM seen\n");
        return 3;
    }
    for (long y = 0; y < p; y++) {
        memset(seen, 0, (size_t)r);
        long nc = 0;
        for (int i = 0; i < t; i++) {
            long v = y + SS[i];
            if (v >= p) v -= p;
            if (v == 0) continue;
            long c = ind[v] % r;
            if (!seen[c]) {
                seen[c] = 1;
                nc++;
            }
        }
        if (nc < 2) {
            printf("FAIL (R) at y=%ld\n", y);
            return 0;
        }
    }

    printf("PASS HJ(t=%d,r=%ld)>=%ld\n", t, r, p + 1);
    return 0;
}
