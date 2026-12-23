#!/usr/bin/env python3
"""
Fixed-endpoint external differential-trail clustering for Splight SK 10-round (3,4,3)
using Z3 4.16.0 (Boolean CNF + exact Pseudo-Boolean cardinality constraints).

Authoritative frozen input (current paper baseline):
  source_frozen/3-4-3_636.json (from Splight_H_COPT/results/3-4-3_636-1020)
  alpha = 2000000022020200 -> beta  = 0200000000000000 (3 rounds, upper E0)
  gamma = 0000000000000002 -> delta = 0020020000002000 (3 rounds, lower E1)

Counts projected differential trails (x, y) — no solver/cardinality auxiliaries enter blocking clauses.
Independently recomputes every S-box DDT weight and verifies lower/upper UNSAT weight bounds.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import time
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
FROZEN_JSON = BASE_DIR / "source_frozen" / "3-4-3_636.json"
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


def ddt_weight(dx: int, dy: int) -> int:
    c = DDT[dx][dy]
    if c == 16:
        return 0
    if c == 4:
        return 2
    if c == 2:
        return 3
    raise ValueError(f"Impossible DDT transition {dx:X} -> {dy:X}")


def recompute_sk_trail(x_hex: list[str], y_hex: list[str]) -> dict:
    rounds = len(y_hex)
    assert len(x_hex) == rounds + 1
    total_w = 0
    z_hex = []
    l_hex = []
    for r in range(rounds):
        xr = [int(c, 16) for c in x_hex[r]]
        yr = [int(c, 16) for c in y_hex[r]]
        xnext = [int(c, 16) for c in x_hex[r + 1]]
        # Check Feistel swap Xr_{r+1} == Xl_r
        assert xnext[8:] == xr[:8], f"Feistel swap mismatch at round {r}"
        # First S-box layer
        for j in range(8):
            total_w += ddt_weight(xr[j], yr[j])
        # Linear layer L
        lin = [0] * 8
        for off in (0, 4):
            u0, u1, u2, u3 = yr[off:off + 4]
            lin[off + 0] = u0 ^ u2 ^ u3
            lin[off + 1] = u0
            lin[off + 2] = u1 ^ u2
            lin[off + 3] = u0 ^ u2
        # Recover z from Xl_{r+1}[i] = (z ^ Xr)[(i+2)%8] => z[(i+2)%8] = Xl_{r+1}[i] ^ Xr[(i+2)%8]
        zr = [0] * 8
        for i in range(8):
            src = (i + 2) % 8
            zr[src] = xnext[i] ^ xr[8 + src]
        # Second S-box layer (SK: RK diff = 0)
        for j in range(8):
            total_w += ddt_weight(lin[j], zr[j])
        l_hex.append("".join(f"{v:X}" for v in lin))
        z_hex.append("".join(f"{v:X}" for v in zr))
    return {"weight": total_w, "l": l_hex, "z": z_hex}


class SKTrailZ3:
    def __init__(self, rounds: int, inp_hex: str, out_hex: str):
        self.rounds = rounds
        self.inp_hex = inp_hex.upper()
        self.out_hex = out_hex.upper()
        self.solver = z3.Solver()
        self.w_terms: list[tuple[z3.BoolRef, int]] = []
        self.x = [[self._nib(f"x_{r}_{j}") for j in range(16)] for r in range(rounds + 1)]
        self.y = [[self._nib(f"y_{r}_{j}") for j in range(8)] for r in range(rounds)]
        self.z = [[self._nib(f"z_{r}_{j}") for j in range(8)] for r in range(rounds)]

        self._fix_state(self.x[0], self.inp_hex)
        self._fix_state(self.x[rounds], self.out_hex)

        for r in range(rounds):
            self._add_round(r)

        self.projection: list[z3.BoolRef] = (
            [b for row in self.x for nib in row for b in nib]
            + [b for row in self.y for nib in row for b in nib]
        )

    def _nib(self, name: str) -> tuple[z3.BoolRef, ...]:
        return tuple(z3.Bool(f"{name}_b{k}") for k in range(4))

    def _fix_state(self, row: list[tuple[z3.BoolRef, ...]], hex_str: str) -> None:
        for nib, ch in zip(row, hex_str):
            for var, bit in zip(nib, bits4(int(ch, 16))):
                self.solver.add(var if bit else z3.Not(var))

    def _xor_nib(self, a: tuple[z3.BoolRef, ...], b: tuple[z3.BoolRef, ...]) -> tuple[z3.BoolRef, ...]:
        return tuple(z3.Xor(p, q) for p, q in zip(a, b))

    def _add_sbox(self, inp: tuple[z3.BoolRef, ...], out: tuple[z3.BoolRef, ...], tag: str) -> None:
        w2 = z3.Bool(f"{tag}_w2")
        w3 = z3.Bool(f"{tag}_w3")
        self.w_terms.append((w2, 2))
        self.w_terms.append((w3, 3))
        self.solver.add(z3.Or(z3.Not(w2), z3.Not(w3)))
        vars8 = inp + out
        clauses = []
        for a in range(16):
            ba = bits4(a)
            for b in range(16):
                cnt = DDT[a][b]
                lits = [z3.Not(v) if bit else v for v, bit in zip(vars8, ba + bits4(b))]
                if cnt == 0:
                    clauses.append(z3.Or(*lits))
                elif cnt == 16:
                    clauses.append(z3.Or(*lits, z3.Not(w2)))
                    clauses.append(z3.Or(*lits, z3.Not(w3)))
                elif cnt == 4:
                    clauses.append(z3.Or(*lits, w2))
                    clauses.append(z3.Or(*lits, z3.Not(w3)))
                elif cnt == 2:
                    clauses.append(z3.Or(*lits, z3.Not(w2)))
                    clauses.append(z3.Or(*lits, w3))
                else:
                    raise AssertionError(f"Unexpected DDT count {cnt}")
        self.solver.add(clauses)

    def _add_round(self, r: int) -> None:
        st = self.x[r]
        ys = self.y[r]
        zs = self.z[r]
        for j in range(8):
            self._add_sbox(st[j], ys[j], f"r{r}_s1_{j}")
        lin = []
        for off in (0, 4):
            u0, u1, u2, u3 = ys[off:off + 4]
            t = self._xor_nib(u0, u2)
            lin.extend((self._xor_nib(t, u3), u0, self._xor_nib(u1, u2), t))
        for j in range(8):
            self._add_sbox(lin[j], zs[j], f"r{r}_s2_{j}")
        xored = [self._xor_nib(zs[j], st[8 + j]) for j in range(8)]
        for i in range(8):
            for a, b in zip(self.x[r + 1][i], xored[(i + 2) % 8]):
                self.solver.add(a == b)
            for a, b in zip(self.x[r + 1][8 + i], st[i]):
                self.solver.add(a == b)

    def check_atmost(self, bound: int) -> str:
        self.solver.push()
        self.solver.add(z3.PbLe(self.w_terms, bound))
        r = self.solver.check()
        self.solver.pop()
        return str(r).upper()

    def check_atleast(self, bound: int) -> str:
        self.solver.push()
        self.solver.add(z3.PbGe(self.w_terms, bound))
        r = self.solver.check()
        self.solver.pop()
        return str(r).upper()

    def enumerate_weight(self, weight: int) -> dict:
        t0 = time.monotonic()
        self.solver.push()
        self.solver.add(z3.PbEq(self.w_terms, weight))
        trails = []
        while self.solver.check() == z3.sat:
            m = self.solver.model()
            x_h = [hex_row(m, row) for row in self.x]
            y_h = [hex_row(m, row) for row in self.y]
            recomp = recompute_sk_trail(x_h, y_h)
            assert recomp["weight"] == weight
            payload = {"x": x_h, "y": y_h}
            proj_hash = hashlib.sha256(json.dumps(payload, separators=(",", ":")).encode()).hexdigest()
            trails.append({
                "weight": weight,
                "x": x_h,
                "y": y_h,
                "l": recomp["l"],
                "z": recomp["z"],
                "projection_sha256": proj_hash,
            })
            # Block exact projection
            block = [z3.Not(v) if z3.is_true(m.evaluate(v, model_completion=True)) else v for v in self.projection]
            self.solver.add(z3.Or(*block))
        self.solver.pop()
        return {
            "weight": weight,
            "count": len(trails),
            "status": "COMPLETE",
            "elapsed_seconds": round(time.monotonic() - t0, 4),
            "trails": trails,
        }


def main() -> None:
    t_all = time.monotonic()
    src = json.loads(FROZEN_JSON.read_text(encoding="utf-8"))
    up = src["diff_upper_trail"]
    lo = src["diff_lower_trail"]
    alpha, beta = up["x_0"], up["x_3"]
    gamma, delta = lo["x_0"], lo["x_3"]
    base_u = int(float(up["total_weight"]))
    base_l = int(float(lo["total_weight"]))

    assert alpha == "2000000022020200" and beta == "0200000000000000"
    assert gamma == "0000000000000002" and delta == "0020020000002000"

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    sides_out = {}
    csv_rows = []

    for side, inp, out, w_base, acc in [
        ("upper", alpha, beta, base_u, up),
        ("lower", gamma, delta, base_l, lo),
    ]:
        t_s = time.monotonic()
        model = SKTrailZ3(3, inp, out)
        lb_status = model.check_atmost(w_base - 1)
        assert lb_status == "UNSAT", f"Found trail below base weight {w_base} on {side}!"

        # Probe smallest upper bound B where atleast(B) is UNSAT
        ub = w_base + 1
        while model.check_atleast(ub) == "SAT":
            ub += 1
        ub_status = model.check_atleast(ub)
        assert ub_status == "UNSAT"

        per_w = []
        all_trails = []
        prob = Fraction(0)
        for w in range(w_base, ub):
            rec = model.enumerate_weight(w)
            all_trails.extend(rec["trails"])
            c = Fraction(rec["count"], 1 << w)
            prob += c
            per_w.append({
                "weight": w,
                "count": rec["count"],
                "contribution_exact": f"{c.numerator}/{c.denominator}",
                "status": rec["status"],
                "elapsed_seconds": rec["elapsed_seconds"],
            })
            csv_rows.append([side, w, rec["count"], f"{c.numerator}/{c.denominator}", float(c), rec["status"]])

        # Check projection uniqueness and accepted trail inclusion
        hashes = [t["projection_sha256"] for t in all_trails]
        assert len(hashes) == len(set(hashes)), "Duplicate projected trail!"
        acc_x = [acc[f"x_{i}"] for i in range(4)]
        acc_y = [acc[f"y_{i}"] for i in range(3)]
        acc_included = any(t["x"] == acc_x and t["y"] == acc_y for t in all_trails)
        assert acc_included, f"Accepted trail not found in {side} cluster!"

        # Save JSONL inventory
        inv_path = RESULTS_DIR / f"{side}_trails.jsonl"
        with inv_path.open("w", encoding="utf-8") as f:
            for t in all_trails:
                f.write(json.dumps(t, separators=(",", ":")) + "\n")

        sides_out[side] = {
            "rounds": 3,
            "input_diff": inp,
            "output_diff": out,
            "base_weight": w_base,
            "lower_bound_check": {"query": f"W <= {w_base - 1}", "status": lb_status},
            "upper_bound_check": {"query": f"W >= {ub}", "status": ub_status},
            "complete_window": [w_base, ub - 1],
            "total_trails": len(all_trails),
            "accepted_trail_included": acc_included,
            "projection_hash_unique": True,
            "probability_exact": f"{prob.numerator}/{prob.denominator}",
            "probability_decimal": float(prob),
            "minus_log2_probability": -math.log2(float(prob)),
            "elapsed_seconds": round(time.monotonic() - t_s, 4),
            "per_weight": per_w,
        }
        print(f"SK {side:5}: trails={len(all_trails)}, window=[{w_base},{ub-1}], "
              f"W<={w_base-1}:{lb_status}, W>={ub}:{ub_status}, "
              f"prob={prob.numerator}/{prob.denominator} (2^{-(-math.log2(float(prob))):.6f})", flush=True)

    p_hat = Fraction(sides_out["upper"]["probability_exact"])
    q_hat = Fraction(sides_out["lower"]["probability_exact"])
    p2q2 = p_hat * p_hat * q_hat * q_hat
    r_A = Fraction(45518455, 1 << 36)
    pb_sk = p2q2 * r_A

    with (RESULTS_DIR / "weight_distribution.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["side", "weight", "trail_count", "contribution_exact", "contribution_decimal", "status"])
        w.writerows(csv_rows)

    summary = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "cipher": "Splight",
            "case": "SK 10-round (3,4,3) 3-4-3_636 (frozen from 3-4-3_636-1020)",
            "solver": f"z3 {z3.get_version_string()}",
            "total_elapsed_seconds": round(time.monotonic() - t_all, 4),
        },
        "sides": sides_out,
        "combined": {
            "p2q2_exact": f"{p2q2.numerator}/{p2q2.denominator}",
            "minus_log2_p2q2": -math.log2(float(p2q2)),
            "em_r_A_reference": f"{r_A.numerator}/{r_A.denominator}",
            "P_B_SK_heuristic_exact": f"{pb_sk.numerator}/{pb_sk.denominator}",
            "minus_log2_P_B_SK": -math.log2(float(pb_sk)),
            "matches_original_pysat_clustering_20261028": (
                p_hat == Fraction(5, 1 << 13)
                and q_hat == Fraction(5, 1 << 13)
                and sides_out["upper"]["total_trails"] == 9
                and sides_out["lower"]["total_trails"] == 9
            ),
        },
    }
    (RESULTS_DIR / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Combined P_B_SK =", summary["combined"]["P_B_SK_heuristic_exact"],
          f"= 2^(-{summary['combined']['minus_log2_P_B_SK']:.6f})", flush=True)
    assert summary["combined"]["matches_original_pysat_clustering_20261028"]


if __name__ == "__main__":
    main()
