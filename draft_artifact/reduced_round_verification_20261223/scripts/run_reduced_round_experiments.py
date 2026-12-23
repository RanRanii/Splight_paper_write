#!/usr/bin/env python3
"""
End-to-end reduced-round Boomerang experimental verification for Splight
(directly sliced from the two authoritative distinguishers, reporting BOTH
unrestricted end-to-end return probability AND fixed-middle-boundary return probability):

  1. SK-R1: 6-round (1+4+1), global rounds 2..7 of SK 10r (3,4,3) `3-4-3_636-1020`
            alpha = 0000000000020000, delta = 0000020000000000
            64 uniform random 128-bit master keys x 2^15 pairs = 2^21 quartets
            Theory (fixed mid): P = r_A = 45,518,455 / 2^36 ≈ 2^-10.5601
  2. RK-R1: 7-round (4+2+1), global rounds 4..10 of RK 18r (8,2,8) COPT-new
            alpha = 0000000000000200, delta = 0A00000000000000 (both non-zero)
            64 uniform random master keys from Omega_{K,18} x 2^17 pairs = 2^23 quartets
            Theory (fixed mid): P_dom = 3347 / 2^26 ≈ 2^-14.2913
  3. RK-R2: 7-round (3+2+2), global rounds 5..11 of RK 18r (8,2,8) COPT-new
            alpha = 0000000000000000, delta = 000000000A000000 (crosses active key S-box at r=11, W_K=2)
            64 uniform random master keys from Omega_{K,18} x 2^17 pairs = 2^23 quartets
            Theory (fixed mid, domain-internal): P_dom = 3347 / 2^26 ≈ 2^-14.2913
            (vs double-counted conservative: 2^-18.2913)
  4. RK-R3: 8-round (4+2+2), global rounds 4..11 of RK 18r (8,2,8) COPT-new
            alpha = 0000000000000200, delta = 000000000A000000 (both non-zero AND crosses W_K=2!)
            64 uniform random master keys from Omega_{K,18} x 2^18 pairs = 2^24 quartets
            Theory (fixed mid, domain-internal): P_dom = 3347 / 2^30 ≈ 2^-18.2913
            (empirical end-to-end ≈ 2^-12.83 > 2^-16 due to +5.46 bit middle-boundary amplification!)
"""

from __future__ import annotations

import json
import math
import random
import statistics
import subprocess
import time
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

S = (
    0xA, 0xD, 0xC, 0xF,
    0x9, 0xE, 0x1, 0x0,
    0x7, 0x2, 0x5, 0x4,
    0x3, 0x6, 0xB, 0x8,
)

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
    "00C0004000000C004000800000020006",
    "0C000800400080000002000600C00040",
    "800000000002000600C000400C000800",
    "0002000E00C000400C00080080000000",
    "002000800C000800800000000002000E",
    "0E000000800000000002000E00200080",
    "600000000002000E002000800E000000",
    "00020008002000800E00000060000000",
    "000000000E0000006000000000020008",
    "0E000000600000000002000800000000",
    "8000000000020008000000000E000000",
    "00020000000000000E00000080000000",
    "006000000E0000008000000000020000",
    "08000000800000000002000000600000",
    "00000000000200000060000008000000",
    "00020000006000000800000000000000",
    "00800000080000000000000000020000",
    "00000000000000000002000000800000",
    "00000000000200000080000000000000",
]

BASE_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = BASE_DIR / "scripts"
RESULTS_DIR = BASE_DIR / "results"


def hex_nibs(h: str) -> list[int]:
    return [int(c, 16) for c in h]


def nibs_hex(nibs: list[int]) -> str:
    return "".join(f"{v:X}" for v in nibs)


def shi_l(x: list[int], s: int) -> list[int]:
    return [x[(j + s) % 8] for j in range(8)]


def ks_round_full(ks: list[int], i: int) -> list[int]:
    k0, k1, k2, k3 = ks[0:8], ks[8:16], ks[16:24], ks[24:32]
    g = k0[:]
    g[3] = S[g[3]]
    g[7] = S[g[7]]
    g = shi_l(g, 1)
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


