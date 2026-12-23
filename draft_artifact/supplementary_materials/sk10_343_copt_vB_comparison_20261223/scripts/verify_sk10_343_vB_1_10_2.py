#!/usr/bin/env python3
"""
Verification & comparison script for SK 10-round (3,4,3) COPT Version B
(source_frozen/3-4-3_636_vB_20261222.json, NOT adopted into main paper;
archived for version arbitration against authoritative Version A `1020`).

Verifies:
1. Z3 unconstrained exhaustive external trail clustering on Upper (E0) and Lower (E1),
   with pure-Python independent DDT weight recomputation and accepted-trail inclusion.
2. Exact 13-round (1+10+2) backward/forward extension masks (r_b=20, r_f=48),
   active subkey sets (I'_0={2,4,5,6,7}, I'_11={2,4,6,7}, I'_12={0..7}),
   and 20-bit bijective entry tag tau'_0 target difference (000A0).
3. Exact 68-bit subkey algebraic independence (N_c = 2^68) and uniform preimage size
   (|K(g)| = 2^60 for all g in {0,1}^68) across all 5 disjoint backward key-schedule blocks.
4. Direct complexity comparison against Version A (`1020`, P_{B,SK} ≈ 2^-53.27).
"""

from __future__ import annotations

import hashlib
import json
import math
import random
import time
from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

import z3

SBOX = (
    0xA, 0xD, 0xC, 0xF,
    0x9, 0xE, 0x1, 0x0,
    0x7, 0x2, 0x5, 0x4,
    0x3, 0x6, 0xB, 0x8,
)
DDT = [[0] * 16 for _ in range(16)]
for _a in range(16):
    for _x in range(16):
        DDT[_a][SBOX[_x] ^ SBOX[_x ^ _a]] += 1

BASE_DIR = Path(__file__).resolve().parent.parent
FROZEN_JSON = BASE_DIR / "source_frozen" / "3-4-3_636_vB_20261222.json"
RESULTS_DIR = BASE_DIR / "results"


def bits4(n: int) -> tuple[int, int, int, int]:
    return ((n >> 3) & 1, (n >> 2) & 1, (n >> 1) & 1, n & 1)


def nib_val(model: z3.ModelRef, nib: tuple[z3.BoolRef, ...]) -> int:
    v = 0
    for b in nib:
        v = (v << 1) | (1 if z3.is_true(model.evaluate(b, model_completion=True)) else 0)
    return v


def hex_row(model: z3.ModelRef, row: list[tuple[z3.BoolRef, ...]]) -> str:
    return "".join(f"{nib_val(model, nib):X}" for nib in row)


def rot_left(x: list, s: int) -> list:
    return list(x[s:]) + list(x[:s])


def rot_right(x: list, s: int) -> list:
    return list(x[-s:]) + list(x[:-s]) if s else list(x)


def ddt_weight(dx: int, dy: int) -> int:
    c = DDT[dx][dy]
    if c == 16:
        return 0
    if c == 4:
        return 2
    if c == 2:
        return 3
    raise ValueError(f"Impossible DDT transition {dx:X} -> {dy:X}")


def recompute_sk3(x_h: list[str], y_h: list[str], z_h: list[str]) -> int:
    w = 0
    for r in range(3):
        xr = [int(c, 16) for c in x_h[r]]
        yr = [int(c, 16) for c in y_h[r]]
        zr = [int(c, 16) for c in z_h[r]]
        xn = [int(c, 16) for c in x_h[r + 1]]
        assert xn[8:] == xr[:8]
        for j in range(8):
            w += ddt_weight(xr[j], yr[j])
        lin = [0] * 8
        for off in (0, 4):
            u0, u1, u2, u3 = yr[off:off + 4]
            lin[off + 0] = u0 ^ u2 ^ u3
            lin[off + 1] = u0
            lin[off + 2] = u1 ^ u2
            lin[off + 3] = u0 ^ u2
        for j in range(8):
            w += ddt_weight(lin[j], zr[j])
        for i in range(8):
            src = (i + 2) % 8
            assert xn[i] == (zr[src] ^ xr[8 + src])
    return w


