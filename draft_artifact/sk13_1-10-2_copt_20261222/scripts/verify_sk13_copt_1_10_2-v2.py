
"""
Standalone pure-Python 3 verification script for Splight SK 13-round (1+10+2)
Rectangle key recovery (Section 4.1, plaintext-side 20-bit pre-guessing).

Primitives match Splight_implement/implement_py/enc.py
(SBOX_SPLIGHT_S3, round_shift=2, key_shift=1, key_sbox_positions=(3,7),
round_const_start=0 i.e. c_i = i mod 32, internal state order Xl || Xr).

Scope honesty:
- Performs full-structure (B = 2^20) tag bijection proof on round 0.
- Verifies extension layers (round 0, rounds 11-12) using boundary-planted
  upper/lower pairs under real 13-round key schedules (without brute-forcing
  the 2^-58 10-round core return event).
- Verifies full 13-round encryption/decryption invertibility, enc.py self-test,
  3-4-3_636.json upper/lower witness replay, backward key-schedule recursion,
  4-round master-key recovery, and empirical 68-bit subkey independence.

Outputs: sk13_verification_results-v2.json (in CWD or --out).
"""

from __future__ import annotations

import argparse
import itertools
import json
import random
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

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


def key_schedule(mk_nib: Sequence[int], nrounds: int = 32, rc_start: int = 0) -> List[List[int]]:
    k0, k1, k2, k3 = list(mk_nib[0:8]), list(mk_nib[8:16]), list(mk_nib[16:24]), list(mk_nib[24:32])
    rks: List[List[int]] = []
    for r in range(nrounds):
        nk0 = xor_nib(xor_nib(key_core(k0), k1), rc_nib(rc_start + r))
        k0, k1, k2, k3 = nk0, k2, k3, k0
        rks.append(k0[:])
    return rks


def inv_key_step(q_i: Sequence[int], q_im1: Sequence[int], i: int, rc_start: int = 0) -> List[int]:
    return xor_nib(xor_nib(q_i, key_core(q_im1)), rc_nib(rc_start + i))


def recover_mk_from_q0_q3(
    q0: Sequence[int], q1: Sequence[int], q2: Sequence[int], q3: Sequence[int], rc_start: int = 0
) -> List[int]:
    u0 = xor_nib(xor_nib(q3, key_core(q2)), rc_nib(rc_start + 3))
    v0 = xor_nib(xor_nib(q0, key_core(u0)), rc_nib(rc_start + 0))
    w0 = xor_nib(xor_nib(q1, key_core(q0)), rc_nib(rc_start + 1))
    t0 = xor_nib(xor_nib(q2, key_core(q1)), rc_nib(rc_start + 2))
    return u0 + v0 + w0 + t0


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
# Section 4.1 (SK 13-round 1+10+2) constants
# ------------------------------------------------------------------------------
ALPHA_HEX = "2000000022020200"
DELTA_HEX = "0020020000002000"
ALPHA = hex_to_nib(ALPHA_HEX, 16)
DELTA = hex_to_nib(DELTA_HEX, 16)
ALPHA_L, ALPHA_R = ALPHA[:8], ALPHA[8:]
DELTA_L, DELTA_R = DELTA[:8], DELTA[8:]

I0 = [0, 1, 2, 3, 6]
I0_OMITTED = [4, 5, 7]
I11 = [0, 2, 3, 6]
I11_OMITTED = [1, 4, 5, 7]
I12 = [0, 1, 2, 3, 4, 5, 6, 7]

T_B = [2, 2, 0, 2, 0, 2, 0, 0, 0, 0, 0]  # Xl_0 || Xr_0[4,5,7]
TAG0_TARGET_INT = 0x00200  # I0=[0,1,2,3,6], j=2 -> 2
T_F = [2, 0, 0, 0]  # Xr_13[2,3,5,7]


def pi_b(p: Sequence[int]) -> Tuple[int, ...]:
    return tuple(p[:8]) + (p[8 + 4], p[8 + 5], p[8 + 7])


def pi_f(c: Sequence[int]) -> Tuple[int, ...]:
    return (c[8 + 2], c[8 + 3], c[8 + 5], c[8 + 7])