def insert_orbit(ks: list[int], i: int, m: int, vals: tuple[int, ...]) -> None:
    idx = 0
    for b in range(4):
        j0 = (m - i - b) % 4
        ks[8 * b + j0] = vals[idx]
        ks[8 * b + j0 + 4] = vals[idx + 1]
        idx += 2


def orbit_step_fwd(st: tuple[int, ...], i: int, m: int) -> tuple[int, ...]:
    a0, a1, b0, b1, c0, c1, d0, d1 = st
    rc = i % 32
    r = (m - i) % 4
    if r == 0:
        return (a1 ^ b0, a0 ^ b1 ^ (rc & 0xF), c0, c1, d0, d1, a0, a1)
    if r == 3:
        return (S[a0] ^ b0, S[a1] ^ b1 ^ ((rc >> 4) & 0x1), c0, c1, d0, d1, a0, a1)
    return (a0 ^ b0, a1 ^ b1, c0, c1, d0, d1, a0, a1)


def ddt_preimages(dx: int, dy: int) -> list[int]:
    return [x for x in range(16) if (S[x] ^ S[x ^ dx]) == dy]


def sample_omega_k18_master_keys(n_keys: int, seed: int) -> tuple[list[tuple[str, str, str, str]], dict]:
    m = 2
    upper_diff = {t: extract_orbit(hex_nibs(h), t, m) for t, h in enumerate(UPPER_KS_HEX)}
    lower_diff = {t: extract_orbit(hex_nibs(h), t, m) for t, h in enumerate(LOWER_KS_HEX)}
    dk0 = upper_diff[0]
    nk0 = lower_diff[0]

    X3_SET = ddt_preimages(lower_diff[3][0], lower_diff[4][0] ^ lower_diff[3][2])
    X7_SET = ddt_preimages(lower_diff[3][1], lower_diff[4][1] ^ lower_diff[3][3])
    Y3_SET = ddt_preimages(lower_diff[7][0], lower_diff[8][0] ^ lower_diff[7][2])
    Y7_SET = ddt_preimages(lower_diff[7][1], lower_diff[8][1] ^ lower_diff[7][3])
    OK11 = [((S[x] ^ S[x ^ lower_diff[11][0]]) == (lower_diff[12][0] ^ lower_diff[11][2])) for x in range(16)]
    OK15 = [((S[x] ^ S[x ^ lower_diff[15][0]]) == (lower_diff[16][0] ^ lower_diff[15][2])) for x in range(16)]

    dk_full = hex_nibs(DELTA_KAPPA_HEX)
    nk_full = hex_nibs(NABLA_KAPPA_HEX)
    up_full = [hex_nibs(h) for h in UPPER_KS_HEX]
    lo_full = [hex_nibs(h) for h in LOWER_KS_HEX]

    rng = random.Random(seed)
    quartets: list[tuple[str, str, str, str]] = []
    thetas: list[int] = []
    attempts = 0

    while len(quartets) < n_keys:
        attempts += 1
        v6, v7, v0, v1 = rng.randrange(16), rng.randrange(16), rng.randrange(16), rng.randrange(16)
        x3, x7 = rng.choice(X3_SET), rng.choice(X7_SET)
        y3, y7 = rng.choice(Y3_SET), rng.choice(Y7_SET)

        v3 = y3 ^ S[x7] ^ v6
        v2 = y7 ^ S[x3] ^ v7 ^ 2 ^ 6
        v4 = v0 ^ v2 ^ v7 ^ 2 ^ x7
        v5 = v1 ^ v3 ^ v6 ^ x3

        sa = (v0, v1, v2, v3, v4, v5, v6, v7)
        sb = tuple(sa[k] ^ dk0[k] for k in range(8))
        sc = tuple(sa[k] ^ nk0[k] for k in range(8))
        sd = tuple(sb[k] ^ nk0[k] for k in range(8))

        ta, tb, tc, td = sa, sb, sc, sd
        ok = True
        for t in range(18):
            if (t == 11 and not OK11[ta[0]]) or (t == 15 and not OK15[ta[0]]):
                ok = False
                break
            if t <= 8:
                ud = upper_diff[t]
                if any((ta[k] ^ tb[k]) != ud[k] or (tc[k] ^ td[k]) != ud[k] for k in range(8)):
                    ok = False
                    break
            ld = lower_diff[t]
            if any((ta[k] ^ tc[k]) != ld[k] or (tb[k] ^ td[k]) != ld[k] for k in range(8)):
                ok = False
                break
            ta = orbit_step_fwd(ta, t, m)
            tb = orbit_step_fwd(tb, t, m)
            tc = orbit_step_fwd(tc, t, m)
            td = orbit_step_fwd(td, t, m)
        if not ok:
            continue
        ld18 = lower_diff[18]
        if any((ta[k] ^ tc[k]) != ld18[k] or (tb[k] ^ td[k]) != ld18[k] for k in range(8)):
            continue

        ka = [rng.randrange(16) for _ in range(32)]
        insert_orbit(ka, 0, m, sa)
        kb = [ka[j] ^ dk_full[j] for j in range(32)]
        kc = [ka[j] ^ nk_full[j] for j in range(32)]
        kd = [kb[j] ^ nk_full[j] for j in range(32)]

        fa, fb, fc, fd = ka[:], kb[:], kc[:], kd[:]
        theta_val = None
        for t in range(18):
            if t <= 8:
                assert [fa[j] ^ fb[j] for j in range(32)] == up_full[t]
                assert [fc[j] ^ fd[j] for j in range(32)] == up_full[t]
            assert [fa[j] ^ fc[j] for j in range(32)] == lo_full[t]
            assert [fb[j] ^ fd[j] for j in range(32)] == lo_full[t]
            fa = ks_round_full(fa, t)
            fb = ks_round_full(fb, t)
            fc = ks_round_full(fc, t)
            fd = ks_round_full(fd, t)
            if t == 8:
                theta_val = fa[5]
        assert [fa[j] ^ fc[j] for j in range(32)] == lo_full[18]
        assert [fb[j] ^ fd[j] for j in range(32)] == lo_full[18]
        assert theta_val in (4, 5, 6, 7, 0xC, 0xD, 0xE, 0xF)

        thetas.append(theta_val)
        quartets.append((nibs_hex(ka), nibs_hex(kb), nibs_hex(kc), nibs_hex(kd)))

    theta_hist = {f"{v:X}": thetas.count(v) for v in (4, 5, 6, 7, 0xC, 0xD, 0xE, 0xF)}
    return quartets, {
        "n_keys": n_keys,
        "sampling_attempts": attempts,
        "all_verified_full_18r_4track_ks": True,
        "theta_RK8_a_5_histogram": theta_hist,
    }


