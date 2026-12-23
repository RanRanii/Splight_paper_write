/*
 * Fast, exact Splight reduced-round end-to-end Boomerang verification engine (C99).
 * Verifies the official 32-round test vector (0123456789ABCDEF -> 1A6CC67730856F30) on startup.
 *
 * CLI modes:
 *   selftest
 *   run <start_round> <nrounds> <alpha_hex16> <delta_hex16> <mid_u_r> <mid_u_hex16> <mid_l_r> <mid_l_hex16> <n_pairs> <seed_u64>
 *       For each key quartet (ka kb kc kd) on stdin, executes full end-to-end reduced-round
 *       encryption/decryption using the real Splight key schedule and counts:
 *         - total_hits: unrestricted end-to-end boomerang returns (P_c ^ P_d == alpha)
 *         - fixed_mid_hits: returns that also satisfy the fixed middle boundaries
 *           (X_{mid_u}^(a)^X_{mid_u}^(b) == mid_u_diff, X_{mid_u}^(c)^X_{mid_u}^(d) == mid_u_diff,
 *            X_{mid_l}^(a)^X_{mid_l}^(c) == mid_l_diff, X_{mid_l}^(b)^X_{mid_l}^(d) == mid_l_diff).
 *       Prints "<key_index> <total_hits> <fixed_mid_hits> <n_pairs>" per line.
 */
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const uint8_t SBOX[16] = {
    0xA, 0xD, 0xC, 0xF,
    0x9, 0xE, 0x1, 0x0,
    0x7, 0x2, 0x5, 0x4,
    0x3, 0x6, 0xB, 0x8
};

static uint16_t H_HALF_LUT[65536];
static uint16_t S_HALF_LUT[65536];

static void init_luts(void) {
    for (uint32_t v = 0; v < 65536; ++v) {
        uint8_t x0 = (v >> 12) & 0xF;
        uint8_t x1 = (v >> 8) & 0xF;
        uint8_t x2 = (v >> 4) & 0xF;
        uint8_t x3 = v & 0xF;

        uint8_t y0 = SBOX[x0], y1 = SBOX[x1], y2 = SBOX[x2], y3 = SBOX[x3];
        S_HALF_LUT[v] = (uint16_t)((y0 << 12) | (y1 << 8) | (y2 << 4) | y3);

        uint8_t t = y0 ^ y2;
        uint8_t l0 = t ^ y3;
        uint8_t l1 = y0;
        uint8_t l2 = y1 ^ y2;
        uint8_t l3 = t;
        H_HALF_LUT[v] = (uint16_t)((l0 << 12) | (l1 << 8) | (l2 << 4) | l3);
    }
}

static inline uint32_t rotl32(uint32_t x, int bits) {
    return (x << bits) | (x >> (32 - bits));
}

static inline uint32_t rotr32(uint32_t x, int bits) {
    return (x >> bits) | (x << (32 - bits));
}

static inline uint32_t F_round(uint32_t xl, uint32_t rk) {
    uint32_t h = ((uint32_t)H_HALF_LUT[xl >> 16] << 16) | (uint32_t)H_HALF_LUT[xl & 0xFFFFu];
    uint32_t ak = h ^ rk;
    return ((uint32_t)S_HALF_LUT[ak >> 16] << 16) | (uint32_t)S_HALF_LUT[ak & 0xFFFFu];
}

static inline uint32_t key_core(uint32_t k0) {
    uint32_t n3 = SBOX[(k0 >> 16) & 0xFu];
    uint32_t n7 = SBOX[k0 & 0xFu];
    uint32_t y = (k0 & 0xFFF0FFF0u) | (n3 << 16) | n7;
    return rotl32(y, 4);
}

static void key_schedule(const uint32_t mk[4], uint32_t rks[32], int nrounds) {
    uint32_t k0 = mk[0], k1 = mk[1], k2 = mk[2], k3 = mk[3];
    for (int r = 0; r < nrounds; ++r) {
        uint32_t rc = (uint32_t)(r & 0x1F);
        uint32_t nk0 = key_core(k0) ^ k1 ^ rc;
        uint32_t old_k0 = k0;
        k0 = nk0;
        k1 = k2;
        k2 = k3;
        k3 = old_k0;
        rks[r] = k0;
    }
}

static inline void enc_range(uint32_t *l, uint32_t *r, const uint32_t *rks, int start, int nrounds) {
    uint32_t xl = *l, xr = *r;
    for (int i = start; i < start + nrounds; ++i) {
        uint32_t nl = rotl32(F_round(xl, rks[i]) ^ xr, 8);
        xr = xl;
        xl = nl;
    }
    *l = xl;
    *r = xr;
}

