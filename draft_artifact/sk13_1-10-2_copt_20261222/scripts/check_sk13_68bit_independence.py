
"""
Verify algebraic independence, exact surjectivity (N_G = 2^68), exact preimage uniformity
(|K(g)| = 2^60 for every g in {0,1}^68), and direct O(1)-per-preimage closed-form inversion
for Splight SK 13-round (1+10+2) 68-bit subkeys:
  (Q_0[0,1,2,3,6], Q_11[0,2,3,6], Q_12[0..7]), where Q_i = RK_i, c_i = i mod 32.

Pure Python 3, zero external dependencies.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

BUILTIN_SBOX = [
    0xA, 0xD, 0xC, 0xF,
    0x9, 0xE, 0x1, 0x0,
    0x7, 0x2, 0x5, 0x4,
    0x3, 0x6, 0xB, 0x8,
]
I0 = (0, 1, 2, 3, 6)
I11 = (0, 2, 3, 6)
I12 = (0, 1, 2, 3, 4, 5, 6, 7)

# Disjoint partition of the 80 remaining bits: (Q_11[1,4,5,7], Q_10[0..7], Q_9[0..7])
FREE_EQ_VARS = [
    (11, 1), (10, 2),  # Eq 0 -> Q_0[0]: solved Q_9[3]
    (10, 3),           # Eq 1 -> Q_0[1]: solved Q_9[4]
    (10, 4),           # Eq 2 -> Q_0[2]: solved Q_9[5]
    (11, 7), (10, 0),  # Eq 3 -> Q_0[6]: solved Q_9[1]
    (11, 4), (10, 5),  # Eq 4 -> Q_0[3]: solved Q_9[6]
]
SOLVED_VARS = [(9, 3), (9, 4), (9, 5), (9, 1), (9, 6)]
UNUSED_VARS = [(11, 5), (10, 6), (9, 7), (10, 7), (9, 0), (10, 1), (9, 2)]


def xor_nibbles(a: Sequence[int], b: Sequence[int]) -> List[int]:
    return [(x ^ y) & 0xF for x, y in zip(a, b)]


def rot_left(x: Sequence[int], s: int) -> List[int]:
    s %= len(x)
    return list(x[s:]) + list(x[:s])


class SplightKS:
    def __init__(self, enc_py_path: Optional[Path] = None) -> None:
        self.source = "builtin_fallback (matching enc.py)"
        self.sbox = BUILTIN_SBOX[:]
        self.key_shift = 1
        self.key_sbox_positions = (3, 7)
        self.round_const_bits = 5
        self.round_const_start = 0

        candidates: List[Path] = []
        if enc_py_path is not None:
            candidates.append(enc_py_path)
        else:
            here = Path(__file__).resolve().parent
            candidates.extend([
                here / "enc.py",
                here.parent / "enc.py",
                here.parent / "source_frozen" / "enc.py",
                Path("Splight_implement/implement_py/enc.py"),
            ])
        for cand in candidates:
            if cand.is_file():
                spec = importlib.util.spec_from_file_location("splight_enc_ext", str(cand))
                if spec and spec.loader:
                    mod = importlib.util.module_from_spec(spec)
                    sys.modules[spec.name] = mod
                    spec.loader.exec_module(mod)
                    params = mod.SplightParams()
                    self.sbox = list(params.sbox)
                    self.key_shift = params.key_shift
                    self.key_sbox_positions = tuple(params.key_sbox_positions)
                    self.round_const_bits = params.round_const_bits
                    self.round_const_start = params.round_const_start
                    self.source = f"loaded_from:{cand}"
                    break

        self.inv_sbox = [0] * 16
        for x, y in enumerate(self.sbox):
            self.inv_sbox[y] = x

    def round_const(self, round_index: int) -> List[int]:
        val = (self.round_const_start + round_index) & ((1 << self.round_const_bits) - 1)
        return [(val >> (4 * (7 - i))) & 0xF for i in range(8)]

    def key_core(self, k0: Sequence[int]) -> List[int]:
        y = list(k0)
        for pos in self.key_sbox_positions:
            y[pos] = self.sbox[y[pos]]
        return rot_left(y, self.key_shift)

    def key_schedule(self, mk_nibbles: Sequence[int], rounds: int = 13) -> List[List[int]]:
        k0, k1, k2, k3 = (
            list(mk_nibbles[0:8]),
            list(mk_nibbles[8:16]),
            list(mk_nibbles[16:24]),
            list(mk_nibbles[24:32]),
        )
        rks: List[List[int]] = []
        for r in range(rounds):
            c = self.round_const(r)
            new_k0 = xor_nibbles(xor_nibbles(self.key_core(k0), k1), c)
            k0, k1, k2, k3 = new_k0, k2, k3, k0
            rks.append(k0)
        return rks

    def inv_key_step(self, q_i: Sequence[int], q_im1: Sequence[int], i: int) -> List[int]:
        return xor_nibbles(xor_nibbles(q_i, self.key_core(q_im1)), self.round_const(i))

    def recover_master_key_from_q0_q3(
        self, q0: Sequence[int], q1: Sequence[int], q2: Sequence[int], q3: Sequence[int]
    ) -> List[int]:
        u0 = xor_nibbles(xor_nibbles(q3, self.key_core(q2)), self.round_const(3))
        v0 = xor_nibbles(xor_nibbles(q0, self.key_core(u0)), self.round_const(0))
        w0 = xor_nibbles(xor_nibbles(q1, self.key_core(q0)), self.round_const(1))
        t0 = xor_nibbles(xor_nibbles(q2, self.key_core(q1)), self.round_const(2))
        return u0 + v0 + w0 + t0


def check_partition() -> Dict:
    all_80 = (
        {(11, j) for j in (1, 4, 5, 7)}
        | {(10, j) for j in range(8)}
        | {(9, j) for j in range(8)}
    )
    parts = [set(FREE_EQ_VARS), set(SOLVED_VARS), set(UNUSED_VARS)]
    assert parts[0].isdisjoint(parts[1])
    assert parts[0].isdisjoint(parts[2])
    assert parts[1].isdisjoint(parts[2])
    assert (parts[0] | parts[1] | parts[2]) == all_80
    assert len(I0) + len(I11) + len(I12) == 17
    return {
        "status": "PASS",
        "free_eq_nibbles": [f"Q{r}[{j}]" for r, j in FREE_EQ_VARS],
        "solved_nibbles": [f"Q{r}[{j}]" for r, j in SOLVED_VARS],
        "unused_nibbles": [f"Q{r}[{j}]" for r, j in UNUSED_VARS],
        "bit_accounting": {
            "target_subkey_bits": 68,
            "free_eq_bits": len(FREE_EQ_VARS) * 4,
            "solved_bits": len(SOLVED_VARS) * 4,
            "unused_bits": len(UNUSED_VARS) * 4,
            "total_preimage_bits_per_candidate": (len(FREE_EQ_VARS) + len(UNUSED_VARS)) * 4,
        },
    }


def verify_closed_form_and_inverses(ks: SplightKS, rng: random.Random, trials: int = 5000) -> Dict:
    S = ks.sbox
    Sinv = ks.inv_sbox
    c12_6 = ks.round_const(12)[6]
    c11_7 = ks.round_const(11)[7]
    c8_6 = ks.round_const(8)[6]
    c7_7 = ks.round_const(7)[7]
    c4_6 = ks.round_const(4)[6]

    # 1) Finite-difference support check on full backward key schedule
    claimed_support = {
        0: {(12, 0), (11, 1), (10, 2), (9, 3)},
        1: {(12, 1), (11, 2), (10, 3), (9, 4)},
        2: {(12, 2), (11, 3), (10, 4), (9, 5)},
        6: {(12, 6), (11, 7), (10, 0), (9, 1)},
        3: {(12, 3), (11, 4), (10, 5), (9, 6)},
    }
    for _ in range(50):
        base_q = {r: [rng.randrange(16) for _ in range(8)] for r in (9, 10, 11, 12)}
        for i in range(12, 3, -1):
            base_q[i - 4] = ks.inv_key_step(base_q[i], base_q[i - 1], i)
        for r in (9, 10, 11, 12):
            for j in range(8):
                mod_q = {rr: list(vv) for rr, vv in base_q.items() if rr in (9, 10, 11, 12)}
                mod_q[r][j] ^= rng.randint(1, 15)
                for i in range(12, 3, -1):
                    mod_q[i - 4] = ks.inv_key_step(mod_q[i], mod_q[i - 1], i)
                for tgt_j, supp in claimed_support.items():
                    if (r, j) not in supp:
                        assert mod_q[0][tgt_j] == base_q[0][tgt_j], (
                            f"Unexpected dependency: Q{r}[{j}] affected Q0[{tgt_j}]"
                        )

    # 2) Forward closed-form check against full 13-round key schedule
    for _ in range(trials):
        mk = [rng.randrange(16) for _ in range(32)]
        q = ks.key_schedule(mk, 13)
        q0_0 = q[12][0] ^ q[11][1] ^ q[10][2] ^ S[q[9][3]]
        q0_1 = q[12][1] ^ q[11][2] ^ S[q[10][3] ^ q[9][4]]
        q0_2 = q[12][2] ^ S[q[11][3]] ^ S[q[11][3] ^ q[10][4]] ^ S[q[11][3] ^ q[9][5]]
        q0_6 = (
            q[12][6] ^ S[q[11][7]] ^ c12_6
            ^ S[q[11][7] ^ q[10][0] ^ c11_7] ^ c8_6
            ^ S[q[11][7] ^ q[9][1] ^ c11_7 ^ c7_7] ^ c4_6
        )
        q0_3 = q[12][3] ^ q[11][4] ^ q[10][5] ^ q[9][6]
        assert (q0_0, q0_1, q0_2, q0_3, q0_6) == tuple(q[0][j] for j in I0)

    # 3) Direct O(1) inversion check on random 68-bit targets and random 60 free bits
    inversion_trials = 2000
    for _ in range(inversion_trials):
        g0 = {j: rng.randrange(16) for j in I0}
        g11 = {j: rng.randrange(16) for j in I11}
        g12 = [rng.randrange(16) for _ in range(8)]

        qs: Dict[int, List[int]] = {12: g12[:], 11: [0] * 8, 10: [0] * 8, 9: [0] * 8}
        for j, v in g11.items():
            qs[11][j] = v
        for r, j in FREE_EQ_VARS + UNUSED_VARS:
            qs[r][j] = rng.randrange(16)

        qs[9][3] = Sinv[g0[0] ^ qs[12][0] ^ qs[11][1] ^ qs[10][2]]
        qs[9][4] = qs[10][3] ^ Sinv[g0[1] ^ qs[12][1] ^ qs[11][2]]
        qs[9][5] = qs[11][3] ^ Sinv[g0[2] ^ qs[12][2] ^ S[qs[11][3]] ^ S[qs[11][3] ^ qs[10][4]]]
        qs[9][1] = qs[11][7] ^ c11_7 ^ c7_7 ^ Sinv[
            g0[6] ^ qs[12][6] ^ S[qs[11][7]] ^ c12_6
            ^ S[qs[11][7] ^ qs[10][0] ^ c11_7] ^ c8_6 ^ c4_6
        ]
        qs[9][6] = g0[3] ^ qs[12][3] ^ qs[11][4] ^ qs[10][5]

        for i in range(12, 3, -1):
            qs[i - 4] = ks.inv_key_step(qs[i], qs[i - 1], i)
        mk = ks.recover_master_key_from_q0_q3(qs[0], qs[1], qs[2], qs[3])
        rks_fwd = ks.key_schedule(mk, 13)
        assert rks_fwd[12] == g12
        assert all(rks_fwd[11][j] == g11[j] for j in I11)
        assert all(rks_fwd[0][j] == g0[j] for j in I0)

    # 4) Exhaustive count uniformity on all 5 disjoint 4-nibble (2^16) blocks
    eq0_counts = [0] * 256
    for q12_0 in range(16):
        for q11_1 in range(16):
            for q10_2 in range(16):
                for q9_3 in range(16):
                    eq0_counts[(q12_0 << 4) | (q12_0 ^ q11_1 ^ q10_2 ^ S[q9_3])] += 1
    assert all(c == 256 for c in eq0_counts)

    eq1_counts = [0] * 4096
    for q12_1 in range(16):
        for q11_2 in range(16):
            for q10_3 in range(16):
                for q9_4 in range(16):
                    eq1_counts[(q12_1 << 8) | (q11_2 << 4) | (q12_1 ^ q11_2 ^ S[q10_3 ^ q9_4])] += 1
    assert all(c == 16 for c in eq1_counts)

    eq2_counts = [0] * 4096
    for q12_2 in range(16):
        for q11_3 in range(16):
            for q10_4 in range(16):
                for q9_5 in range(16):
                    q0_2 = q12_2 ^ S[q11_3] ^ S[q11_3 ^ q10_4] ^ S[q11_3 ^ q9_5]
                    eq2_counts[(q12_2 << 8) | (q11_3 << 4) | q0_2] += 1
    assert all(c == 16 for c in eq2_counts)

    eq3_counts = [0] * 256
    for q12_6 in range(16):
        for q11_7 in range(16):
            for q10_0 in range(16):
                for q9_1 in range(16):
                    q0_6 = (
                        q12_6 ^ S[q11_7] ^ c12_6
                        ^ S[q11_7 ^ q10_0 ^ c11_7] ^ c8_6
                        ^ S[q11_7 ^ q9_1 ^ c11_7 ^ c7_7] ^ c4_6
                    )
                    eq3_counts[(q12_6 << 4) | q0_6] += 1
    assert all(c == 256 for c in eq3_counts)

    eq4_counts = [0] * 256
    for q12_3 in range(16):
        for q11_4 in range(16):
            for q10_5 in range(16):
                for q9_6 in range(16):
                    eq4_counts[(q12_3 << 4) | (q12_3 ^ q11_4 ^ q10_5 ^ q9_6)] += 1
    assert all(c == 256 for c in eq4_counts)

    c_pair_str = f"{c11_7 ^ c7_7:X}"
    c_base_str = f"{c12_6 ^ c8_6 ^ c4_6:X}"
    c11_7_str = f"{c11_7:X}"
    return {
        "status": "PASS",
        "constants_in_eq3": {
            "c12[6]": f"{c12_6:X}",
            "c11[7]": c11_7_str,
            "c8[6]": f"{c8_6:X}",
            "c7[7]": f"{c7_7:X}",
            "c4[6]": f"{c4_6:X}",
            "c11[7]^c7[7]": c_pair_str,
            "c12[6]^c8[6]^c4[6]": c_base_str,
        },
        "support_independence_random_trials": 50,
        "forward_closed_form_trials": trials,
        "direct_inversion_trials": inversion_trials,
        "exhaustive_factor_counts": {
            "eq0_Q0[0]_preimages_per_(Q12[0],Q0[0])": 256,
            "eq1_Q0[1]_preimages_per_(Q12[1],Q11[2],Q0[1])": 16,
            "eq2_Q0[2]_preimages_per_(Q12[2],Q11[3],Q0[2])": 16,
            "eq3_Q0[6]_preimages_per_(Q12[6],Q0[6])": 256,
            "eq4_Q0[3]_preimages_per_(Q12[3],Q0[3])": 256,
            "unused_7_nibbles_multiplier": 1 << 28,
            "exact_product_preimages_per_68bit_g": "2^8 * 2^4 * 2^4 * 2^8 * 2^8 * 2^28 = 2^60",
        },
        "closed_form_equations": {
            "Q0[0]": "Q12[0] ^ Q11[1] ^ Q10[2] ^ S(Q9[3])",
            "Q0[1]": "Q12[1] ^ Q11[2] ^ S(Q10[3] ^ Q9[4])",
            "Q0[2]": "Q12[2] ^ S(Q11[3]) ^ S(Q11[3] ^ Q10[4]) ^ S(Q11[3] ^ Q9[5])",
            "Q0[6]": (
                f"Q12[6] ^ S(Q11[7]) ^ S(Q11[7] ^ Q10[0] ^ {c11_7_str}) "
                f"^ S(Q11[7] ^ Q9[1] ^ {c_pair_str}) ^ {c_base_str}"
            ),
            "Q0[3]": "Q12[3] ^ Q11[4] ^ Q10[5] ^ Q9[6]",
        },
        "recovery_complexity_implication": {
            "realizable_key_space_N_G": "2^68 (exact, zero algebraic bridges)",
            "preimage_size_every_g": "2^60 (exact uniform for ALL g in {0,1}^68)",
            "naive_ciphertext_grouping_enumeration": "F_keep * 2^80 (requires h > 20 to stay below 2^128)",
            "optimized_direct_inversion_enumeration": "R_h * 2^60 = 2^(128-h) (strictly < 2^128 for any h >= 1)",
        },
    }


def verify_slice_equivalence(ks: SplightKS, rng: random.Random) -> Dict:
    """
    Exhaustively compare full backward KS enumeration (2^12 = 4096 candidates on
    (Q11[7], Q10[0], Q9[1])) against direct O(1) closed-form inversion (2^8 = 256 solutions).
    """
    S = ks.sbox
    Sinv = ks.inv_sbox
    c12_6 = ks.round_const(12)[6]
    c11_7 = ks.round_const(11)[7]
    c8_6 = ks.round_const(8)[6]
    c7_7 = ks.round_const(7)[7]
    c4_6 = ks.round_const(4)[6]

    g12 = [rng.randrange(16) for _ in range(8)]
    g11 = {j: rng.randrange(16) for j in I11}
    g0 = {j: rng.randrange(16) for j in I0}

    base_qs: Dict[int, List[int]] = {12: g12[:], 11: [0] * 8, 10: [0] * 8, 9: [0] * 8}
    for j, v in g11.items():
        base_qs[11][j] = v
    for r, j in UNUSED_VARS:
        base_qs[r][j] = rng.randrange(16)
    for r, j in ((11, 1), (10, 2), (10, 3), (10, 4), (11, 4), (10, 5)):
        base_qs[r][j] = rng.randrange(16)

    base_qs[9][3] = Sinv[g0[0] ^ base_qs[12][0] ^ base_qs[11][1] ^ base_qs[10][2]]
    base_qs[9][4] = base_qs[10][3] ^ Sinv[g0[1] ^ base_qs[12][1] ^ base_qs[11][2]]
    base_qs[9][5] = base_qs[11][3] ^ Sinv[
        g0[2] ^ base_qs[12][2] ^ S[base_qs[11][3]] ^ S[base_qs[11][3] ^ base_qs[10][4]]
    ]
    base_qs[9][6] = g0[3] ^ base_qs[12][3] ^ base_qs[11][4] ^ base_qs[10][5]

    set_bruteforce = set()
    for q11_7 in range(16):
        for q10_0 in range(16):
            for q9_1 in range(16):
                qs = {r: list(v) for r, v in base_qs.items()}
                qs[11][7], qs[10][0], qs[9][1] = q11_7, q10_0, q9_1
                for i in range(12, 3, -1):
                    qs[i - 4] = ks.inv_key_step(qs[i], qs[i - 1], i)
                if all(qs[0][j] == g0[j] for j in I0):
                    set_bruteforce.add((q11_7, q10_0, q9_1))

    set_direct = set()
    for q11_7 in range(16):
        for q10_0 in range(16):
            q9_1 = q11_7 ^ c11_7 ^ c7_7 ^ Sinv[
                g0[6] ^ g12[6] ^ S[q11_7] ^ c12_6
                ^ S[q11_7 ^ q10_0 ^ c11_7] ^ c8_6 ^ c4_6
            ]
            set_direct.add((q11_7, q10_0, q9_1))

    assert set_bruteforce == set_direct and len(set_direct) == 256

    sample = next(iter(sorted(set_direct)))
    qs = {r: list(v) for r, v in base_qs.items()}
    qs[11][7], qs[10][0], qs[9][1] = sample
    for i in range(12, 3, -1):
        qs[i - 4] = ks.inv_key_step(qs[i], qs[i - 1], i)
    mk = ks.recover_master_key_from_q0_q3(qs[0], qs[1], qs[2], qs[3])
    rks_fwd = ks.key_schedule(mk, 13)
    assert rks_fwd[12] == g12
    assert all(rks_fwd[11][j] == g11[j] for j in I11)
    assert all(rks_fwd[0][j] == g0[j] for j in I0)

    return {
        "status": "PASS",
        "bruteforce_space": 4096,
        "matched_solutions_bruteforce": len(set_bruteforce),
        "matched_solutions_direct": len(set_direct),
        "exact_set_equality": True,
        "recovered_master_key_forward_check": "PASS",
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Verify SK 13r (1+10+2) 68-bit subkey independence & exact inversion."
    )
    parser.add_argument("--enc-py", type=Path, default=None, help="Optional path to Splight enc.py")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "results" / "sk13_68bit_independence.json",
        help="Output JSON report path",
    )
    parser.add_argument("--seed", type=int, default=20261222)
    args = parser.parse_args()

    ks = SplightKS(args.enc_py)
    rng = random.Random(args.seed)

    report = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "cipher": "Splight",
            "attack_rounds": "1+10+2=13",
            "setting": "SK (68-bit subkey: Q_0[0,1,2,3,6], Q_11[0,2,3,6], Q_12[0..7])",
            "cipher_source": ks.source,
            "round_constant_convention": "c_i = i mod 32 (i=0..12)",
            "seed": args.seed,
        },
        "variable_partition": check_partition(),
        "closed_form_proof_and_checks": verify_closed_form_and_inverses(ks, rng),
        "slice_equivalence_check": verify_slice_equivalence(ks, rng),
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[PASS] Saved verification report to: {args.out}")
    print(json.dumps({
        "cipher_source": report["metadata"]["cipher_source"],
        "realizable_key_space_N_G": report["closed_form_proof_and_checks"]["recovery_complexity_implication"]["realizable_key_space_N_G"],
        "preimage_size_every_g": report["closed_form_proof_and_checks"]["recovery_complexity_implication"]["preimage_size_every_g"],
        "slice_equivalence": report["slice_equivalence_check"]["exact_set_equality"],
        "constants_in_eq3": report["closed_form_proof_and_checks"]["constants_in_eq3"],
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