def wilson_ci(hits: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    p = hits / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
    return max(0.0, center - half), min(1.0, center + half)


def summarize_hits(hits_list: list[int], total_trials: int, theory_prob: Fraction) -> dict:
    total_hits = sum(hits_list)
    p_obs = total_hits / total_trials
    p_th = float(theory_prob)
    ci_lo, ci_hi = wilson_ci(total_hits, total_trials)
    z_score = (total_hits - total_trials * p_th) / math.sqrt(total_trials * p_th * (1.0 - p_th))
    return {
        "total_hits": total_hits,
        "expected_hits_fixed_mid_theory": round(total_trials * p_th, 2),
        "observed_probability": p_obs,
        "observed_minus_log2": -math.log2(p_obs) if p_obs > 0 else None,
        "wilson_95_ci_minus_log2": [-math.log2(ci_hi), -math.log2(ci_lo)] if ci_lo > 0 else None,
        "theory_inside_95_ci": (ci_lo <= p_th <= ci_hi),
        "z_score_vs_fixed_mid_theory": round(z_score, 4),
        "delta_bits_obs_minus_theory": round((-math.log2(p_th)) - (-math.log2(p_obs)), 4) if p_obs > 0 else None,
        "per_key_min": min(hits_list),
        "per_key_median": statistics.median(hits_list),
        "per_key_max": max(hits_list),
        "per_key_mean": round(statistics.mean(hits_list), 3),
        "per_key_stdev": round(statistics.stdev(hits_list), 3),
    }


def run_c_experiment(
    exe_path: Path,
    name: str,
    start_r: int,
    nrounds: int,
    alpha_hex: str,
    delta_hex: str,
    mid_u_r: int,
    mid_u_hex: str,
    mid_l_r: int,
    mid_l_hex: str,
    key_quartets: list[tuple[str, str, str, str]],
    pairs_per_key: int,
    seed: int,
    theory_prob: Fraction,
) -> dict:
    t0 = time.monotonic()
    stdin_text = "\n".join(f"{a} {b} {c} {d}" for a, b, c, d in key_quartets) + "\n"
    proc = subprocess.run(
        [
            str(exe_path), "run",
            str(start_r), str(nrounds), alpha_hex, delta_hex,
            str(mid_u_r), mid_u_hex, str(mid_l_r), mid_l_hex,
            str(pairs_per_key), str(seed),
        ],
        input=stdin_text,
        text=True,
        capture_output=True,
        timeout=60,
        check=True,
    )
    elapsed = round(time.monotonic() - t0, 4)

    tot_hits_list: list[int] = []
    mid_hits_list: list[int] = []
    for line in proc.stdout.strip().splitlines():
        parts = line.split()
        assert len(parts) == 4
        tot_hits_list.append(int(parts[1]))
        mid_hits_list.append(int(parts[2]))
    assert len(tot_hits_list) == len(key_quartets)

    total_trials = len(key_quartets) * pairs_per_key
    return {
        "name": name,
        "rounds_inclusive": [start_r, start_r + nrounds - 1],
        "nrounds": nrounds,
        "split": [mid_u_r - start_r, mid_l_r - mid_u_r, start_r + nrounds - mid_l_r],
        "alpha_hex": alpha_hex,
        "delta_hex": delta_hex,
        "fixed_middle_boundaries": {
            "mid_u_round": mid_u_r,
            "mid_u_hex": mid_u_hex,
            "mid_l_round": mid_l_r,
            "mid_l_hex": mid_l_hex,
        },
        "num_keys": len(key_quartets),
        "pairs_per_key": pairs_per_key,
        "total_quartets": total_trials,
        "total_quartets_log2": math.log2(total_trials),
        "fixed_mid_theory_exact": f"{theory_prob.numerator}/{theory_prob.denominator}",
        "fixed_mid_theory_minus_log2": -math.log2(float(theory_prob)),
        "end_to_end_unrestricted": summarize_hits(tot_hits_list, total_trials, theory_prob),
        "fixed_middle_boundary_only": summarize_hits(mid_hits_list, total_trials, theory_prob),
        "elapsed_seconds": elapsed,
    }


def main() -> None:
    t_all = time.monotonic()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    c_src = SCRIPTS_DIR / "splight_reduced_exp.c"
    exe_path = SCRIPTS_DIR / "splight_reduced_exp.exe"

    if not exe_path.exists() or exe_path.stat().st_mtime < c_src.stat().st_mtime:
        print("=== [1/5] Compiling C99 Splight engine with gcc -O3 ===", flush=True)
        subprocess.run(["gcc", "-O3", "-std=c99", "-Wall", "-Wextra", str(c_src), "-o", str(exe_path)], check=True)
    else:
        print("=== [1/5] Using compiled C99 Splight engine ===", flush=True)
    st = subprocess.run([str(exe_path), "selftest"], text=True, capture_output=True, timeout=15, check=True)
    print(" ", st.stdout.strip(), flush=True)

    # 1. SK-R1: 6 rounds (1+4+1), global rounds 2..7
    print("=== [2/5] Running SK-R1 ===", flush=True)
    rng_sk = random.Random(2026122301)
    sk_keys = [(kh, kh, kh, kh) for kh in (nibs_hex([rng_sk.randrange(16) for _ in range(32)]) for _ in range(64))]
    res_sk_r1 = run_c_experiment(
        exe_path, "SK-R1: 6-round (1+4+1) [rounds 2..7]",
        2, 6, "0000000000020000", "0000020000000000",
        3, "0200000000000000", 7, "0000000000000002",
        sk_keys, 1 << 15, 2026122301, Fraction(45518455, 1 << 36),
    )

    # Sample 64 uniform valid keys from Omega_{K,18}
    print("=== [3/5] Sampling 64 keys in Omega_{K,18} ===", flush=True)
    rk_keys, rk_key_meta = sample_omega_k18_master_keys(64, seed=2026122302)

    # 2. RK-R1: 7 rounds (4+2+1), global rounds 4..10 (both endpoints non-zero)
    print("=== [4/5] Running RK-R1, RK-R2, RK-R3 ===", flush=True)
    res_rk_r1 = run_c_experiment(
        exe_path, "RK-R1: 7-round (4+2+1) [rounds 4..10, non-zero endpoints]",
        4, 7, "0000000000000200", "0A00000000000000",
        8, "0000200000000000", 10, "0000000000020000",
        rk_keys, 1 << 17, 2026122303, Fraction(3347, 1 << 26),
    )

    # 3. RK-R2: 7 rounds (3+2+2), global rounds 5..11 (crosses active key S-box at r=11, W_K=2)
    res_rk_r2 = run_c_experiment(
        exe_path, "RK-R2: 7-round (3+2+2) [rounds 5..11, crosses W_K=2]",
        5, 7, "0000000000000000", "000000000A000000",
        8, "0000200000000000", 10, "0000000000020000",
        rk_keys, 1 << 17, 2026122304, Fraction(3347, 1 << 26),
    )

    # 4. RK-R3: 8 rounds (4+2+2), global rounds 4..11 (both endpoints non-zero AND crosses W_K=2)
    res_rk_r3 = run_c_experiment(
        exe_path, "RK-R3: 8-round (4+2+2) [rounds 4..11, non-zero endpoints + W_K=2]",
        4, 8, "0000000000000200", "000000000A000000",
        8, "0000200000000000", 10, "0000000000020000",
        rk_keys, 1 << 18, 2026122305, Fraction(3347, 1 << 30),
    )

    for res in (res_sk_r1, res_rk_r1, res_rk_r2, res_rk_r3):
        e2e = res["end_to_end_unrestricted"]
        fmd = res["fixed_middle_boundary_only"]
        print(
            f"\n[{res['name']}] N=2^{res['total_quartets_log2']:.0f} ({res['elapsed_seconds']}s)\n"
            f"  Fixed-mid theory : 2^-{res['fixed_mid_theory_minus_log2']:.4f} (exp={fmd['expected_hits_fixed_mid_theory']})\n"
            f"  Fixed-mid obs    : hits={fmd['total_hits']:5d} -> 2^-{fmd['observed_minus_log2']:.4f} "
            f"(z={fmd['z_score_vs_fixed_mid_theory']:+.2f}, in95CI={fmd['theory_inside_95_ci']})\n"
            f"  End-to-end obs   : hits={e2e['total_hits']:5d} -> 2^-{e2e['observed_minus_log2']:.4f} "
            f"(amp={e2e['delta_bits_obs_minus_theory']:+.2f} bit over fixed-mid)",
            flush=True,
        )

    summary = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "cipher": "Splight",
            "engine": "C99 gcc -O3 (verified against official 32-round test vector 1A6CC67730856F30)",
            "total_elapsed_seconds": round(time.monotonic() - t_all, 4),
        },
        "rk_omega_k18_key_sampling": rk_key_meta,
        "experiments": {
            "SK_R1_6r_1_4_1": res_sk_r1,
            "RK_R1_7r_4_2_1": res_rk_r1,
            "RK_R2_7r_3_2_2": res_rk_r2,
            "RK_R3_8r_4_2_2": res_rk_r3,
        },
    }
    out_path = RESULTS_DIR / "reduced_round_summary.json"
    out_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n=== ALL DONE in {summary['metadata']['total_elapsed_seconds']}s -> {out_path} ===", flush=True)


if __name__ == "__main__":
    main()
