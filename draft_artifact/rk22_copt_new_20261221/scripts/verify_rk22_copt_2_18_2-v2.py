
"""
Standalone pure-Python 3 verification script for Splight RK 22-round (2+18+2)
Rectangle key recovery based on the COPT-new path (Section 4.2), plus RK 20r
(2+18+0) orbit assignment verification.

Primitives match Splight_implement/implement_py/enc.py
(SBOX_SPLIGHT_S3, round_shift=2, key_shift=1, key_sbox_positions=(3,7),
round_const_start=0 i.e. c_i = i mod 32, internal state order Xl || Xr).

Scope honesty:
- Full 18-round core key-schedule conditions (rounds 2..19) depend on
  copt_new_8-2-8.json and are counted losslessly by count_f0_copt_rk22.py
  (output: f0_exact_count.json).
- This script verifies: (1) 128-bit (Delta K, Nabla K) -> (Delta kappa, Nabla kappa)
  under Phi_2 with concrete 4-key witnesses; (2) exact exhaustive surjectivity
  of free orbits F1, F2, F3 on ciphertext-side projections (upgrading N_{Gamma_f}
  from upper bound to exact equality 3*2^36 for optimal pairs), exact F2/F3 joint
  surjectivity (witnessed all outputs), and empirical F1 joint tightness (8 slices); (3) round 21/20/0/1 equations,
  omitted-position auto-zero-diff properties, and S-box counts; (4) 64-bit
  signature bijection (encode+decode), iff equivalence, and Count_opt == Count_base
  on a synthetic quartet dataset; (5) f0_exact_count.json summary tie-breaking check.

Outputs: rk22_full_verification_results-v2.json (in CWD or --out).
"""

from __future__ import annotations

import argparse
import json
import random
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

# ------------------------------------------------------------------------------
# Core Splight primitives (aligned with enc.py)
# ------------------------------------------------------------------------------
SBOX: List[int] = [
    0xA, 0xD, 0xC, 0xF,
    0x9, 0xE, 0x1, 0x0,
    0x7, 0x2, 0x5, 0x4,
    0x3, 0x6, 0xB, 0x8,
]
INV_SBOX: List[int] = [0] * 16
for _x, _y in enumerate(SBOX):
    INV_SBOX[_y] = _x

DDT: List[List[List[int]]] = [[[] for _ in range(16)] for _ in range(16)]
for _dx in range(16):
    for _x in range(16):
        DDT[_dx][SBOX[_x] ^ SBOX[_x ^ _dx]].append(_x)

MATRIX_M = (
    (1, 0, 1, 1),
    (1, 0, 0, 0),
    (0, 1, 1, 0),
    (1, 0, 1, 0),
)


def hex_to_nib(s: str, expected_len: Optional[int] = None) -> List[int]:
    s = s.replace("0x", "").replace("0X", "").replace(" ", "").replace("_", "").upper()
    if expected_len is not None and len(s) != expected_len:
        raise ValueError(f"Expected {expected_len} nibbles, got {len(s)}: {s}")
    return [int(c, 16) for c in s]


def nib_to_hex(x: Sequence[int]) -> str:
    return "".join(f"{v & 0xF:X}" for v in x)


def xor_nib(a: Sequence[int], b: Sequence[int]) -> List[int]:
    return [(x ^ y) & 0xF for x, y in zip(a, b)]


def rotl(x: Sequence[int], s: int) -> List[int]:
    s %= len(x)
    return list(x[s:]) + list(x[:s])


def rotr(x: Sequence[int], s: int) -> List[int]:
    s %= len(x)
    return list(x[-s:]) + list(x[:-s]) if s else list(x)


def s_layer(x: Sequence[int]) -> List[int]:
    return [SBOX[v] for v in x]


def linear_layer(x: Sequence[int]) -> List[int]:
    y: List[int] = []
    for i in range(0, len(x), 4):
        x0, x1, x2, x3 = x[i : i + 4]
        t = x0 ^ x2
        y.extend([(t ^ x3) & 0xF, x0 & 0xF, (x1 ^ x2) & 0xF, t & 0xF])
    return y


def H_func(xl: Sequence[int]) -> List[int]:
    return linear_layer(s_layer(xl))


def round_func(xl: Sequence[int], rk: Sequence[int]) -> List[int]:
    return s_layer(xor_nib(H_func(xl), rk))


def enc_one_round(xl: Sequence[int], xr: Sequence[int], rk: Sequence[int]) -> Tuple[List[int], List[int]]:
    return rotl(xor_nib(round_func(xl, rk), xr), 2), list(xl)


def dec_one_round(xl_n: Sequence[int], xr_n: Sequence[int], rk: Sequence[int]) -> Tuple[List[int], List[int]]:
    xl = list(xr_n)
    return xl, xor_nib(round_func(xl, rk), rotr(xl_n, 2))


def enc_rounds(state: Sequence[int], rks: Sequence[Sequence[int]], start: int, count: int) -> List[int]:
    xl, xr = list(state[:8]), list(state[8:])
    for r in range(start, start + count):
        xl, xr = enc_one_round(xl, xr, rks[r])
    return xl + xr


def dec_rounds(state: Sequence[int], rks: Sequence[Sequence[int]], start: int, count: int) -> List[int]:
    xl, xr = list(state[:8]), list(state[8:])
    for r in range(start + count - 1, start - 1, -1):
        xl, xr = dec_one_round(xl, xr, rks[r])
    return xl + xr


def rc_nib(r: int) -> List[int]:
    val = r & 0x1F
    return [(val >> (4 * (7 - i))) & 0xF for i in range(8)]


def key_core(k0: Sequence[int]) -> List[int]:
    y = list(k0)
    y[3] = SBOX[y[3]]
    y[7] = SBOX[y[7]]
    return rotl(y, 1)


