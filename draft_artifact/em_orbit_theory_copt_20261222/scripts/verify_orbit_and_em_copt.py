#!/usr/bin/env python3
"""
Exact verification & artifact generation for:
1. Splight key-schedule mod-4 orbit decomposition (all 4 orbits, 32 rounds, fwd & bwd).
2. COPT-new 18-round RK (8,2,8) Em 2-round exact conditional probability r(theta):
   - Method A: 16-bit local group counting tables n8(u,v;theta) and n9(u,v)
   - Method B: 4-bit DDT x generalized-FBCT 2-variable contraction W_theta(d,v) * J(d,v)
   - Method C: Direct 64-bit 2-round Monte Carlo cross-check
3. Exact lossless distribution pi(theta) of theta = RK_8^(a)[5] (18r coords) / RK_10^(a)[5] (22r coords):
   - Case 3a: 22-round attack coordinates (core rounds 2..19, orbit F_0, all 32 master key diff pairs)
   - Case 3b: Standalone 18-round distinguisher coordinates (rounds 0..17, orbit F_2, fixed Delta_kappa & Nabla_kappa)
4. SK 10-round (3,4,3) 4-round Em Markov factor-graph contraction re-verification (7-var -> 3-var).

Pure Python 3 standard library only.
"""

from __future__ import annotations

import json
import math
import random
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

# Splight S-box (S3)
S = (
    0xA, 0xD, 0xC, 0xF,
    0x9, 0xE, 0x1, 0x0,
    0x7, 0x2, 0x5, 0x4,
    0x3, 0x6, 0xB, 0x8,
)
S_INV = tuple(S.index(v) for v in range(16))

# COPT-new 8-2-8_636 key-schedule differences (frozen source: copt_new_8-2-8.json)
DELTA_KAPPA_HEX = "00000020000002000000200000020000"
NABLA_KAPPA_HEX = "00C0004000000C004000800000020006"

UPPER_KS_HEX = [
    "00000020000002000000200000020000",  # t=0
    "00000000000020000002000000000020",  # t=1
    "00002000000200000000002000000000",  # t=2
    "00000000000000200000000000002000",  # t=3
    "00000020000000000000200000000000",  # t=4
    "00000200000020000000000000000020",  # t=5
    "00000000000000000000002000000200",  # t=6
    "00000000000000200000020000000000",  # t=7
    "00000020000002000000000000000000",  # t=8
]

LOWER_KS_HEX = [
    "00C0004000000C004000800000020006",  # t=0
    "0C000800400080000002000600C00040",  # t=1
    "800000000002000600C000400C000800",  # t=2
    "0002000E00C000400C00080080000000",  # t=3
    "002000800C000800800000000002000E",  # t=4
    "0E000000800000000002000E00200080",  # t=5
    "600000000002000E002000800E000000",  # t=6
    "00020008002000800E00000060000000",  # t=7
    "000000000E0000006000000000020008",  # t=8
    "0E000000600000000002000800000000",  # t=9
    "8000000000020008000000000E000000",  # t=10
    "00020000000000000E00000080000000",  # t=11
    "006000000E0000008000000000020000",  # t=12
    "08000000800000000002000000600000",  # t=13
    "00000000000200000060000008000000",  # t=14
    "00020000006000000800000000000000",  # t=15
    "00800000080000000000000000020000",  # t=16
    "00000000000000000002000000800000",  # t=17
    "00000000000200000080000000000000",  # t=18
]


def hex_to_nibs(h: str) -> list[int]:
    return [int(c, 16) for c in h]


def nibs_to_hex(nibs) -> str:
    return "".join(f"{x:X}" for x in nibs)


def shi_left(x: list[int], s: int) -> list[int]:
    return [x[(j + s) % 8] for j in range(8)]


def shi_right(x: list[int], s: int) -> list[int]:
    return [x[(j - s) % 8] for j in range(8)]


def ks_round_full(ks: list[int], i: int) -> list[int]:
    k0, k1, k2, k3 = ks[0:8], ks[8:16], ks[16:24], ks[24:32]
    g = k0[:]
    g[3] = S[g[3]]
    g[7] = S[g[7]]
    g = shi_left(g, 1)
    rc = i % 32
    c_nib = [0, 0, 0, 0, 0, 0, (rc >> 4) & 0xF, rc & 0xF]
    nk0 = [g[j] ^ k1[j] ^ c_nib[j] for j in range(8)]
    return nk0 + k2 + k3 + k0


def extract_orbit(ks: list[int], i: int, m: int) -> tuple[int, ...]:
    out = []
    for b in range(4):
        j0 = (m - i - b) % 4
        out.append(ks[8 * b + j0])
        out.append(ks[8 * b + j0 + 4])
    return tuple(out)


def orbit_step_fwd(st: tuple[int, ...], i: int, m: int) -> tuple[int, ...]:
    a0, a1, b0, b1, c0, c1, d0, d1 = st
    rc = i % 32
    r = (m - i) % 4
    if r == 0:
        return (a1 ^ b0, a0 ^ b1 ^ (rc & 0xF), c0, c1, d0, d1, a0, a1)
    if r == 3:
        return (S[a0] ^ b0, S[a1] ^ b1 ^ ((rc >> 4) & 0x1), c0, c1, d0, d1, a0, a1)
    return (a0 ^ b0, a1 ^ b1, c0, c1, d0, d1, a0, a1)


def orbit_step_bwd(st_next: tuple[int, ...], i: int, m: int) -> tuple[int, ...]:
    na0, na1, c0, c1, d0, d1, a0, a1 = st_next
    rc = i % 32
    r = (m - i) % 4
    if r == 0:
        return (a0, a1, na0 ^ a1, na1 ^ a0 ^ (rc & 0xF), c0, c1, d0, d1)
    if r == 3:
        return (a0, a1, na0 ^ S[a0], na1 ^ S[a1] ^ ((rc >> 4) & 0x1), c0, c1, d0, d1)
    return (a0, a1, na0 ^ a0, na1 ^ a1, c0, c1, d0, d1)