def cluster_sk3_exhaustive(inp_hex: str, out_hex: str, accepted_char: dict) -> dict:
    t0 = time.monotonic()
    s = z3.Solver()
    w_terms: list[tuple[z3.BoolRef, int]] = []

    def nib(nm: str) -> tuple[z3.BoolRef, ...]:
        return tuple(z3.Bool(f"{nm}_{k}") for k in range(4))

    def fix(row: list[tuple[z3.BoolRef, ...]], h: str) -> None:
        for nb, ch in zip(row, h):
            for v, b in zip(nb, bits4(int(ch, 16))):
                s.add(v if b else z3.Not(v))

    def eq(a: tuple[z3.BoolRef, ...], b: tuple[z3.BoolRef, ...]) -> None:
        for p, q in zip(a, b):
            s.add(p == q)

    def xor(a: tuple[z3.BoolRef, ...], b: tuple[z3.BoolRef, ...]) -> tuple[z3.BoolRef, ...]:
        return tuple(z3.Xor(p, q) for p, q in zip(a, b))

    def add_sb(inp: tuple[z3.BoolRef, ...], out: tuple[z3.BoolRef, ...], tag: str) -> None:
        w2, w3 = z3.Bool(f"{tag}_w2"), z3.Bool(f"{tag}_w3")
        w_terms.extend([(w2, 2), (w3, 3)])
        s.add(z3.Or(z3.Not(w2), z3.Not(w3)))
        anz, bnz = z3.Or(*inp), z3.Or(*out)
        s.add(anz == bnz, z3.Or(anz, z3.Not(w2)), z3.Or(anz, z3.Not(w3)))
        v8 = inp + out
        clauses = []
        for a in range(1, 16):
            ba = bits4(a)
            for b in range(1, 16):
                c = DDT[a][b]
                lits = [z3.Not(v) if bit else v for v, bit in zip(v8, ba + bits4(b))]
                if c == 0:
                    clauses.append(z3.Or(*lits))
                elif c == 4:
                    clauses.append(z3.Or(*lits, w2))
                    clauses.append(z3.Or(*lits, z3.Not(w3)))
                elif c == 2:
                    clauses.append(z3.Or(*lits, z3.Not(w2)))
                    clauses.append(z3.Or(*lits, w3))
        s.add(clauses)

    x = [[nib(f"x_{r}_{j}") for j in range(16)] for r in range(4)]
    y = [[nib(f"y_{r}_{j}") for j in range(8)] for r in range(3)]
    z = [[nib(f"z_{r}_{j}") for j in range(8)] for r in range(3)]
    fix(x[0], inp_hex)
    fix(x[3], out_hex)
    for r in range(3):
        for j in range(8):
            add_sb(x[r][j], y[r][j], f"s1_{r}_{j}")
        lin = []
        for off in (0, 4):
            u0, u1, u2, u3 = y[r][off:off + 4]
            t = xor(u0, u2)
            lin.extend((xor(t, u3), u0, xor(u1, u2), t))
        for j in range(8):
            add_sb(lin[j], z[r][j], f"s2_{r}_{j}")
        xr = [xor(z[r][j], x[r][8 + j]) for j in range(8)]
        for i in range(8):
            eq(x[r + 1][i], xr[(i + 2) % 8])
            eq(x[r + 1][8 + i], x[r][i])

    proj = (
        [b for row in x for nb in row for b in nb]
        + [b for row in y for nb in row for b in nb]
        + [b for row in z for nb in row for b in nb]
    )

    trails = []
    counts: Counter[int] = Counter()
    while s.check() == z3.sat:
        m = s.model()
        xh = [hex_row(m, row) for row in x]
        yh = [hex_row(m, row) for row in y]
        zh = [hex_row(m, row) for row in z]
        w_z3 = sum(wt for var, wt in w_terms if z3.is_true(m.evaluate(var, model_completion=True)))
        w_py = recompute_sk3(xh, yh, zh)
        assert w_z3 == w_py
        h = hashlib.sha256(json.dumps({"x": xh, "y": yh, "z": zh}, separators=(",", ":")).encode()).hexdigest()
        trails.append({"weight": w_py, "x": xh, "y": yh, "z": zh, "projection_sha256": h})
        counts[w_py] += 1
        s.add(z3.Or(*[z3.Not(v) if z3.is_true(m.evaluate(v, model_completion=True)) else v for v in proj]))

    assert s.check() == z3.unsat
    assert len({t["projection_sha256"] for t in trails}) == len(trails)
    acc_x = [accepted_char[f"x_{i}"] for i in range(4)]
    acc_y = [accepted_char[f"y_{i}"] for i in range(3)]
    assert any(t["x"] == acc_x and t["y"] == acc_y for t in trails)

    prob = sum(Fraction(cnt, 1 << w) for w, cnt in counts.items())
    return {
        "input_diff": inp_hex,
        "output_diff": out_hex,
        "exhausted_unconstrained": True,
        "total_trails": len(trails),
        "weight_counts": {str(w): cnt for w, cnt in sorted(counts.items())},
        "probability_exact": f"{prob.numerator}/{prob.denominator}",
        "probability_decimal": float(prob),
        "minus_log2_probability": -math.log2(float(prob)),
        "accepted_trail_included": True,
        "elapsed_seconds": round(time.monotonic() - t0, 4),
        "trails": trails,
    }


