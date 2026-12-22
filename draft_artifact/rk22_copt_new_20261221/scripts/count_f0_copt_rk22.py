
"""
Fast, exact, lossless F0-orbit enumeration for Splight 22-round (2+18+2) RK Rectangle attack
based on copt_new_8-2-8.json.
"""

import argparse
import json
import math
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

S = (0xA, 0xD, 0xC, 0xF, 0x9, 0xE, 0x1, 0x0,
     0x7, 0x2, 0x5, 0x4, 0x3, 0x6, 0xB, 0x8)

DELTA_KAPPA_HEX = "00000020000002000000200000020000"
NABLA_KAPPA_HEX = "00C0004000000C004000800000020006"

LOWER_KS_HEX = [
    "00C0004000000C004000800000020006",  # i=2
    "0C000800400080000002000600C00040",  # i=3
    "800000000002000600C000400C000800",  # i=4
    "0002000E00C000400C00080080000000",  # i=5
    "002000800C000800800000000002000E",  # i=6
    "0E000000800000000002000E00200080",  # i=7
    "600000000002000E002000800E000000",  # i=8
    "00020008002000800E00000060000000",  # i=9
    "000000000E0000006000000000020008",  # i=10
    "0E000000600000000002000800000000",  # i=11
    "8000000000020008000000000E000000",  # i=12
    "00020000000000000E00000080000000",  # i=13
    "006000000E0000008000000000020000",  # i=14
    "08000000800000000002000000600000",  # i=15
    "00000000000200000060000008000000",  # i=16
    "00020000006000000800000000000000",  # i=17
    "00800000080000000000000000020000",  # i=18
    "00000000000000000002000000800000",  # i=19
    "00000000000200000080000000000000",  # i=20
]

UPPER_KS_HEX = [
    "00000020000002000000200000020000",  # i=2
    "00000000000020000002000000000020",  # i=3
    "00002000000200000000002000000000",  # i=4
    "00000000000000200000000000002000",  # i=5
    "00000020000000000000200000000000",  # i=6
    "00000200000020000000000000000020",  # i=7
    "00000000000000000000002000000200",  # i=8
    "00000000000000200000020000000000",  # i=9
    "00000020000002000000000000000000",  # i=10
]


def hex_to_4words(hex32: str):
    nibs = [int(c, 16) for c in hex32]
    return [nibs[0:8], nibs[8:16], nibs[16:24], nibs[24:32]]


def extract_f0_at_round(hex32: str, r: int):
    w = hex_to_4words(hex32)
    idxs = [sorted([j for j in range(8) if (r + b + j) % 4 == 0]) for b in range(4)]
    return tuple(w[b][j] for b in range(4) for j in idxs[b])


def f0_step_fwd(st, r):
    a0, a1, b0, b1, c0, c1, d0, d1 = st
    mod = r & 3
    if mod == 0:
        return (a1 ^ b0, a0 ^ b1 ^ (r & 0xF), c0, c1, d0, d1, a0, a1)
    if mod == 1:
        return (S[a0] ^ b0, S[a1] ^ b1 ^ ((r >> 4) & 1), c0, c1, d0, d1, a0, a1)
    return (a0 ^ b0, a1 ^ b1, c0, c1, d0, d1, a0, a1)


def f0_step_bwd(st_next, r):
    n0, n1, c0, c1, d0, d1, a0, a1 = st_next
    mod = r & 3
    if mod == 0:
        return (a0, a1, n0 ^ a1, n1 ^ a0 ^ (r & 0xF), c0, c1, d0, d1)
    if mod == 1:
        return (a0, a1, n0 ^ S[a0], n1 ^ S[a1] ^ ((r >> 4) & 1), c0, c1, d0, d1)
    return (a0, a1, n0 ^ a0, n1 ^ a1, c0, c1, d0, d1)


def ddt_preimages(dx, dy):
    return [x for x in range(16) if (S[x] ^ S[x ^ dx]) == dy]