def verify_orbit_decomposition() -> dict:
    rng = random.Random(20261222)
    trials = 500
    for _ in range(trials):
        ks0 = [rng.randrange(16) for _ in range(32)]
        ks = ks0[:]
        orbs = [extract_orbit(ks0, 0, m) for m in range(4)]
        history = [orbs[:]]
        for i in range(32):
            ks = ks_round_full(ks, i)
            orbs = [orbit_step_fwd(orbs[m], i, m) for m in range(4)]
            for m in range(4):
                assert orbs[m] == extract_orbit(ks, i + 1, m)
            history.append(orbs[:])
        # Verify exact inverse across all 32 rounds
        cur = history[-1][:]
        for i in range(31, -1, -1):
            cur = [orbit_step_bwd(cur[m], i, m) for m in range(4)]
            for m in range(4):
                assert cur[m] == history[i][m]

    # Verify all non-zero diffs of COPT-new 8-2-8 lie strictly in one orbit:
    # In 18r coords (start=0): orbit F_2; in 22r coords (start=2): orbit F_0.
    for start_round, expected_m in [(0, 2), (2, 0)]:
        for t, h in enumerate(UPPER_KS_HEX):
            ks = hex_to_nibs(h)
            for m in range(4):
                if m != expected_m:
                    assert all(v == 0 for v in extract_orbit(ks, start_round + t, m))
        for t, h in enumerate(LOWER_KS_HEX):
            ks = hex_to_nibs(h)
            for m in range(4):
                if m != expected_m:
                    assert all(v == 0 for v in extract_orbit(ks, start_round + t, m))

    # Verify target subkey nibble orbit assignments for SK 13r (1+10+2) and RK 22r (2+18+2)
    sk13_pos = [(0, j) for j in (0, 1, 2, 3, 6)] + [(11, j) for j in (0, 2, 3, 6)] + [(12, j) for j in range(8)]
    sk13_orbits = {f"F{m}": [[i, j] for (i, j) in sk13_pos if (i + 1 + j) % 4 == m] for m in range(4)}

    rk22_pos = (
        [(0, j) for j in (0, 2, 3, 4, 6, 7)]
        + [(1, j) for j in (2, 6)]
        + [(20, j) for j in (0, 2, 3)]
        + [(21, j) for j in (0, 1, 2, 3, 4, 6, 7)]
    )
    rk22_orbits = {f"F{m}": [[i, j] for (i, j) in rk22_pos if (i + 1 + j) % 4 == m] for m in range(4)}

    return {
        "status": "PASS",
        "random_master_keys_tested": trials,
        "rounds_checked_fwd_and_bwd": 32,
        "copt_rk18_diff_isolation": {
            "standalone_18r_coords_orbit": "F2",
            "attack_22r_coords_orbit": "F0",
            "other_three_orbits_identically_zero": True,
        },
        "sk13_target_nibble_orbits": {k: {"count": len(v), "bits": 4 * len(v), "positions": v} for k, v in sk13_orbits.items()},
        "rk22_target_nibble_orbits": {k: {"count": len(v), "bits": 4 * len(v), "positions": v} for k, v in rk22_orbits.items()},
    }