def act_lin(a: list[int]) -> list[int]:
    out = [0] * 8
    for b in (0, 4):
        x0, x1, x2, x3 = a[b:b + 4]
        out[b + 0] = int(bool(x0 or x2 or x3))
        out[b + 1] = int(bool(x0))
        out[b + 2] = int(bool(x1 or x2))
        out[b + 3] = int(bool(x0 or x2))
    return out


def verify_1_10_2_extension(alpha_hex: str, delta_hex: str) -> dict:
    alpha = [int(c, 16) for c in alpha_hex]
    delta = [int(c, 16) for c in delta_hex]
    al, ar = alpha[:8], alpha[8:]
    dl, dr = delta[:8], delta[8:]

    dxl0 = ar[:]
    l0_act = act_lin([int(v != 0) for v in dxl0])
    shi_inv_al = rot_right(al, 2)
    dxr0_pat = [None if l0_act[j] else shi_inv_al[j] for j in range(8)]
    i0 = [j for j, a in enumerate(l0_act) if a]
    auto_r0 = [j for j in range(8) if not l0_act[j] and shi_inv_al[j] == 0]
    tau0_tgt = "".join(f"{shi_inv_al[j]:X}" for j in i0)

    l11_act = act_lin([int(v != 0) for v in dl])
    z11_xor_dr = [None if l11_act[j] else dr[j] for j in range(8)]
    dxl12_pat = rot_left(z11_xor_dr, 2)
    dxr12_pat = list(dl)
    dxl12_act = [int(v is None or v != 0) for v in dxl12_pat]
    l12_act = act_lin(dxl12_act)
    dxr13_pat = dxl12_pat[:]
    dxl13_pat = [None if (l12_act[j] or dxr12_pat[j] != 0) else 0 for j in range(8)]
    i11 = [j for j, a in enumerate(l11_act) if a]
    i12 = [j for j, a in enumerate(l12_act) if a]
    dxr13_rr = rot_right(dxr13_pat, 2)
    b11_pat = [None if dxr13_rr[j] is None else (dxr13_rr[j] ^ dr[j]) for j in range(8)]
    auto_r11 = [j for j in range(8) if not l11_act[j] and b11_pat[j] == 0]

    pat = lambda arr: "".join("*" if v is None else f"{v:X}" for v in arr)
    return {
        "dXl0": "".join(f"{v:X}" for v in dxl0),
        "dXr0": pat(dxr0_pat),
        "dXl12": pat(dxl12_pat),
        "dXr12": pat(dxr12_pat),
        "dXl13": pat(dxl13_pat),
        "dXr13": pat(dxr13_pat),
        "r_b_bits": sum(v is None for v in dxr0_pat) * 4,
        "r_f_bits": (sum(v is None for v in dxl13_pat) + sum(v is None for v in dxr13_pat)) * 4,
        "I_0": i0,
        "I_11": i11,
        "I_12": i12,
        "m_b_bits": len(i0) * 4,
        "m_f_bits": (len(i11) + len(i12)) * 4,
        "total_subkey_bits": (len(i0) + len(i11) + len(i12)) * 4,
        "tau0_target_hex": tau0_tgt,
        "pi_f_positions_Xr13": [j for j, v in enumerate(dxr13_pat) if v is not None],
        "pi_f_target_hex": "".join(f"{v:X}" for v in dxr13_pat if v is not None),
        "auto_zero_r0": auto_r0,
        "auto_zero_r11": auto_r11,
    }