def tau0_tag(p: Sequence[int], g0_5nib: Sequence[int]) -> int:
    l0 = H_func(p[:8])
    val = 0
    for idx, j in enumerate(I0):
        nib = SBOX[l0[j] ^ g0_5nib[idx]] ^ p[8 + j]
        val = (val << 4) | nib
    return val


def compat_keys_edge(l_u: int, l_v: int, target_diff: int) -> set:
    dx = l_u ^ l_v
    return {l_u ^ x for x in DDT[dx][target_diff]}


def check_ct_side_quartet(
    c_a: Sequence[int],
    c_b: Sequence[int],
    c_c: Sequence[int],
    c_d: Sequence[int],
) -> List[Tuple[Tuple[int, ...], Tuple[int, ...]]]:
    """Screen (a,c) and (b,d) through rounds 12 and 11; return list of (g11, g12)."""
    xl12_a, xl12_b, xl12_c, xl12_d = c_a[8:], c_b[8:], c_c[8:], c_d[8:]
    l12_a, l12_b, l12_c, l12_d = H_func(xl12_a), H_func(xl12_b), H_func(xl12_c), H_func(xl12_d)

    b12_ac = xor_nib(rotr(xor_nib(c_a[:8], c_c[:8]), 2), DELTA_L)
    b12_bd = xor_nib(rotr(xor_nib(c_b[:8], c_d[:8]), 2), DELTA_L)

    h12_sets: List[List[int]] = []
    for j in I12:
        s_ac = compat_keys_edge(l12_a[j], l12_c[j], b12_ac[j])
        if not s_ac:
            return []
        s_bd = compat_keys_edge(l12_b[j], l12_d[j], b12_bd[j])
        inter = sorted(s_ac & s_bd)
        if not inter:
            return []
        h12_sets.append(inter)

    results: List[Tuple[Tuple[int, ...], Tuple[int, ...]]] = []
    for g12 in itertools.product(*h12_sets):
        xl11_a = xor_nib(s_layer(xor_nib(l12_a, g12)), rotr(c_a[:8], 2))
        xl11_b = xor_nib(s_layer(xor_nib(l12_b, g12)), rotr(c_b[:8], 2))
        xl11_c = xor_nib(s_layer(xor_nib(l12_c, g12)), rotr(c_c[:8], 2))
        xl11_d = xor_nib(s_layer(xor_nib(l12_d, g12)), rotr(c_d[:8], 2))

        l11_a, l11_b, l11_c, l11_d = H_func(xl11_a), H_func(xl11_b), H_func(xl11_c), H_func(xl11_d)
        b11_ac = xor_nib(rotr(xor_nib(xl12_a, xl12_c), 2), DELTA_R)
        b11_bd = xor_nib(rotr(xor_nib(xl12_b, xl12_d), 2), DELTA_R)

        # Verify omitted positions auto 0->0
        if any(
            b11_ac[j] != 0 or b11_bd[j] != 0 or (l11_a[j] ^ l11_c[j]) != 0 or (l11_b[j] ^ l11_d[j]) != 0
            for j in I11_OMITTED
        ):
            continue

        h11_sets: List[List[int]] = []
        ok = True
        for j in I11:
            s_ac = compat_keys_edge(l11_a[j], l11_c[j], b11_ac[j])
            if not s_ac:
                ok = False
                break
            s_bd = compat_keys_edge(l11_b[j], l11_d[j], b11_bd[j])
            inter = sorted(s_ac & s_bd)
            if not inter:
                ok = False
                break
            h11_sets.append(inter)
        if not ok:
            continue
        for g11 in itertools.product(*h11_sets):
            results.append((g11, g12))
    return results