def L_half(y: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    y0, y1, y2, y3 = y
    return (y0 ^ y2 ^ y3, y0, y1 ^ y2, y0 ^ y2)


def f_half(x: tuple[int, int, int, int], k: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    y = (S[x[0]], S[x[1]], S[x[2]], S[x[3]])
    l = L_half(y)
    return (S[l[0] ^ k[0]], S[l[1] ^ k[1]], S[l[2] ^ k[2]], S[l[3] ^ k[3]])


def L_branch(y: list[int]) -> list[int]:
    out = [0] * 8
    for off in (0, 4):
        y0, y1, y2, y3 = y[off:off + 4]
        out[off + 0] = y0 ^ y2 ^ y3
        out[off + 1] = y0
        out[off + 2] = y1 ^ y2
        out[off + 3] = y0 ^ y2
    return out


def F_full(xl: list[int], rk: list[int]) -> list[int]:
    y = [S[v] for v in xl]
    l = L_branch(y)
    return [S[l[j] ^ rk[j]] for j in range(8)]


def enc_round(xl: list[int], xr: list[int], rk: list[int]) -> tuple[list[int], list[int]]:
    f = F_full(xl, rk)
    nxl = shi_left([f[j] ^ xr[j] for j in range(8)], 2)
    return nxl, xl[:]


def dec_round(xl: list[int], xr: list[int], rk: list[int]) -> tuple[list[int], list[int]]:
    old_xl = xr[:]
    f = F_full(old_xl, rk)
    tmp = shi_right(xl, 2)
    old_xr = [tmp[j] ^ f[j] for j in range(8)]
    return old_xl, old_xr


def compute_rk18_copt_em_exact() -> dict:
    # Build DDT and generalized 4-tuple table N_S(A, B; e) using S_INV (16^3 updates)
    ddt = [[0] * 16 for _ in range(16)]
    for x in range(16):
        sx = S[x]
        for a in range(16):
            ddt[a][sx ^ S[x ^ a]] += 1

    N_S = [[[0] * 16 for _ in range(16)] for _ in range(16)]
    for A in range(16):
        for B in range(16):
            for z in range(16):
                target_out = S[z] ^ S[z ^ A] ^ S[z ^ B]
                z3 = S_INV[target_out]
                e = z3 ^ z ^ A ^ B
                N_S[A][B][e] += 1

    # Verify N_S against direct definition on a sample
    for A in (0, 2, 6, 0xE):
        for B in (0, 4, 8, 0xA):
            for e in (0, 1, 5, 0xC):
                direct = sum(1 for z in range(16) if (S[z] ^ S[z ^ A] ^ S[z ^ B] ^ S[z ^ A ^ B ^ e]) == 0)
                assert N_S[A][B][e] == direct

    # Method B: 2-variable contraction W_theta(d, v) * J(d, v)
    # COPT-new RK 18r Em parameters:
    #   Round 8 grp 1: A1 = (2, 0, 0, 0), theta = RK_8^(a)[5] (local nibble 1 of grp 1)
    #   Round 9 grp 0: B0 = (0, 0, 0, 2), tau9_0 = (8, 0, 0, 0)
    C_mat = [[sum(ddt[d][u] * ddt[u][p] for u in range(16)) for p in range(16)] for d in range(16)]

    G_mat = [[0] * 16 for _ in range(16)]
    for v in range(16):
        for p in range(16):
            s = 0
            for z in range(16):
                dv = S[z] ^ S[z ^ v]
                d2 = S[z] ^ S[z ^ 2]
                e = S[z] ^ S[z ^ v] ^ S[z ^ 2] ^ S[z ^ v ^ 2]
                s += N_S[p ^ dv][d2 ^ 8][e]
            G_mat[v][p] = s

    J_mat = [[sum(C_mat[d][p] * G_mat[v][p] for p in range(16)) for v in range(16)] for d in range(16)]

    num_method_b = []
    for theta in range(16):
        W = [[0] * 16 for _ in range(16)]
        for t in range(16):
            d = S[t] ^ S[t ^ 2]
            st = S[t]
            v = S[st ^ theta] ^ S[st ^ d ^ theta]
            W[d][v] += 1
        num = sum(W[d][v] * J_mat[d][v] for d in range(16) for v in range(16))
        num_method_b.append(num)

    # Uniform average via 4-term DDT sum (d in {2, 6, 8, E} where DDT(2, d) = 4)
    uniform_d_terms = {}
    for d in range(16):
        if ddt[2][d]:
            term = ddt[2][d] * sum(ddt[d][v] * J_mat[d][v] for v in range(16))
            uniform_d_terms[f"{d:X}"] = term
    uniform_num_2_24 = sum(uniform_d_terms.values())
    assert uniform_num_2_24 == sum(num_method_b)

    # Method A: Full 16-bit local group counting tables n8(u,v;theta) and n9(u,v)
    n9 = {}
    for u in range(16):
        for v in range(16):
            cnt = 0
            for t2 in range(16):
                du = S[t2] ^ S[t2 ^ u]
                for t3 in range(16):
                    dv = S[t3] ^ S[t3 ^ v]
                    d2 = S[t3] ^ S[t3 ^ 2]
                    ep = S[t3] ^ S[t3 ^ v] ^ S[t3 ^ 2] ^ S[t3 ^ v ^ 2]
                    cnt += N_S[du ^ dv][d2 ^ 8][ep]
            n9[(u, v)] = cnt * 16

    # Direct 2^16 check of n9 independence of K9 on 2 keys x 4 (u,v) points
    for k9 in [(0, 0, 0, 0), (0xB, 4, 9, 2)]:
        k9p = (k9[0] ^ 8, k9[1], k9[2], k9[3])
        for (u, v) in [(0, 0), (2, 6), (8, 0xE), (0xD, 5)]:
            direct = 0
            for y in range(65536):
                yy = ((y >> 12) & 15, (y >> 8) & 15, (y >> 4) & 15, y & 15)
                yb = (yy[0], yy[1], yy[2] ^ u, yy[3] ^ v)
                yc = (yy[0], yy[1], yy[2], yy[3] ^ 2)
                yd = (yy[0], yy[1], yy[2] ^ u, yy[3] ^ v ^ 2)
                fa, fb = f_half(yy, k9), f_half(yb, k9)
                fc, fd = f_half(yc, k9p), f_half(yd, k9p)
                if fa[0] ^ fb[0] ^ fc[0] ^ fd[0] == 0 and fa[1] ^ fb[1] ^ fc[1] ^ fd[1] == 0 and fa[2] ^ fb[2] ^ fc[2] ^ fd[2] == 0 and fa[3] ^ fb[3] ^ fc[3] ^ fd[3] == 0:
                    direct += 1
            assert direct == n9[(u, v)]

    num_method_a = []
    for theta in range(16):
        # Verify also independence of k8[0] (=RK_8[4]) for theta=0 and theta=5
        k0_checks = [0, 7] if theta in (0, 5) else [0]
        vals_k0 = []
        for k0 in k0_checks:
            n8 = defaultdict(int)
            k8 = (k0, theta, 0, 0)
            for x in range(65536):
                xx = ((x >> 12) & 15, (x >> 8) & 15, (x >> 4) & 15, x & 15)
                xb = (xx[0] ^ 2, xx[1], xx[2], xx[3])
                fa, fb = f_half(xx, k8), f_half(xb, k8)
                n8[(fa[0] ^ fb[0], fa[1] ^ fb[1])] += 1
            s = sum(n8[uv] * n9[uv] for uv in n8)
            assert s % (1 << 12) == 0
            vals_k0.append(s >> 12)  # normalized to denominator 2^20
        assert len(set(vals_k0)) == 1
        num_method_a.append(vals_k0[0])

    assert num_method_a == num_method_b
    # Verify symmetry r(theta ^ 8) == r(theta)
    for theta in range(8):
        assert num_method_b[theta] == num_method_b[theta ^ 8]

    # Method C: Direct 64-bit 2-round Monte Carlo (uniform random K8, K9)
    rng = random.Random(20261222)
    A_full = hex_to_nibs("0000200000000000")
    B_full = hex_to_nibs("0000000000020000")
    nRK8 = hex_to_nibs("0E000000")
    nRK9 = hex_to_nibs("80000000")
    mc_trials = 200000
    mc_hits = 0
    for _ in range(mc_trials):
        pa = [rng.randrange(16) for _ in range(16)]
        pb = [pa[i] ^ A_full[i] for i in range(16)]
        k8a = [rng.randrange(16) for _ in range(8)]
        k9a = [rng.randrange(16) for _ in range(8)]
        k8c = [k8a[i] ^ nRK8[i] for i in range(8)]
        k9c = [k9a[i] ^ nRK9[i] for i in range(8)]
        ca0, ca1 = enc_round(*enc_round(pa[:8], pa[8:], k8a), k9a)
        cb0, cb1 = enc_round(*enc_round(pb[:8], pb[8:], k8a), k9a)
        ca = ca0 + ca1
        cb = cb0 + cb1
        cc = [ca[i] ^ B_full[i] for i in range(16)]
        cd = [cb[i] ^ B_full[i] for i in range(16)]
        pc0, pc1 = dec_round(*dec_round(cc[:8], cc[8:], k9c), k8c)
        pd0, pd1 = dec_round(*dec_round(cd[:8], cd[8:], k9c), k8c)
        pc = pc0 + pc1
        pd = pd0 + pd1
        if all((pc[i] ^ pd[i]) == A_full[i] for i in range(16)):
            mc_hits += 1

    rbar = Fraction(uniform_num_2_24, 1 << 24)
    p_obs = mc_hits / mc_trials
    z_mc = (mc_hits - mc_trials * float(rbar)) / math.sqrt(mc_trials * float(rbar) * (1.0 - float(rbar)))

    per_theta = []
    for theta in range(16):
        frac = Fraction(num_method_b[theta], 1 << 20)
        per_theta.append({
            "theta_hex": f"{theta:X}",
            "num_over_2_20": num_method_b[theta],
            "reduced_fraction": f"{frac.numerator}/{frac.denominator}",
            "probability": float(frac),
            "minus_log2": -math.log2(float(frac)),
        })

    return {
        "status": "PASS",
        "boundaries": {
            "delta_X8": "0000200000000000",
            "nabla_X10": "0000000000020000",
            "delta_RK8": "00000000",
            "delta_RK9": "00000000",
            "nabla_RK8": "0E000000",
            "nabla_RK9": "80000000",
            "effective_key_nibble": "theta = RK_8^(a)[5] (18r coords) = RK_10^(a)[5] (22r coords)",
        },
        "method_a_matches_method_b_all_16": True,
        "symmetry_theta_xor_8": True,
        "independent_of_RK8_4_and_K9": True,
        "per_theta": per_theta,
        "uniform_d_terms_over_2_24": uniform_d_terms,
        "uniform_average": {
            "num_over_2_24": uniform_num_2_24,
            "reduced_fraction": f"{rbar.numerator}/{rbar.denominator}",
            "probability": float(rbar),
            "minus_log2": -math.log2(float(rbar)),
        },
        "heuristic_product_Wu8_Wl18_uniform": {
            "exact_fraction": f"{rbar.numerator}/{(1 << 52) * rbar.denominator}",
            "minus_log2": 52.0 - math.log2(float(rbar)),
        },
        "monte_carlo_uniform_2round": {
            "seed": 20261222,
            "trials": mc_trials,
            "successes": mc_hits,
            "observed_probability": p_obs,
            "observed_minus_log2": -math.log2(p_obs),
            "z_score_vs_theory": z_mc,
        },
    }


def ddt_preimages(dx: int, dy: int) -> list[int]:
    return [x for x in range(16) if (S[x] ^ S[x ^ dx]) == dy]


def enumerate_core_orbit_theta(start_round: int, m: int, r_theta_fracs: list[Fraction]) -> dict:
    """
    Exact lossless enumeration of the constrained core orbit F_m over 18 core rounds
    starting at global round `start_round` (either 0 for standalone 18r with m=2,
    or 2 for 22r attack coords with m=0).

    Note: Because `m = (start_round + 2) % 4`, the phase `r = (m - i) % 4` at core offset `t = i - start_round`
    is identical (`(2 - t) % 4`) in both coordinate systems!
    Active S-box transitions in the core orbit occur at:
      t=3 (i = start+3, phase 3): S-box step, followed by t=4..7
      t=7 (i = start+7, phase 3): S-box step
      t=11 (i = start+11, phase 3): S-box step (lower key-schedule active S-box #1, global 11 / 13)
      t=15 (i = start+15, phase 3): S-box step (lower key-schedule active S-box #2, global 15 / 17)
    Round constant differences between start_round=0 and start_round=2 are handled faithfully!
    """
    t0 = time.time()
    upper_diff = {start_round + t: extract_orbit(hex_to_nibs(h), start_round + t, m) for t, h in enumerate(UPPER_KS_HEX)}
    lower_diff = {start_round + t: extract_orbit(hex_to_nibs(h), start_round + t, m) for t, h in enumerate(LOWER_KS_HEX)}
    dk_start = upper_diff[start_round]
    nk_start = lower_diff[start_round]

    i3 = start_round + 3
    i7 = start_round + 7
    i11 = start_round + 11
    i15 = start_round + 15

    # Active DDT preimage sets at t=3 (i3) and t=7 (i7) on trajectory 'a' vs 'c'
    X3_SET = ddt_preimages(lower_diff[i3][0], lower_diff[i3 + 1][0] ^ lower_diff[i3][2])
    X7_SET = ddt_preimages(lower_diff[i3][1], lower_diff[i3 + 1][1] ^ lower_diff[i3][3])
    Y3_SET = ddt_preimages(lower_diff[i7][0], lower_diff[i7 + 1][0] ^ lower_diff[i7][2])
    Y7_SET = ddt_preimages(lower_diff[i7][1], lower_diff[i7 + 1][1] ^ lower_diff[i7][3])

    OK11 = [((S[x] ^ S[x ^ lower_diff[i11][0]]) == (lower_diff[i11 + 1][0] ^ lower_diff[i11][2])) for x in range(16)]
    OK15 = [((S[x] ^ S[x ^ lower_diff[i15][0]]) == (lower_diff[i15 + 1][0] ^ lower_diff[i15][2])) for x in range(16)]

    # Exact round constants at phase-0 rounds (t=2, 6, 10, 14) and phase-3 rounds (t=3, 7, 11, 15)
    c_t2_lo = (start_round + 2) & 0xF
    c_t3_hi = ((start_round + 3) >> 4) & 1
    c_t6_lo = (start_round + 6) & 0xF
    c_t7_hi = ((start_round + 7) >> 4) & 1
    c_t10_lo = (start_round + 10) & 0xF
    c_t11_hi = ((start_round + 11) >> 4) & 1
    c_t14_lo = (start_round + 14) & 0xF
    c_t15_hi = ((start_round + 15) >> 4) & 1

    # Verify algebraic parameterization from (v0,v1,v2,v3,v4,v5,v6,v7) at t=0:
    # t=0 (phase 2): (v0^v2, v1^v3, v4, v5, v6, v7, v0, v1)
    # t=1 (phase 1): (v0^v2^v4, v1^v3^v5, v6, v7, v0, v1, v0^v2, v1^v3)
    # t=2 (phase 0): a0_3 = (v1^v3^v5) ^ v6 = x3  => v5 = v1^v3^v6^x3
    #                a1_3 = (v0^v2^v4) ^ v7 ^ c_t2_lo = x7 => v4 = v0^v2^v7^c_t2_lo^x7
    # t=3 (phase 3): (S[x3]^v0, S[x7]^v1^c_t3_hi, v0^v2, v1^v3, x3, x7, v0^v2^v4, v1^v3^v5)  -- wait: let's check t=2->3 d0,d1!
    # At t=2: st2 = (v0^v2^v4, v1^v3^v5, v6, v7, v0, v1, v0^v2, v1^v3)
    # t=2->3: (x3, x7, v0, v1, v0^v2, v1^v3, v0^v2^v4, v1^v3^v5)
    # t=3->4: (S[x3]^v0, S[x7]^v1^c_t3_hi, v0^v2, v1^v3, v0^v2^v4, v1^v3^v5, x3, x7)
    # t=4->5: (S[x3]^v2, S[x7]^v3^c_t3_hi, v0^v2^v4, v1^v3^v5, x3, x7, S[x3]^v0, S[x7]^v1^c_t3_hi)
    # t=5->6: (S[x3]^v0^v4, S[x7]^v1^v5^c_t3_hi, x3, x7, S[x3]^v0, S[x7]^v1^c_t3_hi, S[x3]^v2, S[x7]^v3^c_t3_hi)
    #         Notice v0^v4 = v2^v7^c_t2_lo^x7, and v1^v5 = v3^v6^x3!
    # t=6->7: a0_7 = (S[x7]^v3^v6^x3^c_t3_hi) ^ x3 = S[x7]^v3^v6^c_t3_hi = y3  => v3 = y3^S[x7]^v6^c_t3_hi
    #         a1_7 = (S[x3]^v2^v7^c_t2_lo^x7) ^ x7 ^ c_t6_lo = S[x3]^v2^v7^c_t2_lo^c_t6_lo = y7 => v2 = y7^S[x3]^v7^c_t2_lo^c_t6_lo

    # theta = RK_{start+8}^(a)[5] = k_0^(start+9)[5]
    # Verify index of nibble 5 inside extract_orbit(..., start+9, m) at block b=0:
    j0_at_9 = (m - (start_round + 9) - 0) % 4
    assert j0_at_9 == 1 and j0_at_9 + 4 == 5  # so index 1 of st at t=9 is ALWAYS RK_{start+8}^(a)[5]!

    theta_total = Counter()
    theta_by_22r_pair = defaultdict(Counter)
    S_loc = S

    for v6 in range(16):
        for v7 in range(16):
            for x3 in X3_SET:
                sx3 = S_loc[x3]
                for x7 in X7_SET:
                    sx7 = S_loc[x7]
                    for y3 in Y3_SET:
                        v3 = y3 ^ sx7 ^ v6 ^ c_t3_hi
                        sy3 = S_loc[y3]
                        for y7 in Y7_SET:
                            v2 = y7 ^ sx3 ^ v7 ^ c_t2_lo ^ c_t6_lo
                            sy7 = S_loc[y7]
                            for v0 in range(16):
                                v4 = v0 ^ v2 ^ v7 ^ c_t2_lo ^ x7
                                for v1 in range(16):
                                    v5 = v1 ^ v3 ^ v6 ^ x3

                                    # Inline forward trajectory 'a' from t=0 to t=15
                                    a0, a1, b0, b1, c0, c1, d0, d1 = v0, v1, v2, v3, v4, v5, v6, v7
                                    # t=0 (phase 2)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a0 ^ b0, a1 ^ b1, c0, c1, d0, d1, a0, a1
                                    # t=1 (phase 1)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a0 ^ b0, a1 ^ b1, c0, c1, d0, d1, a0, a1
                                    # t=2 (phase 0)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a1 ^ b0, a0 ^ b1 ^ c_t2_lo, c0, c1, d0, d1, a0, a1
                                    # t=3 (phase 3) -> (a0, a1) == (x3, x7)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = sx3 ^ b0, sx7 ^ b1 ^ c_t3_hi, c0, c1, d0, d1, a0, a1
                                    # t=4 (phase 2)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a0 ^ b0, a1 ^ b1, c0, c1, d0, d1, a0, a1
                                    # t=5 (phase 1)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a0 ^ b0, a1 ^ b1, c0, c1, d0, d1, a0, a1
                                    # t=6 (phase 0)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a1 ^ b0, a0 ^ b1 ^ c_t6_lo, c0, c1, d0, d1, a0, a1
                                    # t=7 (phase 3) -> (a0, a1) == (y3, y7)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = sy3 ^ b0, sy7 ^ b1 ^ c_t7_hi, c0, c1, d0, d1, a0, a1
                                    # t=8 (phase 2) -> lands at t=9!
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a0 ^ b0, a1 ^ b1, c0, c1, d0, d1, a0, a1
                                    theta_val = a1  # k_0^(start+9)[5] = RK_{start+8}^(a)[5]
                                    # t=9 (phase 1)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a0 ^ b0, a1 ^ b1, c0, c1, d0, d1, a0, a1
                                    # t=10 (phase 0)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a1 ^ b0, a0 ^ b1 ^ c_t10_lo, c0, c1, d0, d1, a0, a1

                                    # Prune at t=11 (75% cut)
                                    if not OK11[a0]:
                                        continue
                                    # t=11 (phase 3)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = S_loc[a0] ^ b0, S_loc[a1] ^ b1 ^ c_t11_hi, c0, c1, d0, d1, a0, a1
                                    # t=12 (phase 2)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a0 ^ b0, a1 ^ b1, c0, c1, d0, d1, a0, a1
                                    # t=13 (phase 1)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a0 ^ b0, a1 ^ b1, c0, c1, d0, d1, a0, a1
                                    # t=14 (phase 0)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a1 ^ b0, a0 ^ b1 ^ c_t14_lo, c0, c1, d0, d1, a0, a1

                                    # Prune at t=15 (75% cut)
                                    if not OK15[a0]:
                                        continue

                                    # Full 4-trajectory exact check across core t=0..18
                                    sa = (v0, v1, v2, v3, v4, v5, v6, v7)
                                    sb = tuple(sa[k] ^ dk_start[k] for k in range(8))
                                    sc = tuple(sa[k] ^ nk_start[k] for k in range(8))
                                    sd = tuple(sb[k] ^ nk_start[k] for k in range(8))

                                    # If start_round == 2 (22r coords), also verify backward 2 rounds form valid 4-key rectangle
                                    pair_key = None
                                    if start_round == 2:
                                        s0a = orbit_step_bwd(orbit_step_bwd(sa, 1, m), 0, m)
                                        s0b = orbit_step_bwd(orbit_step_bwd(sb, 1, m), 0, m)
                                        s0c = orbit_step_bwd(orbit_step_bwd(sc, 1, m), 0, m)
                                        s0d = orbit_step_bwd(orbit_step_bwd(sd, 1, m), 0, m)
                                        dk0 = tuple(s0a[k] ^ s0b[k] for k in range(8))
                                        if dk0 != tuple(s0c[k] ^ s0d[k] for k in range(8)):
                                            continue
                                        nk0 = tuple(s0a[k] ^ s0c[k] for k in range(8))
                                        if nk0 != tuple(s0b[k] ^ s0d[k] for k in range(8)):
                                            continue
                                        pair_key = (nibs_to_hex(dk0), nibs_to_hex(nk0))

                                    ok = True
                                    ta, tb, tc, td = sa, sb, sc, sd
                                    for t in range(18):
                                        idx = start_round + t
                                        if t <= 8:
                                            ud = upper_diff[idx]
                                            for k in range(8):
                                                if (ta[k] ^ tb[k]) != ud[k] or (tc[k] ^ td[k]) != ud[k]:
                                                    ok = False
                                                    break
                                            if not ok:
                                                break
                                        ld = lower_diff[idx]
                                        for k in range(8):
                                            if (ta[k] ^ tc[k]) != ld[k] or (tb[k] ^ td[k]) != ld[k]:
                                                ok = False
                                                break
                                        if not ok:
                                            break
                                        ta = orbit_step_fwd(ta, idx, m)
                                        tb = orbit_step_fwd(tb, idx, m)
                                        tc = orbit_step_fwd(tc, idx, m)
                                        td = orbit_step_fwd(td, idx, m)
                                    if not ok:
                                        continue
                                    # Check final lower diff at t=18
                                    ld_end = lower_diff[start_round + 18]
                                    if any((ta[k] ^ tc[k]) != ld_end[k] or (tb[k] ^ td[k]) != ld_end[k] for k in range(8)):
                                        continue

                                    theta_total[theta_val] += 1
                                    if pair_key is not None:
                                        theta_by_22r_pair[pair_key][theta_val] += 1

    total_states = sum(theta_total.values())
    weighted_r = sum(Fraction(theta_total[th], total_states) * r_theta_fracs[th] for th in range(16))

    res = {
        "start_round": start_round,
        "core_orbit": f"F{m}",
        "round_constants": f"{start_round}..{start_round + 17}",
        "elapsed_seconds": round(time.time() - t0, 3),
        "total_valid_core_orbit_states": total_states,
        "theta_counts": {f"{th:X}": theta_total[th] for th in range(16)},
        "theta_is_strictly_uniform": len(set(theta_total[th] for th in range(16))) == 1,
        "domain_weighted_r": {
            "reduced_fraction": f"{weighted_r.numerator}/{weighted_r.denominator}",
            "probability": float(weighted_r),
            "minus_log2": -math.log2(float(weighted_r)),
        },
        "domain_weighted_P_heur_Wu8_Wl18": {
            "exact_fraction": f"{weighted_r.numerator}/{(1 << 52) * weighted_r.denominator}",
            "minus_log2": 52.0 - math.log2(float(weighted_r)),
        },
    }

    if start_round == 2:
        pair_summaries = []
        distinct_weighted_r = set()
        for (dk_hex, nk_hex), cnt in sorted(theta_by_22r_pair.items()):
            tot = sum(cnt.values())
            wr = sum(Fraction(cnt[th], tot) * r_theta_fracs[th] for th in range(16))
            distinct_weighted_r.add((wr.numerator, wr.denominator))
            pair_summaries.append({
                "delta_k_f0_hex": dk_hex,
                "nabla_k_f0_hex": nk_hex,
                "omega_k_f0": tot,
                "theta_counts": {f"{th:X}": cnt[th] for th in range(16)},
                "is_uniform": len(set(cnt[th] for th in range(16))) == 1,
                "weighted_r_fraction": f"{wr.numerator}/{wr.denominator}",
                "weighted_r_minus_log2": -math.log2(float(wr)),
            })
        res["num_realizable_22r_pairs"] = len(pair_summaries)
        res["all_32_pairs_uniform_theta"] = all(p["is_uniform"] for p in pair_summaries)
        res["distinct_weighted_r_across_32_pairs"] = [f"{a}/{b}" for a, b in sorted(distinct_weighted_r)]
        # Record optimal pair (02008202, 48A2410C) explicitly
        opt_entry = [p for p in pair_summaries if p["delta_k_f0_hex"] == "02008202" and p["nabla_k_f0_hex"] == "48A2410C"]
        res["optimal_pair_02008202_48A2410C"] = opt_entry[0] if opt_entry else None
        res["per_pair_summary"] = pair_summaries

    return res


def reverify_sk343_em_contraction() -> dict:
    """Re-verify SK 10-round (3,4,3) 4-round Em Markov factor-graph contraction (zero round keys)."""
    t0 = time.time()
    # Precompute f(v) for all v in 0..65535 (zero round key)
    f_tab = [0] * 65536
    S_loc = S
    for v in range(65536):
        y0 = S_loc[(v >> 12) & 15]
        y1 = S_loc[(v >> 8) & 15]
        y2 = S_loc[(v >> 4) & 15]
        y3 = S_loc[v & 15]
        z0 = S_loc[y0 ^ y2 ^ y3]
        z1 = S_loc[y0]
        z2 = S_loc[y1 ^ y2]
        z3 = S_loc[y0 ^ y2]
        f_tab[v] = (z0 << 12) | (z1 << 8) | (z2 << 4) | z3

    # n3(x, y): a=(0,2,0,0)=0x0200, b=(0,0,y,0)
    n3 = defaultdict(int)
    for v in range(65536):
        fv = f_tab[v]
        fa = f_tab[v ^ 0x0200]
        da = fv ^ fa
        if (da & 0xFF0F) == 0:
            x = (da >> 4) & 15
            for y in range(16):
                if (da ^ f_tab[v ^ (y << 4)] ^ f_tab[v ^ 0x0200 ^ (y << 4)]) == 0:
                    n3[(x, y)] += 1

    # n4(x, d0, d1, y): a=(x,0,0,0), b=(0,2,0,0) -> upper [0,1]=(d0,d1), lower [2]=y
    n4 = defaultdict(int)
    for v in range(65536):
        fv = f_tab[v]
        db = fv ^ f_tab[v ^ 0x0200]
        if (db & 0xFF0F) == 0:
            y = (db >> 4) & 15
            for x in range(16):
                da = fv ^ f_tab[v ^ (x << 12)]
                d0 = (da >> 12) & 15
                d1 = (da >> 8) & 15
                n4[(x, d0, d1, y)] += 1

    # A(x, d0, d1) = sum_y n3(x,y) * n4(x, d0, d1, y)
    A_tab = defaultdict(int)
    for (x, d0, d1, y), c4 in n4.items():
        c3 = n3.get((x, y), 0)
        if c3:
            A_tab[(x, d0, d1)] += c3 * c4

    # n6(x, w, z2, z3): b=(0,0,0,2)=0x0002 -> lower=(w,0,0,0), a=(z2,z3,x,0), Q=0
    n6 = defaultdict(int)
    for v in range(65536):
        fv = f_tab[v]
        db = fv ^ f_tab[v ^ 0x0002]
        if (db & 0x0FFF) == 0:
            w = (db >> 12) & 15
            # Iterate over a=(z2,z3,x,0) where x is in active keys of A_tab? Full 16^3 is fast?
            # Actually let's filter: for fixed v, f(v)^f(v^2) is fixed; wait 65536 * 4096 is 2.6e8 in Python -> slow!
            # Instead group by (v & 0x000F) = v3! Notice a=(z2,z3,x,0) DOES NOT change v3!
            pass

    # Fast exact computation of n6 using v3-invariance:
    # For fixed v3 in 0..15, let g(u) = f(u || v3) ^ f(u || (v3^2)) for u in 0..4095.
    # Lower condition: g(u) == (w, 0, 0, 0).
    # Q condition: g(u) == g(u ^ a_hi), where a_hi = (z2, z3, x).
    # So we just bucket u in 0..4095 by g(u) for each v3! Takes < 0.05s!
    n6_by_x_w = defaultdict(lambda: defaultdict(int))
    for v3 in range(16):
        buckets = defaultdict(list)
        for u in range(4096):
            v = (u << 4) | v3
            g = f_tab[v] ^ f_tab[v ^ 0x0002]
            if (g & 0x0FFF) == 0:
                buckets[g >> 12].append(u)
        for w, us in buckets.items():
            # Each pair (u1, u2) in us has a_hi = u1 ^ u2
            for u1 in us:
                for u2 in us:
                    a_hi = u1 ^ u2
                    z2 = (a_hi >> 8) & 15
                    z3 = (a_hi >> 4) & 15
                    x = a_hi & 15
                    n6_by_x_w[(w, z2, z3)][x] += 1

    # Fast exact computation of n5(d0, d1, w, z2, z3):
    # b=(w, 0, 0, 0), a=(0, 0, d0, d1^2) -> upper [2,3] = (z2, z3), Q=0.
    # Notice a ONLY changes lower 8 bits v_lo=(v2,v3), and b ONLY changes top 4 bits v0!
    # Group by v1 in 0..15: wait for fixed (v0, v1, w), let h(v_lo) = f(v0,v1,v_lo) ^ f(v0^w,v1,v_lo).
    # Q=0 <=> h(v_lo) == h(v_lo ^ a_lo), and upper [2,3] = (f(v0,v1,v_lo) ^ f(v0,v1,v_lo^a_lo)) & 0xFF!
    B_tab = defaultdict(int)
    n5_nonzero_keys = set()
    for v1 in range(16):
        for v0 in range(16):
            base0 = (v0 << 12) | (v1 << 8)
            for w in range(16):
                basew = ((v0 ^ w) << 12) | (v1 << 8)
                buckets = defaultdict(list)
                for vlo in range(256):
                    h = f_tab[base0 | vlo] ^ f_tab[basew | vlo]
                    buckets[h].append(vlo)
                for vlos in buckets.values():
                    for u1 in vlos:
                        fu1 = f_tab[base0 | u1]
                        for u2 in vlos:
                            alo = u1 ^ u2
                            d0 = (alo >> 4) & 15
                            d1 = (alo & 15) ^ 2
                            du = fu1 ^ f_tab[base0 | u2]
                            z2 = (du >> 4) & 15
                            z3 = du & 15
                            key6 = (w, z2, z3)
                            n5_nonzero_keys.add((d0, d1, w, z2, z3))
                            x_map = n6_by_x_w.get(key6)
                            if x_map:
                                for x, c6 in x_map.items():
                                    B_tab[(x, d0, d1)] += c6

    n_A = sum(cA * B_tab.get(k, 0) for k, cA in A_tab.items())
    r_A = Fraction(n_A, 1 << 64)
    assert n_A == 12218767224340480
    assert r_A == Fraction(45518455, 1 << 36)

    return {
        "status": "PASS",
        "elapsed_seconds": round(time.time() - t0, 3),
        "n_A": n_A,
        "reduced_fraction": f"{r_A.numerator}/{r_A.denominator}",
        "probability": float(r_A),
        "minus_log2": -math.log2(float(r_A)),
        "table_nonzero_keys": {
            "n3": len(n3),
            "n4": len(n4),
            "n5": len(n5_nonzero_keys),
            "n6": sum(len(m) for m in n6_by_x_w.values()),
            "A_3var": len(A_tab),
            "B_3var": len(B_tab),
        },
    }


def main() -> None:
    t_all = time.time()
    print("[1/4] Verifying mod-4 key-schedule orbit decomposition...", flush=True)
    orbit_res = verify_orbit_decomposition()

    print("[2/4] Computing COPT-new RK 18r Em exact r(theta) (Methods A, B, C)...", flush=True)
    em_rk_res = compute_rk18_copt_em_exact()
    r_theta_fracs = [Fraction(item["num_over_2_20"], 1 << 20) for item in em_rk_res["per_theta"]]

    print("[3/4] Enumerating exact pi(theta) in 22r F_0 domain and standalone 18r F_2 domain...", flush=True)
    domain_22r_res = enumerate_core_orbit_theta(start_round=2, m=0, r_theta_fracs=r_theta_fracs)
    domain_18r_res = enumerate_core_orbit_theta(start_round=0, m=2, r_theta_fracs=r_theta_fracs)

    print("[4/4] Re-verifying SK 10r (3,4,3) 4-round Em 3-var contraction...", flush=True)
    em_sk_res = reverify_sk343_em_contraction()

    out = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "cipher": "Splight",
            "round_constant_convention": "c_i = i mod 32 (rc_start=0)",
            "authoritative_rk18_source": "Splight_H_RK_COPT/results/8-2-8_636 (copt_new_8-2-8.json)",
            "total_elapsed_seconds": round(time.time() - t_all, 3),
        },
        "key_schedule_mod4_orbit_properties": orbit_res,
        "rk18_copt_new_em_exact": em_rk_res,
        "rk_theta_distribution_22r_F0_domain": domain_22r_res,
        "rk_theta_distribution_18r_F2_domain": domain_18r_res,
        "sk10_343_em_contraction_reverify": em_sk_res,
    }

    out_path = Path(__file__).resolve().parent.parent / "results" / "orbit_and_em_verification.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Done in {out['metadata']['total_elapsed_seconds']}s -> {out_path}", flush=True)

    # Concise stdout summary
    print("=== SUMMARY ===")
    print("Orbit check:", orbit_res["status"])
    print("RK18 COPT-new Em uniform rbar:", em_rk_res["uniform_average"])
    print("RK18 COPT-new Em MC:", em_rk_res["monte_carlo_uniform_2round"])
    print("22r F0 domain total states:", domain_22r_res["total_valid_core_orbit_states"],
          "| uniform:", domain_22r_res["theta_is_strictly_uniform"],
          "| all 32 pairs uniform:", domain_22r_res["all_32_pairs_uniform_theta"],
          "| weighted r:", domain_22r_res["domain_weighted_r"])
    print("22r F0 theta counts:", domain_22r_res["theta_counts"])
    print("18r F2 domain total states:", domain_18r_res["total_valid_core_orbit_states"],
          "| uniform:", domain_18r_res["theta_is_strictly_uniform"],
          "| weighted r:", domain_18r_res["domain_weighted_r"])
    print("18r F2 theta counts:", domain_18r_res["theta_counts"])
    print("SK10 Em contraction:", em_sk_res["reduced_fraction"], f"2^(-{em_sk_res['minus_log2']:.6f})")


if __name__ == "__main__":
    main()