static inline void dec_range(uint32_t *l, uint32_t *r, const uint32_t *rks, int start, int nrounds) {
    uint32_t xl = *l, xr = *r;
    for (int i = start + nrounds - 1; i >= start; --i) {
        uint32_t pl = xr;
        uint32_t pr = F_round(pl, rks[i]) ^ rotr32(xl, 8);
        xl = pl;
        xr = pr;
    }
    *l = xl;
    *r = xr;
}

static inline uint64_t splitmix64(uint64_t *state) {
    uint64_t z = (*state += 0x9E3779B97F4A7C15ULL);
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}

static int parse_hex64(const char *s, uint64_t *out) {
    if (strlen(s) != 16) return 0;
    uint64_t v = 0;
    for (int i = 0; i < 16; ++i) {
        char c = s[i];
        uint8_t nib;
        if (c >= '0' && c <= '9') nib = (uint8_t)(c - '0');
        else if (c >= 'a' && c <= 'f') nib = (uint8_t)(c - 'a' + 10);
        else if (c >= 'A' && c <= 'F') nib = (uint8_t)(c - 'A' + 10);
        else return 0;
        v = (v << 4) | nib;
    }
    *out = v;
    return 1;
}

static int parse_hex128(const char *s, uint32_t out[4]) {
    if (strlen(s) != 32) return 0;
    for (int w = 0; w < 4; ++w) {
        uint32_t v = 0;
        for (int i = 0; i < 8; ++i) {
            char c = s[w * 8 + i];
            uint8_t nib;
            if (c >= '0' && c <= '9') nib = (uint8_t)(c - '0');
            else if (c >= 'a' && c <= 'f') nib = (uint8_t)(c - 'a' + 10);
            else if (c >= 'A' && c <= 'F') nib = (uint8_t)(c - 'A' + 10);
            else return 0;
            v = (v << 4) | nib;
        }
        out[w] = v;
    }
    return 1;
}

static int run_selftest(void) {
    uint32_t mk[4], rks[32];
    parse_hex128("0123456789ABCDEF0123456789ABCDEF", mk);
    key_schedule(mk, rks, 32);
    uint32_t xl = 0x01234567u, xr = 0x89ABCDEFu;
    enc_range(&xl, &xr, rks, 0, 32);
    uint64_t ct = ((uint64_t)xr << 32) | (uint64_t)xl;
    if (ct != 0x1A6CC67730856F30ULL) {
        fprintf(stderr, "SELFTEST FAIL: got %016" PRIX64 " expected 1A6CC67730856F30\n", ct);
        return 1;
    }
    uint32_t dl = xl, dr = xr;
    dec_range(&dl, &dr, rks, 0, 32);
    if (dl != 0x01234567u || dr != 0x89ABCDEFu) {
        fprintf(stderr, "SELFTEST DEC FAIL\n");
        return 1;
    }
    return 0;
}