# ------------------------------------------------------------------------------
# Verification steps
# ------------------------------------------------------------------------------
def verify_primitives_and_witnesses(rng: random.Random) -> Dict:
    pt = hex_to_nib("0123456789ABCDEF", 16)
    mk = hex_to_nib("0123456789ABCDEF0123456789ABCDEF", 32)
    rks = key_schedule(mk, 32, 0)
    st = enc_rounds(pt, rks, 0, 32)
    assert nib_to_hex(st[8:] + st[:8]) == "1A6CC67730856F30"
    assert dec_rounds(st, rks, 0, 32) == pt

    # Full 13-round invertibility check
    for _ in range(50):
        p = [rng.randint(0, 15) for _ in range(16)]
        k = [rng.randint(0, 15) for _ in range(32)]
        rk13 = key_schedule(k, 13, 0)
        assert dec_rounds(enc_rounds(p, rk13, 0, 13), rk13, 0, 13) == p

    # 3-4-3_636.json witnesses (upper offset=0, lower offset=7)
    rks_u = key_schedule(hex_to_nib("BC1B49F97DC9EB72B174DF47A3F6D44E", 32), 32, 0)
    assert nib_to_hex(enc_rounds(hex_to_nib("15F3C027FBD63A80", 16), rks_u, 0, 3)) == "F9CA9DD917552A42"
    assert nib_to_hex(enc_rounds(hex_to_nib("35F3C027D9D43880", 16), rks_u, 0, 3)) == "FBCA9DD917552A42"
    rks_l = key_schedule(hex_to_nib("8438452050796D88020C896900FC8714", 32), 32, 0)
    assert nib_to_hex(enc_rounds(hex_to_nib("6A7CADEE256AE46B", 16), rks_l, 7, 3)) == "106D024660891BF3"
    assert nib_to_hex(enc_rounds(hex_to_nib("6A7CADEE256AE469", 16), rks_l, 7, 3)) == "104D004660893BF3"

    in0, deps0 = count_inner_sboxes(I0)
    in11, deps11 = count_inner_sboxes(I11)
    in12, deps12 = count_inner_sboxes(I12)
    return {
        "enc_py_selftest": "PASS",
        "enc_dec_13r_roundtrip_50": "PASS",
        "copt_343_upper_witness": "PASS",
        "copt_343_lower_witness": "PASS",
        "sbox_counts": {
            "round0_tag_outer_per_record": len(I0),
            "round0_inner_deps_for_I0": {"count": in0, "positions": deps0},
            "round12_per_track": in12 + len(I12),
            "round12_4track_full_eval": 4 * (in12 + len(I12)),
            "round11_inner_deps_for_I11": {"count": in11, "positions": deps11},
            "round11_per_track": in11 + len(I11),
            "round11_4track_full_eval": 4 * (in11 + len(I11)),
        },
    }


def verify_round0_mask_and_full_tag_bijection(rng: random.Random) -> Dict:
    mk = [rng.randint(0, 15) for _ in range(32)]
    rks = key_schedule(mk, 13, 0)
    g0 = [rks[0][j] for j in I0]

    # Exact full-structure (B = 2^20) bijection test
    xl0_fixed = [rng.randint(0, 15) for _ in range(8)]
    l0 = H_func(xl0_fixed)
    base_s = [SBOX[l0[j] ^ g0[idx]] for idx, j in enumerate(I0)]
    seen = bytearray(1 << 20)
    unique_count = 0
    for x in range(1 << 20):
        t = (
            ((base_s[0] ^ ((x >> 16) & 0xF)) << 16)
            | ((base_s[1] ^ ((x >> 12) & 0xF)) << 12)
            | ((base_s[2] ^ ((x >> 8) & 0xF)) << 8)
            | ((base_s[3] ^ ((x >> 4) & 0xF)) << 4)
            | (base_s[4] ^ (x & 0xF))
        )
        if not seen[t]:
            seen[t] = 1
            unique_count += 1
    assert unique_count == (1 << 20)

    # Exact partner coverage and iff equivalence across 2000 random plaintexts
    trials = 2000
    for _ in range(trials):
        p_a = [rng.randint(0, 15) for _ in range(16)]
        x1_a = enc_rounds(p_a, rks, 0, 1)
        x1_b = xor_nib(x1_a, ALPHA)
        p_b = dec_rounds(x1_b, rks, 0, 1)

        assert xor_nib(p_a[:8], p_b[:8]) == ALPHA_R
        for j in I0_OMITTED:
            assert p_a[8 + j] == p_b[8 + j]
        assert xor_nib(list(pi_b(p_a)), list(pi_b(p_b))) == T_B
        assert (tau0_tag(p_a, g0) ^ tau0_tag(p_b, g0)) == TAG0_TARGET_INT

        l0_a, l0_b = H_func(p_a[:8]), H_func(p_b[:8])
        for j in I0_OMITTED:
            assert l0_a[j] == l0_b[j]

        # Negative test: corrupt one nibble in I0
        p_bad = p_b[:]
        bad_j = rng.choice(I0)
        p_bad[8 + bad_j] ^= rng.randint(1, 15)
        assert (tau0_tag(p_a, g0) ^ tau0_tag(p_bad, g0)) != TAG0_TARGET_INT
        assert xor_nib(x1_a, enc_rounds(p_bad, rks, 0, 1)) != ALPHA

    return {
        "full_structure_size": 1 << 20,
        "full_structure_tag_bijection_unique": unique_count,
        "exact_partner_and_iff_trials": trials,
        "status": "PASS",
    }