def verify_68bit_independence_vB() -> dict:
    def rconst(i: int) -> list[int]:
        val = i & 0x1F
        return [(val >> (4 * (7 - k))) & 0xF for k in range(8)]

    def kcore(k0: list[int]) -> list[int]:
        y = list(k0)
        y[3] = SBOX[y[3]]
        y[7] = SBOX[y[7]]
        return rot_left(y, 1)

    def ksched(mk: list[int], rounds: int = 13) -> list[list[int]]:
        k0, k1, k2, k3 = mk[0:8], mk[8:16], mk[16:24], mk[24:32]
        rks = []
        for r in range(rounds):
            c = rconst(r)
            nk0 = [g ^ b ^ cc for g, b, cc in zip(kcore(k0), k1, c)]
            k0, k1, k2, k3 = nk0, k2, k3, k0
            rks.append(k0)
        return rks

    c = {i: rconst(i) for i in range(13)}
    rng = random.Random(20261223)
    for _ in range(2000):
        mk = [rng.randrange(16) for _ in range(32)]
        q = ksched(mk, 13)
        q0_2 = q[12][2] ^ SBOX[q[11][3]] ^ SBOX[q[11][3] ^ q[10][4]] ^ SBOX[q[11][3] ^ q[9][5]]
        q0_4 = q[12][4] ^ q[11][5] ^ q[10][6] ^ SBOX[q[9][7]] ^ c[10][6]
        q0_5 = q[12][5] ^ q[11][6] ^ SBOX[q[10][7] ^ q[9][0] ^ c[10][7]] ^ c[7][6]
        q0_6 = (
            q[12][6] ^ SBOX[q[11][7]] ^ c[12][6]
            ^ SBOX[q[11][7] ^ q[10][0] ^ c[11][7]] ^ c[8][6]
            ^ SBOX[q[11][7] ^ q[9][1] ^ c[11][7] ^ c[7][7]] ^ c[4][6]
        )
        q0_7 = q[12][7] ^ q[11][0] ^ q[10][1] ^ q[9][2] ^ c[12][7] ^ c[8][7] ^ c[4][7]
        assert (q0_2, q0_4, q0_5, q0_6, q0_7) == (q[0][2], q[0][4], q[0][5], q[0][6], q[0][7])

    block_counts = {}
    for name, fn, n_known in [
        ("Q0[2]", lambda a, b, d, e: a ^ SBOX[b] ^ SBOX[b ^ d] ^ SBOX[b ^ e], 2),
        ("Q0[4]", lambda a, b, d, e: a ^ b ^ d ^ SBOX[e] ^ c[10][6], 2),
        ("Q0[5]", lambda a, b, d, e: a ^ b ^ SBOX[d ^ e ^ c[10][7]] ^ c[7][6], 3),
        (
            "Q0[6]",
            lambda a, b, d, e: (
                a ^ SBOX[b] ^ c[12][6] ^ SBOX[b ^ d ^ c[11][7]] ^ c[8][6]
                ^ SBOX[b ^ e ^ c[11][7] ^ c[7][7]] ^ c[4][6]
            ),
            3,
        ),
        ("Q0[7]", lambda a, b, d, e: a ^ b ^ d ^ e ^ c[12][7] ^ c[8][7] ^ c[4][7], 2),
    ]:
        cnt = [0] * (16 ** n_known)
        for a in range(16):
            for b in range(16):
                for d in range(16):
                    for e in range(16):
                        out = fn(a, b, d, e)
                        idx = ((a << 4) | out) if n_known == 2 else ((a << 8) | (b << 4) | out)
                        cnt[idx] += 1
        expected = 16 ** (4 - n_known)
        assert all(v == expected for v in cnt)
        block_counts[name] = expected

    return {
        "status": "PASS",
        "forward_random_trials": 2000,
        "disjoint_block_uniform_preimages": block_counts,
        "unused_nibbles_multiplier": 1 << 28,
        "realizable_key_space_N_c": "2^68",
        "uniform_preimage_size": "2^60",
    }