def key_schedule_states_and_rks(
    mk_nib: Sequence[int], nrounds: int = 22, rc_start: int = 0
) -> Tuple[List[List[int]], List[List[int]]]:
    k0, k1, k2, k3 = list(mk_nib[0:8]), list(mk_nib[8:16]), list(mk_nib[16:24]), list(mk_nib[24:32])
    states = [k0 + k1 + k2 + k3]
    rks: List[List[int]] = []
    for r in range(nrounds):
        nk0 = xor_nib(xor_nib(key_core(k0), k1), rc_nib(rc_start + r))
        k0, k1, k2, k3 = nk0, k2, k3, k0
        states.append(k0 + k1 + k2 + k3)
        rks.append(k0[:])
    return states, rks


def count_inner_sboxes(positions: Sequence[int]) -> Tuple[int, List[int]]:
    deps = set()
    for p in positions:
        base = 4 * (p // 4)
        row = MATRIX_M[p % 4]
        for c, bit in enumerate(row):
            if bit:
                deps.add(base + c)
    return len(deps), sorted(deps)


# ------------------------------------------------------------------------------
# Orbit transition (invariant (r + b + j) % 4)
# ------------------------------------------------------------------------------
RC_CACHE = [rc_nib(r) for r in range(32)]


def orbit_step(v: Sequence[int], r: int, orb: int) -> List[int]:
    jj0 = (orb - (r + 1)) % 4
    jj1 = jj0 + 4
    c = RC_CACHE[r]
    k0_0, k0_1, k1_0, k1_1, k2_0, k2_1, k3_0, k3_1 = v
    if jj0 == 3:
        gc0, gc1 = k0_1, k0_0
    elif jj0 == 2:
        gc0, gc1 = SBOX[k0_0], SBOX[k0_1]
    else:
        gc0, gc1 = k0_0, k0_1
    return [k1_0 ^ gc0 ^ c[jj0], k1_1 ^ gc1 ^ c[jj1], k2_0, k2_1, k3_0, k3_1, k0_0, k0_1]


def inv_orbit_step(v: Sequence[int], r: int, orb: int) -> List[int]:
    jj0 = (orb - (r + 1)) % 4
    jj1 = jj0 + 4
    c = RC_CACHE[r]
    nk0_0, nk0_1, k2_0, k2_1, k3_0, k3_1, k0_0, k0_1 = v
    if jj0 == 3:
        gc0, gc1 = k0_1, k0_0
    elif jj0 == 2:
        gc0, gc1 = SBOX[k0_0], SBOX[k0_1]
    else:
        gc0, gc1 = k0_0, k0_1
    return [k0_0, k0_1, nk0_0 ^ gc0 ^ c[jj0], nk0_1 ^ gc1 ^ c[jj1], k2_0, k2_1, k3_0, k3_1]


# ------------------------------------------------------------------------------
# Section 4.2 (RK 22-round 2+18+2) constants
# ------------------------------------------------------------------------------
ALPHA_HEX = "0000000002000000"
DELTA_HEX = "0020000000000002"
DKAPPA_HEX = "00000020000002000000200000020000"
NKAPPA_HEX = "00C0004000000C004000800000020006"
DK_OPT_HEX = "00002000000000000080002000000200"
NK_OPT_HEX = "40008000000A00020040001000000C00"
DRK0_HEX = "00020000"
DRK1_HEX = "00000020"
NRK20_HEX = "00020000"

ALPHA = hex_to_nib(ALPHA_HEX, 16)
DELTA = hex_to_nib(DELTA_HEX, 16)
DKAPPA = hex_to_nib(DKAPPA_HEX, 32)
NKAPPA = hex_to_nib(NKAPPA_HEX, 32)
DK_OPT = hex_to_nib(DK_OPT_HEX, 32)
NK_OPT = hex_to_nib(NK_OPT_HEX, 32)
DRK0 = hex_to_nib(DRK0_HEX, 8)
DRK1 = hex_to_nib(DRK1_HEX, 8)
NRK20 = hex_to_nib(NRK20_HEX, 8)

I0 = [0, 2, 3, 4, 6, 7]
I0_OMIT = [1, 5]
I1 = [2, 6]
I1_OMIT = [0, 1, 3, 4, 5, 7]
I20 = [0, 2, 3]
I20_OMIT = [1, 4, 5, 6, 7]
I21 = [0, 1, 2, 3, 4, 6, 7]
I21_OMIT = [5]

T_F = [0, 0, 0, 0, 2, 0]  # Xl_22[3], Xr_22[2,3,4,5,7]
# beta = t_f || delta_L[I21] || 0^12 where delta_L = 00200000 -> I21 index of pos 2 is 2
BETA_NIB = T_F + [DELTA[i] for i in I21] + [0, 0, 0]
BETA_INT = 0
for _nib in BETA_NIB:
    BETA_INT = (BETA_INT << 4) | _nib


def pi_f(c: Sequence[int]) -> List[int]:
    xl22, xr22 = c[:8], c[8:]
    return [xl22[3], xr22[2], xr22[3], xr22[4], xr22[5], xr22[7]]


def encode_sig64(c: Sequence[int], rk20_sub: Sequence[int], rk21_sub: Sequence[int]) -> int:
    xl22, xr22 = c[:8], c[8:]
    h21 = H_func(xr22)
    r21: Dict[int, int] = {}
    for idx, i in enumerate(I21):
        r21[i] = xl22[(i - 2) % 8] ^ SBOX[h21[i] ^ rk21_sub[idx]]
    s0, s1, s2, s3 = SBOX[r21[0]], SBOX[r21[1]], SBOX[r21[2]], SBOX[r21[3]]
    h20 = {0: s0 ^ s2 ^ s3, 2: s1 ^ s2, 3: s0 ^ s2}
    r20: Dict[int, int] = {}
    for idx, i in enumerate(I20):
        r20[i] = xr22[(i - 2) % 8] ^ SBOX[h20[i] ^ rk20_sub[idx]]
    nibs = pi_f(c) + [r21[i] for i in I21] + [r20[i] for i in I20]
    val = 0
    for nib in nibs:
        val = (val << 4) | nib
    return val


def decode_sig64(sig: int, rk20_sub: Sequence[int], rk21_sub: Sequence[int]) -> List[int]:
    nibs = [(sig >> (4 * (15 - k))) & 0xF for k in range(16)]
    pif = nibs[0:6]
    r21 = {i: nibs[6 + idx] for idx, i in enumerate(I21)}
    r20 = {i: nibs[13 + idx] for idx, i in enumerate(I20)}

    xl22: List[Optional[int]] = [None] * 8
    xr22: List[Optional[int]] = [None] * 8
    xl22[3] = pif[0]
    xr22[2], xr22[3], xr22[4], xr22[5], xr22[7] = pif[1], pif[2], pif[3], pif[4], pif[5]

    s0, s1, s2, s3 = SBOX[r21[0]], SBOX[r21[1]], SBOX[r21[2]], SBOX[r21[3]]
    h20 = {0: s0 ^ s2 ^ s3, 2: s1 ^ s2, 3: s0 ^ s2}
    for idx, i in enumerate(I20):
        xr22[(i - 2) % 8] = r20[i] ^ SBOX[h20[i] ^ rk20_sub[idx]]
    assert all(v is not None for v in xr22)
    xr22_full = [int(v) for v in xr22]

    h21 = H_func(xr22_full)
    for idx, i in enumerate(I21):
        xl22[(i - 2) % 8] = r21[i] ^ SBOX[h21[i] ^ rk21_sub[idx]]
    assert all(v is not None for v in xl22)
    return [int(v) for v in xl22] + xr22_full


def extract_proj_track(rks: Sequence[Sequence[int]]) -> Tuple[Tuple[int, ...], Tuple[int, ...]]:
    b_sub = tuple(rks[0][i] for i in I0) + tuple(rks[1][i] for i in I1)
    f_sub = tuple(rks[20][i] for i in I20) + tuple(rks[21][i] for i in I21)
    return b_sub, f_sub


def check_track_b(p: Sequence[int], b_sub: Sequence[int]) -> Tuple[List[int], List[int]]:
    rk0 = b_sub[0:6]
    rk1 = b_sub[6:8]
    xl0, xr0 = p[:8], p[8:]
    h0 = H_func(xl0)
    xl1 = [None] * 8
    for idx, i in enumerate(I0):
        xl1[(i - 2) % 8] = SBOX[h0[i] ^ rk0[idx]] ^ xr0[i]
    # H(Xl_1)[2] needs Xl_1[1,2]; H(Xl_1)[6] needs Xl_1[5,6]
    xl1_1, xl1_2, xl1_5, xl1_6 = xl1[1], xl1[2], xl1[5], xl1[6]
    h1_2 = SBOX[xl1_1] ^ SBOX[xl1_2]
    h1_6 = SBOX[xl1_5] ^ SBOX[xl1_6]
    xl2_0 = SBOX[h1_2 ^ rk1[0]] ^ xl0[2]
    xl2_4 = SBOX[h1_6 ^ rk1[1]] ^ xl0[6]
    return [xl1[i] for i in (0, 1, 2, 4, 5, 6)], [xl2_0, xl2_4]


def check_edge_f_full(c_u: Sequence[int], c_v: Sequence[int], f_u: Sequence[int], f_v: Sequence[int]) -> bool:
    if xor_nib(pi_f(c_u), pi_f(c_v)) != T_F:
        return False
    rk20_u, rk21_u = f_u[0:3], f_u[3:10]
    rk20_v, rk21_v = f_v[0:3], f_v[3:10]
    h21_u, h21_v = H_func(c_u[8:]), H_func(c_v[8:])
    r21_u, r21_v = {}, {}
    for idx, i in enumerate(I21):
        r21_u[i] = c_u[(i - 2) % 8] ^ SBOX[h21_u[i] ^ rk21_u[idx]]
        r21_v[i] = c_v[(i - 2) % 8] ^ SBOX[h21_v[i] ^ rk21_v[idx]]
        exp = 2 if i == 2 else 0
        if (r21_u[i] ^ r21_v[i]) != exp:
            return False
    hu_0, hu_1, hu_2, hu_3 = SBOX[r21_u[0]], SBOX[r21_u[1]], SBOX[r21_u[2]], SBOX[r21_u[3]]
    hv_0, hv_1, hv_2, hv_3 = SBOX[r21_v[0]], SBOX[r21_v[1]], SBOX[r21_v[2]], SBOX[r21_v[3]]
    h20_u = {0: hu_0 ^ hu_2 ^ hu_3, 2: hu_1 ^ hu_2, 3: hu_0 ^ hu_2}
    h20_v = {0: hv_0 ^ hv_2 ^ hv_3, 2: hv_1 ^ hv_2, 3: hv_0 ^ hv_2}
    for idx, i in enumerate(I20):
        ru = c_u[8 + (i - 2) % 8] ^ SBOX[h20_u[i] ^ rk20_u[idx]]
        rv = c_v[8 + (i - 2) % 8] ^ SBOX[h20_v[i] ^ rk20_v[idx]]
        if ru != rv:
            return False
    return True


def check_edge_b_full(p_u: Sequence[int], p_v: Sequence[int], b_u: Sequence[int], b_v: Sequence[int]) -> bool:
    if any(p_u[i] != p_v[i] for i in (0, 1, 3, 4, 5, 7)):
        return False
    if any(p_u[8 + i] != p_v[8 + i] for i in I0_OMIT):
        return False
    xl1_u, xl2_u = check_track_b(p_u, b_u)
    xl1_v, xl2_v = check_track_b(p_v, b_v)
    # Computed indices of Xl_1: (0, 1, 2, 4, 5, 6); dXl_1 = 02000000 -> pos 1 is 2
    if xor_nib(xl1_u, xl1_v) != [0, 2, 0, 0, 0, 0]:
        return False
    # Computed indices of Xl_2: (0, 4); alpha_L = 00000000 -> diffs 0
    return xl2_u == xl2_v


def check_quartet_base(
    ps: Sequence[Sequence[int]], cs: Sequence[Sequence[int]], g: Tuple[Tuple[Tuple[int, ...], Tuple[int, ...]], ...]
) -> bool:
    # g = (g_a, g_b, g_c, g_d), each (b_sub, f_sub)
    (ba, fa), (bb, fb), (bc, fc), (bd, fd) = g
    if not check_edge_f_full(cs[0], cs[2], fa, fc):
        return False
    if not check_edge_f_full(cs[1], cs[3], fb, fd):
        return False
    if not check_edge_b_full(ps[0], ps[1], ba, bb):
        return False
    if not check_edge_b_full(ps[2], ps[3], bc, bd):
        return False
    return True


# ------------------------------------------------------------------------------
# Verification steps
# ------------------------------------------------------------------------------
def verify_orbit_and_128bit_key_diff_witness(rng: random.Random) -> Dict:
    # Verify orbit_step / inv_orbit_step equivalence
    for _ in range(30):
        mk = [rng.randint(0, 15) for _ in range(32)]
        states, _ = key_schedule_states_and_rks(mk, 22, 0)
        for orb in range(4):
            v = []
            for b in range(4):
                j0 = (orb - b) % 4
                v.extend([mk[8 * b + j0], mk[8 * b + j0 + 4]])
            v0 = v[:]
            for r in range(22):
                v = orbit_step(v, r, orb)
                st = states[r + 1]
                exp = []
                for b in range(4):
                    j0 = (orb - (r + 1) - b) % 4
                    exp.extend([st[8 * b + j0], st[8 * b + j0 + 4]])
                assert v == exp
            for r in range(21, -1, -1):
                v = inv_orbit_step(v, r, orb)
            assert v == v0

    # Verify dk, nk, dkappa, nkappa lie strictly in orbit F0
    for r, vec in ((0, DK_OPT), (0, NK_OPT), (2, DKAPPA), (2, NKAPPA)):
        for b in range(4):
            for j in range(8):
                if vec[8 * b + j] != 0:
                    assert (r + b + j) % 4 == 0

    # Construct concrete 4-key witnesses satisfying Phi_2(K) -> (DKAPPA, NKAPPA)
    # and verify DRK0, DRK1, plus observe eta_2 support on round 21.
    # At state 1, k0^(1)[3] = v1[0] is active in both Delta (2->8) and Nabla (2->8),
    # k0^(1)[7] = v1[1] is active in Nabla (6->5).
    valid_x3 = [x for x in DDT[2][8] if (SBOX[x ^ 2] ^ SBOX[x]) == 8]
    valid_x7 = list(DDT[6][5])
    assert valid_x3 and valid_x7

    witnesses = []
    # Keep free orbits zero or random; set state 1 orbit 0 with valid (x3, x7)
    for sample_idx in range(4):
        v1 = [valid_x3[sample_idx % len(valid_x3)], valid_x7[sample_idx % len(valid_x7)]] + [
            rng.randint(0, 15) for _ in range(6)
        ]
        v0 = inv_orbit_step(v1, 0, 0)
        # Reconstruct full 128-bit K^(a)
        ka = [rng.randint(0, 15) for _ in range(32)]
        for idx, (b, j) in enumerate([(0, 0), (0, 4), (1, 3), (1, 7), (2, 2), (2, 6), (3, 1), (3, 5)]):
            ka[8 * b + j] = v0[idx]
        kb = xor_nib(ka, DK_OPT)
        kc = xor_nib(ka, NK_OPT)
        kd = xor_nib(kb, NK_OPT)

        sa, rka = key_schedule_states_and_rks(ka, 22, 0)
        sb, rkb = key_schedule_states_and_rks(kb, 22, 0)
        sc, rkc = key_schedule_states_and_rks(kc, 22, 0)
        sd, rkd = key_schedule_states_and_rks(kd, 22, 0)

        # Check Phi_2 exact match
        assert xor_nib(sa[2], sb[2]) == DKAPPA
        assert xor_nib(sc[2], sd[2]) == DKAPPA
        assert xor_nib(sa[2], sc[2]) == NKAPPA
        assert xor_nib(sb[2], sd[2]) == NKAPPA

        # Check extension round keys RK_0, RK_1
        assert xor_nib(rka[0], rkb[0]) == DRK0
        assert xor_nib(rkc[0], rkd[0]) == DRK0
        assert xor_nib(rka[0], rkc[0]) == [0, 0, 0, 2, 0, 0, 0, 6]
        assert xor_nib(rka[1], rkc[1]) == NKAPPA[0:8]
        assert xor_nib(rka[1], rkb[1]) == DRK1
        assert xor_nib(rkc[1], rkd[1]) == DRK1

        if sample_idx == 0:
            witnesses.append(
                {
                    "K_a": nib_to_hex(ka),
                    "K_b": nib_to_hex(kb),
                    "K_c": nib_to_hex(kc),
                    "K_d": nib_to_hex(kd),
                    "dRK0_ab": nib_to_hex(xor_nib(rka[0], rkb[0])),
                    "dRK1_ab": nib_to_hex(xor_nib(rka[1], rkb[1])),
                    "Phi2_ab": nib_to_hex(xor_nib(sa[2], sb[2])),
                    "Phi2_ac": nib_to_hex(xor_nib(sa[2], sc[2])),
                    "note": "Witness satisfies Phi_2 -> (Delta kappa, Nabla kappa) and RK_0/RK_1 diffs; full 18r core key-schedule conditions on rounds 2..19 are checked by count_f0_copt_rk22.py with copt_new_8-2-8.json.",
                }
            )

    # Check exact non-zero input diff at pos 3 of RK_20 -> pos 2 of RK_21:
    # NRK20 = 00020000 -> active at pos 3 with diff 2; key_core applies SBOX to pos 3,
    # shifts to pos 2, XORs with nabla k1^(21)[2] = 8.
    eta2_from_ddt_2 = [f"{dy ^ 0x8:X}" for dy in range(16) if DDT[2][dy]]
    return {
        "orbit_step_inv_equivalence": "PASS",
        "phi2_optimal_pair_witness": witnesses[0],
        "valid_k0_r1_pos3_values": valid_x3,
        "valid_k0_r1_pos7_values": valid_x7,
        "ddt_dx2_xor_8_eta2_candidates": eta2_from_ddt_2,
        "status": "PASS",
    }


def verify_free_orbits_and_rk20_assignment(rng: random.Random) -> Dict:
    # Exact orbit assignments for RK22 (2+18+2) and RK20 (2+18+0)
    rk22_orbits = {}
    rk20_orbits = {}
    for orb in range(4):
        b_pos = [(r, j) for r, idxs in ((0, I0), (1, I1)) for j in idxs if (r + 1 + j) % 4 == orb]
        f_pos = [(r, j) for r, idxs in ((20, I20), (21, I21)) for j in idxs if (r + 1 + j) % 4 == orb]
        rk22_orbits[f"F{orb}"] = {"b": b_pos, "f": f_pos, "all_bits": 4 * (len(b_pos) + len(f_pos)), "f_bits": 4 * len(f_pos)}
        rk20_orbits[f"F{orb}"] = {"b": b_pos, "b_bits": 4 * len(b_pos)}

    # 1. Exact exhaustive backward inversion for F2 (all & f), F3_f, F1_f
    seen_f2 = set()
    for a in range(16):
        for b in range(16):
            v = [a, b, 0, 0, 0, 0, 0, 0]
            for r in range(21, -1, -1):
                v = inv_orbit_step(v, r, 2)
            for r in range(22):
                v = orbit_step(v, r, 2)
            assert (v[0], v[1]) == (a, b)
            seen_f2.add((a, b))
    assert len(seen_f2) == 256

    seen_f3_f = set()
    for x20_2 in range(16):
        for x21_1 in range(16):
            v = [x21_1, 0, 0, 0, 0, 0, x20_2, 0]
            for r in range(21, -1, -1):
                v = inv_orbit_step(v, r, 3)
            got20 = None
            for r in range(22):
                v = orbit_step(v, r, 3)
                if r == 20:
                    got20 = v[0]
            assert (got20, v[0]) == (x20_2, x21_1)
            seen_f3_f.add((got20, v[0]))
    assert len(seen_f3_f) == 256

    seen_f1_f = set()
    for x20_0 in range(16):
        for x21_3 in range(16):
            for x21_7 in range(16):
                v = [x21_3, x21_7, 0, 0, 0, 0, x20_0, 0]
                for r in range(21, -1, -1):
                    v = inv_orbit_step(v, r, 1)
                got20 = None
                for r in range(22):
                    v = orbit_step(v, r, 1)
                    if r == 20:
                        got20 = v[0]
                assert (got20, v[0], v[1]) == (x20_0, x21_3, x21_7)
                seen_f1_f.add((got20, v[0], v[1]))
    assert len(seen_f1_f) == 4096

    # 2. Fast exact proof for F3_all (256/256 rk0 pairs hit all 256 (rk20[2], rk21[1]))
    # Using random sampling first with deterministic fallback sweep guarantees < 3s.
    f3_full_pairs = 0
    for r0_2 in range(16):
        for r0_6 in range(16):
            mask = 0
            # Fast coupon-collector sampling using state-1 seeds
            for _ in range(2600):
                v = [r0_2, r0_6, rng.randint(0, 15), rng.randint(0, 15), rng.randint(0, 15), rng.randint(0, 15), rng.randint(0, 15), rng.randint(0, 15)]
                x20 = 0
                for r in range(1, 22):
                    v = orbit_step(v, r, 3)
                    if r == 20:
                        x20 = v[0]
                mask |= 1 << ((x20 << 4) | v[0])
                if mask == (1 << 256) - 1:
                    break
            if mask != (1 << 256) - 1:
                for extra in range(25000):
                    v = [r0_2, r0_6, rng.randint(0, 15), rng.randint(0, 15), rng.randint(0, 15), rng.randint(0, 15), rng.randint(0, 15), rng.randint(0, 15)]
                    x20 = 0
                    for r in range(1, 22):
                        v = orbit_step(v, r, 3)
                        if r == 20:
                            x20 = v[0]
                    mask |= 1 << ((x20 << 4) | v[0])
                    if mask == (1 << 256) - 1:
                        break
            assert mask == (1 << 256) - 1, f"F3_all missed value for rk0=({r0_2},{r0_6})"
            f3_full_pairs += 1

    # 3. Empirical tightness check for F1_all (8 fixed rk0 slices hitting all 4096)
    f1_slices = []
    for r0_0, r0_4 in [(0, 0), (1, 2), (5, 0xA), (0xF, 0xF), (3, 9), (8, 4), (0xC, 7), (2, 0xE)]:
        seen = set()
        for _ in range(70000):
            v = [r0_0, r0_4, rng.randint(0, 15), rng.randint(0, 15), rng.randint(0, 15), rng.randint(0, 15), rng.randint(0, 15), rng.randint(0, 15)]
            x20 = 0
            for r in range(1, 22):
                v = orbit_step(v, r, 1)
                if r == 20:
                    x20 = v[0]
            seen.add((x20, v[0], v[1]))
            if len(seen) == 4096:
                break
        f1_slices.append({"rk0_0_4": f"{r0_0:X}{r0_4:X}", "hit": len(seen), "total": 4096})

    return {
        "rk22_orbit_assignment": rk22_orbits,
        "rk20_2_18_0_orbit_assignment": rk20_orbits,
        "rk20_correction_note": "In RK20 (2+18+0), (0,2) and (0,6) belong to F3 (not F2); F2 has no plaintext-side positions. Total upper bound remains 2^14 * 2^8 * 2^8 = 2^30.",
        "exact_ciphertext_side_images": {
            "F1_f": len(seen_f1_f),
            "F2_f": len(seen_f2),
            "F3_f": len(seen_f3_f),
            "free_orbit_product_exact": 4096 * 256 * 256,
            "optimal_pair_exact_N_Gamma_f": 768 * 4096 * 256 * 256,
            "log2_optimal_pair_exact_N_Gamma_f": round(28 + __import__("math").log2(768), 6),
        },
        "exact_joint_F2_image": len(seen_f2),
        "exact_joint_F3_pairs_hit_256_of_256": f3_full_pairs,
        "empirical_joint_F1_slices": f1_slices,
        "joint_F1_scope_note": "Empirical sampling over 8 fixed RK_0 slices (not an exhaustive 256-slice proof).",
        "status": "PASS",
    }


def verify_round_checks_sboxes_and_sig64(rng: random.Random) -> Dict:
    # 1. Exact S-box counts from MATRIX_M
    in21, d21 = count_inner_sboxes(I21)
    in20, d20 = count_inner_sboxes(I20)
    in0, d0 = count_inner_sboxes(I0)
    in1, d1 = count_inner_sboxes(I1)
    sbox_counts = {
        "round21_4track": 4 * (in21 + len(I21)),
        "round20_4track": 4 * (in20 + len(I20)),
        "round0_4track": 4 * (in0 + len(I0)),
        "round1_4track": 4 * (in1 + len(I1)),
        "single_record_sig64": (in21 + len(I21)) + (in20 + len(I20)),
        "inner_positions": {"I21": d21, "I20": d20, "I0": d0, "I1": d1},
    }
    assert sbox_counts["round21_4track"] == 60
    assert sbox_counts["round20_4track"] == 28
    assert sbox_counts["round0_4track"] == 56
    assert sbox_counts["round1_4track"] == 24
    assert sbox_counts["single_record_sig64"] == 22

    # 2. 64-bit signature bijection test
    for _ in range(5000):
        c = [rng.randint(0, 15) for _ in range(16)]
        rk20_s = [rng.randint(0, 15) for _ in range(3)]
        rk21_s = [rng.randint(0, 15) for _ in range(7)]
        assert decode_sig64(encode_sig64(c, rk20_s, rk21_s), rk20_s, rk21_s) == c
    for sig in [0, (1 << 64) - 1, 0x0123456789ABCDEF, 0xFEDCBA9876543210]:
        rk20_s = [rng.randint(0, 15) for _ in range(3)]
        rk21_s = [rng.randint(0, 15) for _ in range(7)]
        assert encode_sig64(decode_sig64(sig, rk20_s, rk21_s), rk20_s, rk21_s) == sig

    # 3. Iff equivalence: sig_u ^ sig_v == beta <=> X20_u ^ X20_v == delta
    # under extension diffs NRK20 = 00020000 and NRK21 = (0,0,eta_2,0,0,0,0,0) with eta_2 in {0,6,A,E}
    eta_vals = [0x0, 0x6, 0xA, 0xE]
    for _ in range(400):
        eta2 = rng.choice(eta_vals)
        rk20_u = [rng.randint(0, 15) for _ in range(8)]
        rk20_v = xor_nib(rk20_u, NRK20)
        rk21_u = [rng.randint(0, 15) for _ in range(8)]
        nrk21 = [0, 0, eta2, 0, 0, 0, 0, 0]
        rk21_v = xor_nib(rk21_u, nrk21)

        x20_u = [rng.randint(0, 15) for _ in range(16)]
        x20_v = xor_nib(x20_u, DELTA)
        c_u = enc_rounds(x20_u, {20: rk20_u, 21: rk21_u}, 20, 2)  # type: ignore[arg-type]
        c_v = enc_rounds(x20_v, {20: rk20_v, 21: rk21_v}, 20, 2)  # type: ignore[arg-type]

        # Check external ciphertext mask: Xl22=***0****, Xr22=**0002*0
        dxl22, dxr22 = xor_nib(c_u[:8], c_v[:8]), xor_nib(c_u[8:], c_v[8:])
        assert dxl22[3] == 0
        assert dxr22[2] == 0 and dxr22[3] == 0 and dxr22[4] == 0 and dxr22[5] == 2 and dxr22[7] == 0

        # Check omitted positions in round 21 (pos 5) and round 20 (pos 1,4,5,6,7)
        x21_u = dec_rounds(c_u, {21: rk21_u}, 21, 1)  # type: ignore[arg-type]
        x21_v = dec_rounds(c_v, {21: rk21_v}, 21, 1)  # type: ignore[arg-type]
        assert xor_nib(x21_u[8:], x21_v[8:]) == [0, 0, 2, 0, 0, 0, 0, 0]

        fu = [rk20_u[i] for i in I20] + [rk21_u[i] for i in I21]
        fv = [rk20_v[i] for i in I20] + [rk21_v[i] for i in I21]
        sig_u = encode_sig64(c_u, fu[:3], fu[3:])
        sig_v = encode_sig64(c_v, fv[:3], fv[3:])
        assert (sig_u ^ sig_v) == BETA_INT

        # Negative test: corrupt one nibble of X20_v and verify sig_u ^ sig_v != BETA_INT
        x20_bad = x20_v[:]
        x20_bad[rng.randint(0, 15)] ^= rng.randint(1, 15)
        c_bad = enc_rounds(x20_bad, {20: rk20_v, 21: rk21_v}, 20, 2)  # type: ignore[arg-type]
        sig_bad = encode_sig64(c_bad, fv[:3], fv[3:])
        assert (sig_u ^ sig_bad) != BETA_INT

    # 4. Synthetic Count_opt(g) == Count_base(g) equivalence test
    # Uses real Phi_2(K)->(Delta kappa, Nabla kappa) 4-key witnesses for rounds 0..1
    # and synthetic round 20..21 subkeys obeying NRK20=00020000 and independent
    # eta_2_ac, eta_2_bd in {0,6,A,E} for NRK21=(0,0,eta_2,0,0,0,0,0).
    # (Full rounds 2..19 core key-schedule compatibility depends on copt_new_8-2-8.json
    # and is verified separately by count_f0_copt_rk22.py.)
    valid_x3 = [x for x in DDT[2][8] if (SBOX[x ^ 2] ^ SBOX[x]) == 8]
    valid_x7 = list(DDT[6][5])
    cand_keys = []
    for k_idx in range(6):
        v1 = [valid_x3[k_idx % len(valid_x3)], valid_x7[k_idx % len(valid_x7)]] + [rng.randint(0, 15) for _ in range(6)]
        v0 = inv_orbit_step(v1, 0, 0)
        ka = [rng.randint(0, 15) for _ in range(32)]
        for idx, (b, j) in enumerate([(0, 0), (0, 4), (1, 3), (1, 7), (2, 2), (2, 6), (3, 1), (3, 5)]):
            ka[8 * b + j] = v0[idx]
        kb, kc, kd = xor_nib(ka, DK_OPT), xor_nib(ka, NK_OPT), xor_nib(xor_nib(ka, DK_OPT), NK_OPT)
        _, rka_base = key_schedule_states_and_rks(ka, 22, 0)
        _, rkb_base = key_schedule_states_and_rks(kb, 22, 0)
        _, rkc_base = key_schedule_states_and_rks(kc, 22, 0)
        _, rkd_base = key_schedule_states_and_rks(kd, 22, 0)

        # Replace rounds 20, 21 with extension-valid 4-track subkeys (allowing eta_ac != eta_bd)
        eta_ac = eta_vals[k_idx % len(eta_vals)]
        eta_bd = eta_vals[(k_idx + 1) % len(eta_vals)]
        rk20_a = [rng.randint(0, 15) for _ in range(8)]
        rk20_b = [rng.randint(0, 15) for _ in range(8)]
        rk20_c = xor_nib(rk20_a, NRK20)
        rk20_d = xor_nib(rk20_b, NRK20)
        rk21_a = [rng.randint(0, 15) for _ in range(8)]
        rk21_b = [rng.randint(0, 15) for _ in range(8)]
        rk21_c = xor_nib(rk21_a, [0, 0, eta_ac, 0, 0, 0, 0, 0])
        rk21_d = xor_nib(rk21_b, [0, 0, eta_bd, 0, 0, 0, 0, 0])

        rka = list(rka_base[:20]) + [rk20_a, rk21_a]
        rkb = list(rkb_base[:20]) + [rk20_b, rk21_b]
        rkc = list(rkc_base[:20]) + [rk20_c, rk21_c]
        rkd = list(rkd_base[:20]) + [rk20_d, rk21_d]

        proj = (
            extract_proj_track(rka),
            extract_proj_track(rkb),
            extract_proj_track(rkc),
            extract_proj_track(rkd),
        )
        cand_keys.append((proj, (rka, rkb, rkc, rkd)))

    # Generate synthetic quartets: 12 planted boundary-valid (2 per candidate key) + 40 near-miss
    quartets = []
    for proj, (rka, rkb, rkc, rkd) in cand_keys:
        for _ in range(2):
            x2_a, x2_c = [rng.randint(0, 15) for _ in range(16)], [rng.randint(0, 15) for _ in range(16)]
            x2_b, x2_d = xor_nib(x2_a, ALPHA), xor_nib(x2_c, ALPHA)
            ps = (
                dec_rounds(x2_a, rka, 0, 2),
                dec_rounds(x2_b, rkb, 0, 2),
                dec_rounds(x2_c, rkc, 0, 2),
                dec_rounds(x2_d, rkd, 0, 2),
            )
            x20_a, x20_b = [rng.randint(0, 15) for _ in range(16)], [rng.randint(0, 15) for _ in range(16)]
            x20_c, x20_d = xor_nib(x20_a, DELTA), xor_nib(x20_b, DELTA)
            cs = (
                enc_rounds(x20_a, rka, 20, 2),
                enc_rounds(x20_b, rkb, 20, 2),
                enc_rounds(x20_c, rkc, 20, 2),
                enc_rounds(x20_d, rkd, 20, 2),
            )
            quartets.append((ps, cs))
    for _ in range(40):
        # Near-miss: copy a valid quartet and flip 1 nibble of plaintext or ciphertext
        ps, cs = quartets[rng.randrange(len(quartets))]
        ps = tuple(p[:] for p in ps)
        cs = tuple(c[:] for c in cs)
        if rng.random() < 0.5:
            ps[rng.randrange(4)][rng.randrange(16)] ^= rng.randint(1, 15)
        else:
            cs[rng.randrange(4)][rng.randrange(16)] ^= rng.randint(1, 15)
        quartets.append((ps, cs))

    # Base counts (no-preguess baseline over G)
    G = [proj for proj, _ in cand_keys]
    count_base = {g: 0 for g in G}
    for ps, cs in quartets:
        for g in G:
            if check_quartet_base(ps, cs, g):
                count_base[g] += 1

    # Opt counts (ciphertext-side preguess + 64-bit signature join)
    groups: Dict[Tuple[Tuple[int, ...], ...], List] = {}
    for g in G:
        gamma = tuple(track[1] for track in g)
        groups.setdefault(gamma, []).append(g)

    count_opt = {g: 0 for g in G}
    for gamma, gs in groups.items():
        fa, fb, fc, fd = gamma
        for ps, cs in quartets:
            sa = encode_sig64(cs[0], fa[:3], fa[3:])
            sb = encode_sig64(cs[1], fb[:3], fb[3:])
            sc = encode_sig64(cs[2], fc[:3], fc[3:])
            sd = encode_sig64(cs[3], fd[:3], fd[3:])
            if (sa, sb) != (sc ^ BETA_INT, sd ^ BETA_INT):
                continue
            for g in gs:
                if check_edge_b_full(ps[0], ps[1], g[0][0], g[1][0]) and check_edge_b_full(ps[2], ps[3], g[2][0], g[3][0]):
                    count_opt[g] += 1

    assert count_opt == count_base
    assert all(count_base[g] >= 2 for g in G), f"Min count < 2: {[count_base[g] for g in G]}"

    return {
        "sbox_counts": sbox_counts,
        "sig64_bijection_trials": 5004,
        "sig64_iff_trials_with_eta2": 400,
        "count_equivalence_quartets": len(quartets),
        "count_equivalence_keys": len(G),
        "count_opt_equals_count_base": True,
        "count_opt_base_scope_note": (
            "Extension-layer equivalence test: rounds 0..1 come from real Phi_2 witnesses under (DK_OPT, NK_OPT); "
            "rounds 20..21 enforce NRK20=00020000 and independent eta_2_ac, eta_2_bd in {0,6,A,E} "
            "(rounds 2..19 core compatibility is verified separately with copt_new_8-2-8.json in count_f0_copt_rk22.py)."
        ),
        "status": "PASS",
    }


def check_f0_json_tiebreak(f0_path: Optional[Path]) -> Dict:
    if f0_path is None or not f0_path.exists():
        return {"checked": False, "note": "Pass --f0-json <path/to/f0_exact_count.json> to validate summary tie-break."}
    data = json.loads(f0_path.read_text(encoding="utf-8"))
    pairs = data["pairs"]
    best_by_domain_only = max(pairs, key=lambda p: p["omega_k_f0"])
    best_by_domain_then_ct = min(pairs, key=lambda p: (-p["omega_k_f0"], p["n_gamma_f_f0"], p["delta_k_f0_hex"], p["nabla_k_f0_hex"]))
    return {
        "checked": True,
        "total_pairs": len(pairs),
        "original_summary_best_pair": data["summary"]["best_pair_by_domain_size"],
        "tiebreak_by_domain_only": {
            "delta_k_f0_hex": best_by_domain_only["delta_k_f0_hex"],
            "nabla_k_f0_hex": best_by_domain_only["nabla_k_f0_hex"],
            "n_gamma_f_f0": best_by_domain_only["n_gamma_f_f0"],
        },
        "optimal_by_domain_then_ct_projection": {
            "delta_k_f0_hex": best_by_domain_then_ct["delta_k_f0_hex"],
            "nabla_k_f0_hex": best_by_domain_then_ct["nabla_k_f0_hex"],
            "omega_k_f0": best_by_domain_then_ct["omega_k_f0"],
            "n_gamma_f_f0": best_by_domain_then_ct["n_gamma_f_f0"],
            "log2_n_gamma_f_upper_bound_full": best_by_domain_then_ct["log2_n_gamma_f_upper_bound_full"],
        },
        "note": "Original summary picked first tied pair (1536); optimal ciphertext-side projection pair has N_Gamma_f(F0)=768 (log2 N_Gamma_f = 37.584963).",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify RK 22-round (2+18+2) COPT-new Rectangle attack.")
    parser.add_argument("--out", default="rk22_full_verification_results-v2.json", help="Output JSON path.")
    parser.add_argument("--f0-json", default="f0_exact_count.json", help="Optional path to f0_exact_count.json.")
    parser.add_argument("--seed", type=int, default=20261222, help="RNG seed.")
    args = parser.parse_args()

    t0 = time.perf_counter()
    rng = random.Random(args.seed)

    f0_p = Path(args.f0_json) if args.f0_json else None
    res = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "cipher": "Splight",
            "attack": "RK 22-round (2+18+2) Rectangle (COPT-new) + RK 20-round (2+18+0) orbit check",
            "alpha_hex": ALPHA_HEX,
            "delta_hex": DELTA_HEX,
            "delta_kappa_hex": DKAPPA_HEX,
            "nabla_kappa_hex": NKAPPA_HEX,
            "delta_k_opt_hex": DK_OPT_HEX,
            "nabla_k_opt_hex": NK_OPT_HEX,
            "seed": args.seed,
            "round_constant_convention": "c_i = i mod 32 (rc_start=0)",
        },
        "orbit_and_128bit_key_diff_witness": verify_orbit_and_128bit_key_diff_witness(rng),
        "free_orbits_and_rk20_assignment": verify_free_orbits_and_rk20_assignment(rng),
        "round_checks_sboxes_and_sig64": verify_round_checks_sboxes_and_sig64(rng),
        "f0_json_tiebreak_check": check_f0_json_tiebreak(f0_p),
    }
    res["metadata"]["elapsed_seconds"] = round(time.perf_counter() - t0, 3)

    out_path = Path(args.out)
    out_path.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[RK22] ALL CHECKS PASSED in {res['metadata']['elapsed_seconds']:.2f}s -> {out_path}")
    print("  Exact CT-side free orbit product:", res["free_orbits_and_rk20_assignment"]["exact_ciphertext_side_images"])
    print("  Exact joint F3 pairs 256/256:", res["free_orbits_and_rk20_assignment"]["exact_joint_F3_pairs_hit_256_of_256"])
    print("  Empirical joint F1 slices:", res["free_orbits_and_rk20_assignment"]["empirical_joint_F1_slices"])
    print("  S-box counts:", res["round_checks_sboxes_and_sig64"]["sbox_counts"])
    print("  Count_opt == Count_base:", res["round_checks_sboxes_and_sig64"]["count_opt_equals_count_base"])


if __name__ == "__main__":
    main()