int main(int argc, char **argv) {
    init_luts();
    if (run_selftest() != 0) return 1;

    if (argc >= 2 && strcmp(argv[1], "selftest") == 0) {
        printf("SELFTEST PASS 1A6CC67730856F30\n");
        return 0;
    }

    if (argc != 12 || strcmp(argv[1], "run") != 0) {
        fprintf(stderr,
            "Usage: %s run <start_r> <nrounds> <alpha> <delta> <mid_u_r> <mid_u> <mid_l_r> <mid_l> <n_pairs> <seed>\n",
            argv[0]);
        return 2;
    }

    int start_r = atoi(argv[2]);
    int nrounds = atoi(argv[3]);
    int end_r = start_r + nrounds;
    uint64_t alpha = 0, delta = 0, mid_u = 0, mid_l = 0;
    if (!parse_hex64(argv[4], &alpha) || !parse_hex64(argv[5], &delta) ||
        !parse_hex64(argv[7], &mid_u) || !parse_hex64(argv[9], &mid_l)) {
        fprintf(stderr, "Invalid hex diff argument\n");
        return 2;
    }
    int mid_u_r = atoi(argv[6]);
    int mid_l_r = atoi(argv[8]);
    uint64_t n_pairs = strtoull(argv[10], NULL, 10);
    uint64_t seed = strtoull(argv[11], NULL, 10);

    int r0_len = mid_u_r - start_r;
    int rm_len = mid_l_r - mid_u_r;
    int r1_len = end_r - mid_l_r;
    if (r0_len < 0 || rm_len <= 0 || r1_len < 0) {
        fprintf(stderr, "Invalid split rounds\n");
        return 2;
    }

    uint32_t al = (uint32_t)(alpha >> 32), ar = (uint32_t)(alpha & 0xFFFFFFFFu);
    uint32_t dl = (uint32_t)(delta >> 32), dr = (uint32_t)(delta & 0xFFFFFFFFu);
    uint32_t mul = (uint32_t)(mid_u >> 32), mur = (uint32_t)(mid_u & 0xFFFFFFFFu);
    uint32_t mll = (uint32_t)(mid_l >> 32), mlr = (uint32_t)(mid_l & 0xFFFFFFFFu);

    char sa[64], sb[64], sc[64], sd[64];
    int key_idx = 0;
    while (scanf("%63s %63s %63s %63s", sa, sb, sc, sd) == 4) {
        uint32_t mka[4], mkb[4], mkc[4], mkd[4];
        if (!parse_hex128(sa, mka) || !parse_hex128(sb, mkb) ||
            !parse_hex128(sc, mkc) || !parse_hex128(sd, mkd)) {
            fprintf(stderr, "Invalid master key hex at index %d\n", key_idx);
            return 3;
        }
        uint32_t rka[32], rkb[32], rkc[32], rkd[32];
        key_schedule(mka, rka, end_r);
        key_schedule(mkb, rkb, end_r);
        key_schedule(mkc, rkc, end_r);
        key_schedule(mkd, rkd, end_r);

        uint64_t rng = seed ^ ((uint64_t)(key_idx + 1) * 0xD1B54A32D192ED03ULL);
        uint64_t total_hits = 0;
        uint64_t fixed_mid_hits = 0;
        for (uint64_t t = 0; t < n_pairs; ++t) {
            uint64_t pa = splitmix64(&rng);
            uint32_t l_a = (uint32_t)(pa >> 32), r_a = (uint32_t)(pa & 0xFFFFFFFFu);
            uint32_t l_b = l_a ^ al, r_b = r_a ^ ar;

            /* E0 */
            enc_range(&l_a, &r_a, rka, start_r, r0_len);
            enc_range(&l_b, &r_b, rkb, start_r, r0_len);
            int ok_u_ab = ((l_a ^ l_b) == mul) && ((r_a ^ r_b) == mur);

            /* Em */
            enc_range(&l_a, &r_a, rka, mid_u_r, rm_len);
            enc_range(&l_b, &r_b, rkb, mid_u_r, rm_len);
            uint32_t ml_a_l = l_a, ml_a_r = r_a;
            uint32_t ml_b_l = l_b, ml_b_r = r_b;

            /* E1 */
            enc_range(&l_a, &r_a, rka, mid_l_r, r1_len);
            enc_range(&l_b, &r_b, rkb, mid_l_r, r1_len);

            uint32_t l_c = l_a ^ dl, r_c = r_a ^ dr;
            uint32_t l_d = l_b ^ dl, r_d = r_b ^ dr;

            /* E1^-1 */
            dec_range(&l_c, &r_c, rkc, mid_l_r, r1_len);
            dec_range(&l_d, &r_d, rkd, mid_l_r, r1_len);
            int ok_l = (((l_c ^ ml_a_l) == mll) && ((r_c ^ ml_a_r) == mlr) &&
                        ((l_d ^ ml_b_l) == mll) && ((r_d ^ ml_b_r) == mlr));

            /* Em^-1 */
            dec_range(&l_c, &r_c, rkc, mid_u_r, rm_len);
            dec_range(&l_d, &r_d, rkd, mid_u_r, rm_len);
            int ok_u_cd = ((l_c ^ l_d) == mul) && ((r_c ^ r_d) == mur);

            /* E0^-1 */
            dec_range(&l_c, &r_c, rkc, start_r, r0_len);
            dec_range(&l_d, &r_d, rkd, start_r, r0_len);

            if (((l_c ^ l_d) == al) && ((r_c ^ r_d) == ar)) {
                ++total_hits;
                if (ok_u_ab && ok_l && ok_u_cd) {
                    ++fixed_mid_hits;
                }
            }
        }
        printf("%d %" PRIu64 " %" PRIu64 " %" PRIu64 "\n", key_idx, total_hits, fixed_mid_hits, n_pairs);
        fflush(stdout);
        ++key_idx;
    }
    return 0;
}