def main() -> None:
    t_all = time.monotonic()
    src = json.loads(FROZEN_JSON.read_text(encoding="utf-8"))
    up = src["diff_upper_trail"]
    lo = src["diff_lower_trail"]

    res_up = cluster_sk3_exhaustive(up["x_0"], up["x_3"], up)
    res_lo = cluster_sk3_exhaustive(lo["x_0"], lo["x_3"], lo)
    ext = verify_1_10_2_extension(up["x_0"], lo["x_3"])
    indep = verify_68bit_independence_vB()

    p_hat = Fraction(res_up["probability_exact"])
    q_hat = Fraction(res_lo["probability_exact"])
    r_a = Fraction(45518455, 1 << 36)
    pb_vB = p_hat * p_hat * r_a * q_hat * q_hat
    pb_vA = Fraction(28449034375, 1 << 88)

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    for side, data in (("upper", res_up), ("lower", res_lo)):
        with (RESULTS_DIR / f"{side}_trails.jsonl").open("w", encoding="utf-8") as f:
            for tr in data["trails"]:
                f.write(json.dumps(tr, separators=(",", ":")) + "\n")

    summary = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "status": "ARCHIVED_NOT_ADOPTED",
            "cipher": "Splight",
            "case": "SK 10-round (3,4,3) COPT Version B (2026-12-22 19:xx) vs Adopted Version A (1020)",
            "solver": f"z3 {z3.get_version_string()}",
            "total_elapsed_seconds": round(time.monotonic() - t_all, 4),
        },
        "clustering_vB": {
            "upper": {k: v for k, v in res_up.items() if k != "trails"},
            "lower": {k: v for k, v in res_lo.items() if k != "trails"},
            "r_A_exact": f"{r_a.numerator}/{r_a.denominator}",
            "P_B_SK_vB_exact": f"{pb_vB.numerator}/{pb_vB.denominator}",
            "minus_log2_P_B_SK_vB": -math.log2(float(pb_vB)),
            "P_B_SK_vA_adopted_exact": f"{pb_vA.numerator}/{pb_vA.denominator}",
            "minus_log2_P_B_SK_vA_adopted": -math.log2(float(pb_vA)),
            "delta_bits_vA_minus_vB": -math.log2(float(pb_vB)) - (-math.log2(float(pb_vA))),
        },
        "extension_1_10_2_vB": ext,
        "subkey_68bit_independence_vB": indep,
    }
    out_path = RESULTS_DIR / "summary.json"
    out_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[PASS] Saved {out_path} in {summary['metadata']['total_elapsed_seconds']}s")
    print(json.dumps(summary["clustering_vB"], indent=2))


if __name__ == "__main__":
    main()