def run_exact_f0_enumeration(out_path: Path):
    t0 = time.time()
    dk2 = extract_f0_at_round(DELTA_KAPPA_HEX, 2)
    nk2 = extract_f0_at_round(NABLA_KAPPA_HEX, 2)
    lower_f0_diff = {2 + t: extract_f0_at_round(h, 2 + t) for t, h in enumerate(LOWER_KS_HEX)}
    upper_f0_diff = {2 + t: extract_f0_at_round(h, 2 + t) for t, h in enumerate(UPPER_KS_HEX)}

    dx5_3, dx5_7 = lower_f0_diff[5][0], lower_f0_diff[5][1]
    dy5_3 = lower_f0_diff[6][0] ^ lower_f0_diff[5][2]
    dy5_7 = lower_f0_diff[6][1] ^ lower_f0_diff[5][3]
    X3_SET = ddt_preimages(dx5_3, dy5_3)
    X7_SET = ddt_preimages(dx5_7, dy5_7)

    dx9_3, dx9_7 = lower_f0_diff[9][0], lower_f0_diff[9][1]
    dy9_3 = lower_f0_diff[10][0] ^ lower_f0_diff[9][2]
    dy9_7 = lower_f0_diff[10][1] ^ lower_f0_diff[9][3]
    Y3_SET = ddt_preimages(dx9_3, dy9_3)
    Y7_SET = ddt_preimages(dx9_7, dy9_7)

    # Target S-box transitions at r=13 (i=13->14) and r=17 (i=17->18) on (a,c)
    dx13_3 = lower_f0_diff[13][0]
    dy13_3 = lower_f0_diff[14][0] ^ lower_f0_diff[13][2]
    dx17_3 = lower_f0_diff[17][0]
    dy17_3 = lower_f0_diff[18][0] ^ lower_f0_diff[17][2]
    OK13 = [((S[x] ^ S[x ^ dx13_3]) == dy13_3) for x in range(16)]
    OK17 = [((S[x] ^ S[x ^ dx17_3]) == dy17_3) for x in range(16)]

    total_space = 16 * 16 * len(X3_SET) * len(X7_SET) * len(Y3_SET) * len(Y7_SET) * 16 * 16
    print(f"Search space size: {total_space:,} (|X3|={len(X3_SET)}, |X7|={len(X7_SET)}, |Y3|={len(Y3_SET)}, |Y7|={len(Y7_SET)})", flush=True)

    domain_cnt = defaultdict(int)
    proj_G = defaultdict(set)
    proj_Gf = defaultdict(set)

    S_loc = S
    C4_LO = 4
    C5_HI = 0
    C8_LO = 8

    for v6 in range(16):
        for v7 in range(16):
            for x3 in X3_SET:
                sx3 = S_loc[x3]
                for x7 in X7_SET:
                    sx7 = S_loc[x7]
                    for y3 in Y3_SET:
                        v3 = y3 ^ sx7 ^ v6 ^ C5_HI
                        for y7 in Y7_SET:
                            v2 = y7 ^ sx3 ^ v7 ^ C4_LO ^ C8_LO
                            sy3 = S_loc[y3]
                            sy7 = S_loc[y7]
                            for v0 in range(16):
                                v4 = v0 ^ v2 ^ v7 ^ C4_LO ^ x7
                                for v1 in range(16):
                                    v5 = v1 ^ v3 ^ v6 ^ x3

                                    # Fast inline forward of trajectory 'a' from i=2 to i=13 (mod 4 unrolled)
                                    # r=2..5 -> at r=5, k0^(5) = (x3, x7)
                                    # r=6..9 -> at r=9, k0^(9) = (y3, y7)
                                    # Let's step cleanly with flat ints from i=2 to i=13:
                                    a0, a1, b0, b1, c0, c1, d0, d1 = v0, v1, v2, v3, v4, v5, v6, v7
                                    # r=2 (mod 2)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a0 ^ b0, a1 ^ b1, c0, c1, d0, d1, a0, a1
                                    # r=3 (mod 3)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a0 ^ b0, a1 ^ b1, c0, c1, d0, d1, a0, a1
                                    # r=4 (mod 0, c_lo=4)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a1 ^ b0, a0 ^ b1 ^ 4, c0, c1, d0, d1, a0, a1
                                    # r=5 (mod 1, c_hi=0) -> a0==x3, a1==x7
                                    a0, a1, b0, b1, c0, c1, d0, d1 = sx3 ^ b0, sx7 ^ b1, c0, c1, d0, d1, a0, a1
                                    # r=6 (mod 2)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a0 ^ b0, a1 ^ b1, c0, c1, d0, d1, a0, a1
                                    # r=7 (mod 3)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a0 ^ b0, a1 ^ b1, c0, c1, d0, d1, a0, a1
                                    # r=8 (mod 0, c_lo=8)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a1 ^ b0, a0 ^ b1 ^ 8, c0, c1, d0, d1, a0, a1
                                    # r=9 (mod 1, c_hi=0) -> a0==y3, a1==y7
                                    a0, a1, b0, b1, c0, c1, d0, d1 = sy3 ^ b0, sy7 ^ b1, c0, c1, d0, d1, a0, a1
                                    # r=10 (mod 2)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a0 ^ b0, a1 ^ b1, c0, c1, d0, d1, a0, a1
                                    # r=11 (mod 3)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a0 ^ b0, a1 ^ b1, c0, c1, d0, d1, a0, a1
                                    # r=12 (mod 0, c_lo=12)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a1 ^ b0, a0 ^ b1 ^ 12, c0, c1, d0, d1, a0, a1

                                    # Check r=13 active S-box on trajectory 'a' (eliminates 75% immediately!)
                                    if not OK13[a0]:
                                        continue

                                    # r=13 (mod 1, c_hi=0)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = S_loc[a0] ^ b0, S_loc[a1] ^ b1, c0, c1, d0, d1, a0, a1
                                    # r=14 (mod 2)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a0 ^ b0, a1 ^ b1, c0, c1, d0, d1, a0, a1
                                    # r=15 (mod 3)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a0 ^ b0, a1 ^ b1, c0, c1, d0, d1, a0, a1
                                    # r=16 (mod 0, c_lo=0)
                                    a0, a1, b0, b1, c0, c1, d0, d1 = a1 ^ b0, a0 ^ b1, c0, c1, d0, d1, a0, a1

                                    # Check r=17 active S-box on trajectory 'a' (eliminates another 75%!)
                                    if not OK17[a0]:
                                        continue

                                    # Only ~6.25% reach full 4-trajectory exact verification
                                    st2_a = (v0, v1, v2, v3, v4, v5, v6, v7)
                                    st2_b = (v0 ^ dk2[0], v1 ^ dk2[1], v2 ^ dk2[2], v3 ^ dk2[3],
                                             v4 ^ dk2[4], v5 ^ dk2[5], v6 ^ dk2[6], v7 ^ dk2[7])
                                    st2_c = (v0 ^ nk2[0], v1 ^ nk2[1], v2 ^ nk2[2], v3 ^ nk2[3],
                                             v4 ^ nk2[4], v5 ^ nk2[5], v6 ^ nk2[6], v7 ^ nk2[7])
                                    st2_d = (st2_b[0] ^ nk2[0], st2_b[1] ^ nk2[1], st2_b[2] ^ nk2[2], st2_b[3] ^ nk2[3],
                                             st2_b[4] ^ nk2[4], st2_b[5] ^ nk2[5], st2_b[6] ^ nk2[6], st2_b[7] ^ nk2[7])

                                    s1_a = f0_step_bwd(st2_a, 1)
                                    s1_b = f0_step_bwd(st2_b, 1)
                                    s1_c = f0_step_bwd(st2_c, 1)
                                    s1_d = f0_step_bwd(st2_d, 1)

                                    s0_a = f0_step_bwd(s1_a, 0)
                                    s0_b = f0_step_bwd(s1_b, 0)
                                    s0_c = f0_step_bwd(s1_c, 0)
                                    s0_d = f0_step_bwd(s1_d, 0)

                                    dk0_ab = tuple(s0_a[k] ^ s0_b[k] for k in range(8))
                                    if dk0_ab != tuple(s0_c[k] ^ s0_d[k] for k in range(8)):
                                        continue
                                    nk0_ac = tuple(s0_a[k] ^ s0_c[k] for k in range(8))
                                    if nk0_ac != tuple(s0_b[k] ^ s0_d[k] for k in range(8)):
                                        continue

                                    cur_a, cur_b, cur_c, cur_d = st2_a, st2_b, st2_c, st2_d
                                    ok = True
                                    rk_f0 = {
                                        0: (s1_a[0], s1_a[1], s1_b[0], s1_b[1],
                                            s1_c[0], s1_c[1], s1_d[0], s1_d[1]),
                                        1: (st2_a[0], st2_a[1], st2_b[0], st2_b[1],
                                            st2_c[0], st2_c[1], st2_d[0], st2_d[1]),
                                    }

                                    for r in range(2, 22):
                                        cur_a = f0_step_fwd(cur_a, r)
                                        cur_b = f0_step_fwd(cur_b, r)
                                        cur_c = f0_step_fwd(cur_c, r)
                                        cur_d = f0_step_fwd(cur_d, r)
                                        nr = r + 1
                                        if nr <= 10:
                                            u_exp = upper_f0_diff[nr]
                                            if (tuple(cur_a[k] ^ cur_b[k] for k in range(8)) != u_exp or
                                                    tuple(cur_c[k] ^ cur_d[k] for k in range(8)) != u_exp):
                                                ok = False
                                                break
                                        if nr <= 20:
                                            l_exp = lower_f0_diff[nr]
                                            if (tuple(cur_a[k] ^ cur_c[k] for k in range(8)) != l_exp or
                                                    tuple(cur_b[k] ^ cur_d[k] for k in range(8)) != l_exp):
                                                ok = False
                                                break
                                        if r in (20, 21):
                                            rk_f0[r] = (cur_a[0], cur_a[1], cur_b[0], cur_b[1],
                                                        cur_c[0], cur_c[1], cur_d[0], cur_d[1])

                                    if not ok:
                                        continue

                                    rk20_j3 = (rk_f0[20][0], rk_f0[20][2], rk_f0[20][4], rk_f0[20][6])
                                    gf = rk20_j3 + rk_f0[21]
                                    g_all = rk_f0[0] + rk_f0[1] + gf

                                    key_diff_pair = (dk0_ab, nk0_ac)
                                    domain_cnt[key_diff_pair] += 1
                                    proj_G[key_diff_pair].add(g_all)
                                    proj_Gf[key_diff_pair].add(gf)

        print(f"Progress: v6 = {v6 + 1}/16 done ({time.time() - t0:.1f}s), valid states so far: {sum(domain_cnt.values())}", flush=True)

    pairs_out = []
    print("-" * 88)
    print(f"Total realizable (Delta K|_F0, Nabla K|_F0) pairs: {len(domain_cnt)}")
    print(f"{'Delta K|_F0':<12} {'Nabla K|_F0':<12} {'|Omega_K|_F0':>14} {'N_G(F0)':>12} {'N_Gf(F0)':>12} {'log2|Omega|':>12}")
    print("-" * 88)

    for (dk0, nk0), cnt in sorted(domain_cnt.items(), key=lambda kv: (-kv[1], kv[0])):
        dk_s = "".join(f"{x:X}" for x in dk0)
        nk_s = "".join(f"{x:X}" for x in nk0)
        ng = len(proj_G[(dk0, nk0)])
        ngf = len(proj_Gf[(dk0, nk0)])
        log2_full = 96.0 + math.log2(cnt)
        print(f"{dk_s:<12} {nk_s:<12} {cnt:>14} {ng:>12} {ngf:>12} {log2_full:>12.2f}")

        pairs_out.append({
            "delta_k_f0_hex": dk_s,
            "nabla_k_f0_hex": nk_s,
            "omega_k_f0": cnt,
            "log2_omega_k_f0": round(math.log2(cnt), 6),
            "log2_omega_k_full": round(log2_full, 6),
            "n_g_f0": ng,
            "log2_n_g_upper_bound_full": round(44.0 + math.log2(ng), 6),
            "n_gamma_f_f0": ngf,
            "log2_n_gamma_f_upper_bound_full": round(28.0 + math.log2(ngf), 6),
        })

    report = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "cipher": "Splight",
            "attack_rounds": "2+18+2=22",
            "source_distinguisher": "copt_new_8-2-8.json",
            "round_constant_convention": "c_i = i mod 32 (i=0..21)",
            "delta_kappa_hex": DELTA_KAPPA_HEX,
            "nabla_kappa_hex": NABLA_KAPPA_HEX,
            "elapsed_seconds": round(time.time() - t0, 3),
        },
        "summary": {
            "total_realizable_key_diff_pairs": len(pairs_out),
            "total_valid_f0_states_all_pairs": sum(p["omega_k_f0"] for p in pairs_out),
            "best_pair_by_domain_size": pairs_out[0] if pairs_out else None,
        },
        "pairs": pairs_out,
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print("-" * 88)
    print(f"Done in {time.time() - t0:.2f}s. Saved JSON report to: {out_path}", flush=True)


def main():
    default_out = Path(__file__).resolve().parent.parent / "results" / "f0_exact_count.json"
    parser = argparse.ArgumentParser(description="Fast exact F0-orbit enumeration for Splight RK 22r (COPT-new).")
    parser.add_argument("--out", type=Path, default=default_out, help="Output JSON path.")
    args = parser.parse_args()
    run_exact_f0_enumeration(args.out)


if __name__ == "__main__":
    main()