def verify_extension_boundaries_and_recovery(rng: random.Random) -> Dict:
    """
    Tests both boundary extensions and the full key-schedule recovery equations
    using real 13-round key schedules and boundary-planted upper/lower pairs
    (does NOT brute-force the 2^-58 10-round core return event).
    """
    trials = 300
    min_ct_cands = 10**9
    max_ct_cands = 0
    sum_ct_cands = 0
    for _ in range(trials):
        mk = [rng.randint(0, 15) for _ in range(32)]
        rks = key_schedule(mk, 13, 0)
        g0_true = tuple(rks[0][j] for j in I0)
        g11_true = tuple(rks[11][j] for j in I11)
        g12_true = tuple(rks[12][j] for j in I12)

        # Upper boundary pairs: X1^(a)^X1^(b) = ALPHA, X1^(c)^X1^(d) = ALPHA
        x1_a = [rng.randint(0, 15) for _ in range(16)]
        x1_b = xor_nib(x1_a, ALPHA)
        x1_c = [rng.randint(0, 15) for _ in range(16)]
        x1_d = xor_nib(x1_c, ALPHA)
        p_a = dec_rounds(x1_a, rks, 0, 1)
        p_b = dec_rounds(x1_b, rks, 0, 1)
        p_c = dec_rounds(x1_c, rks, 0, 1)
        p_d = dec_rounds(x1_d, rks, 0, 1)

        assert xor_nib(list(pi_b(p_a)), list(pi_b(p_b))) == T_B
        assert xor_nib(list(pi_b(p_c)), list(pi_b(p_d))) == T_B
        assert (tau0_tag(p_a, g0_true) ^ tau0_tag(p_b, g0_true)) == TAG0_TARGET_INT
        assert (tau0_tag(p_c, g0_true) ^ tau0_tag(p_d, g0_true)) == TAG0_TARGET_INT

        # Lower boundary pairs: X11^(a)^X11^(c) = DELTA, X11^(b)^X11^(d) = DELTA
        x11_a = [rng.randint(0, 15) for _ in range(16)]
        x11_c = xor_nib(x11_a, DELTA)
        x11_b = [rng.randint(0, 15) for _ in range(16)]
        x11_d = xor_nib(x11_b, DELTA)
        c_a = enc_rounds(x11_a, rks, 11, 2)
        c_b = enc_rounds(x11_b, rks, 11, 2)
        c_c = enc_rounds(x11_c, rks, 11, 2)
        c_d = enc_rounds(x11_d, rks, 11, 2)

        assert xor_nib(list(pi_f(c_a)), list(pi_f(c_c))) == T_F
        assert xor_nib(list(pi_f(c_b)), list(pi_f(c_d))) == T_F
        # Verify fixed nibble Xr_13[2] == 2 (and positions 3,5,7 == 0)
        for u_c, v_c in ((c_a, c_c), (c_b, c_d)):
            dxr13 = xor_nib(u_c[8:], v_c[8:])
            assert dxr13[2] == 2 and dxr13[3] == 0 and dxr13[5] == 0 and dxr13[7] == 0

        cands = check_ct_side_quartet(c_a, c_b, c_c, c_d)
        assert (g11_true, g12_true) in cands
        n_cands = len(cands)
        min_ct_cands = min(min_ct_cands, n_cands)
        max_ct_cands = max(max_ct_cands, n_cands)
        sum_ct_cands += n_cands

        # Backward recursion Q_{i-4} = Q_i ^ G(Q_{i-1}) ^ c_i and 4-round recovery
        q11 = [0] * 8
        for idx, j in enumerate(I11):
            q11[j] = g11_true[idx]
        for j in I11_OMITTED:
            q11[j] = rks[11][j]
        qh = {12: list(g12_true), 11: q11, 10: list(rks[10]), 9: list(rks[9])}
        for i in range(12, 3, -1):
            qh[i - 4] = inv_key_step(qh[i], qh[i - 1], i, 0)
        assert tuple(qh[0][j] for j in I0) == g0_true
        assert recover_mk_from_q0_q3(qh[0], qh[1], qh[2], qh[3], 0) == mk

    # Verify wrong-g0 tag rejection and wrong-g12/g11 screening rejection
    mk = [rng.randint(0, 15) for _ in range(32)]
    rks = key_schedule(mk, 13, 0)
    g0_true = tuple(rks[0][j] for j in I0)
    g11_true = tuple(rks[11][j] for j in I11)
    g12_true = tuple(rks[12][j] for j in I12)
    x1_a = [rng.randint(0, 15) for _ in range(16)]
    p_a, p_b = dec_rounds(x1_a, rks, 0, 1), dec_rounds(xor_nib(x1_a, ALPHA), rks, 0, 1)
    wrong_g0_pass = 0
    for k0_try in range(16):
        if k0_try == g0_true[0]:
            continue
        g0_w = (k0_try,) + g0_true[1:]
        if (tau0_tag(p_a, g0_w) ^ tau0_tag(p_b, g0_w)) == TAG0_TARGET_INT:
            wrong_g0_pass += 1

    # Empirical false-positive check on random 32-bit-mask-passing ciphertext quartets
    rand_survivors = 0
    rand_trials = 3000
    for _ in range(rand_trials):
        c_a = [rng.randint(0, 15) for _ in range(16)]
        c_b = [rng.randint(0, 15) for _ in range(16)]
        c_c = [rng.randint(0, 15) for _ in range(16)]
        c_d = [rng.randint(0, 15) for _ in range(16)]
        for pos, tgt in zip((2, 3, 5, 7), T_F):
            c_c[8 + pos] = c_a[8 + pos] ^ tgt
            c_d[8 + pos] = c_b[8 + pos] ^ tgt
        rand_survivors += len(check_ct_side_quartet(c_a, c_b, c_c, c_d))

    return {
        "boundary_planted_trials": trials,
        "upper_pair_accept_rate": f"{trials}/{trials}",
        "lower_pair_true_key_hit_rate": f"{trials}/{trials}",
        "lower_pair_candidates_per_valid_quartet": {
            "min": min_ct_cands,
            "max": max_ct_cands,
            "mean": round(sum_ct_cands / trials, 2),
        },
        "backward_key_recovery_match": f"{trials}/{trials}",
        "single_nibble_wrong_g0_pass_out_of_15": wrong_g0_pass,
        "random_mask_passing_quartet_trials": rand_trials,
        "random_quartet_survivors": rand_survivors,
        "expected_survivors_per_random_quartet": "2^-48",
        "scope_note": "Tests extension layers separately under real 13r key schedules; does not brute-force the 2^-58 10-round core return event.",
        "status": "PASS",
    }


def verify_68bit_key_independence(rng: random.Random) -> Dict:
    targets = [(0, j) for j in I0] + [(11, j) for j in I11] + [(12, j) for j in I12]
    orbit_targets: Dict[int, List[Tuple[int, int]]] = {0: [], 1: [], 2: [], 3: []}
    for r, j in targets:
        orbit_targets[(r + 1 + j) % 4].append((r, j))
    for orb, lst in orbit_targets.items():
        assert 4 * len(lst) <= 32

    fixed_checks = []
    for _ in range(3):
        q12 = [rng.randint(0, 15) for _ in range(8)]
        q11_fix = {j: rng.randint(0, 15) for j in I11}
        nibble_seen = [set() for _ in I0]
        pair_seen = set()
        for _ in range(4000):
            q11 = [q11_fix[j] if j in q11_fix else rng.randint(0, 15) for j in range(8)]
            q10 = [rng.randint(0, 15) for _ in range(8)]
            q9 = [rng.randint(0, 15) for _ in range(8)]
            qh = {12: q12, 11: q11, 10: q10, 9: q9}
            for i in range(12, 3, -1):
                qh[i - 4] = inv_key_step(qh[i], qh[i - 1], i, 0)
            q0 = qh[0]
            for idx, j in enumerate(I0):
                nibble_seen[idx].add(q0[j])
            pair_seen.add((q0[0], q0[1]))
        assert all(len(s) == 16 for s in nibble_seen)
        assert len(pair_seen) == 256
        fixed_checks.append(
            {
                "fixed_rk12": nib_to_hex(q12),
                "fixed_rk11_I11": {str(k): f"{v:X}" for k, v in q11_fix.items()},
                "rk0_I0_per_nibble_hit_counts": [len(s) for s in nibble_seen],
                "rk0_0_1_pair_hit_count": len(pair_seen),
            }
        )

    return {
        "total_target_nibbles": len(targets),
        "total_target_bits": 4 * len(targets),
        "orbit_decomposition": {
            f"F{orb}": {"nibble_count": len(lst), "bits": 4 * len(lst), "positions": lst}
            for orb, lst in orbit_targets.items()
        },
        "fixed_ciphertext_key_sampling_checks": fixed_checks,
        "scope_note": (
            "Each mod-4 orbit holds 32 master-key bits and at most 20 target bits; "
            "all tested fixed (RK_11[I_11], RK_12) slices achieve full per-nibble and pair coverage on RK_0[I_0]. "
            "Provides structural and empirical evidence against a deterministic bridge (formal SMT UNSAT check optional)."
        ),
        "status": "PASS",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify SK 13-round (1+10+2) Rectangle attack.")
    parser.add_argument("--out", default="sk13_verification_results-v2.json", help="Output JSON path.")
    parser.add_argument("--seed", type=int, default=20261222, help="RNG seed.")
    args = parser.parse_args()

    t0 = time.perf_counter()
    rng = random.Random(args.seed)

    res = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "cipher": "Splight",
            "attack": "SK 13-round (1+10+2) Rectangle with 20-bit plaintext pre-guessing",
            "alpha_hex": ALPHA_HEX,
            "delta_hex": DELTA_HEX,
            "seed": args.seed,
            "round_constant_convention": "c_i = i mod 32 (rc_start=0)",
        },
        "primitives_and_witnesses": verify_primitives_and_witnesses(rng),
        "round0_mask_and_full_tag_bijection": verify_round0_mask_and_full_tag_bijection(rng),
        "extension_boundaries_and_recovery": verify_extension_boundaries_and_recovery(rng),
        "key_68bit_independence": verify_68bit_key_independence(rng),
    }
    res["metadata"]["elapsed_seconds"] = round(time.perf_counter() - t0, 3)

    out_path = Path(args.out)
    out_path.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[SK13] ALL CHECKS PASSED in {res['metadata']['elapsed_seconds']:.2f}s -> {out_path}")
    print(json.dumps(res["primitives_and_witnesses"]["sbox_counts"], indent=2))
    print("  Full 2^20 tag bijection:", res["round0_mask_and_full_tag_bijection"]["full_structure_tag_bijection_unique"])
    print("  Boundary planted trials:", res["extension_boundaries_and_recovery"]["lower_pair_true_key_hit_rate"])
    print("  CT candidates/valid quartet:", res["extension_boundaries_and_recovery"]["lower_pair_candidates_per_valid_quartet"])
    print("  Random quartet survivors:", res["extension_boundaries_and_recovery"]["random_quartet_survivors"])
    print("  Orbit bits:", {k: v["bits"] for k, v in res["key_68bit_independence"]["orbit_decomposition"].items()})


if __name__ == "__main__":
    main()
