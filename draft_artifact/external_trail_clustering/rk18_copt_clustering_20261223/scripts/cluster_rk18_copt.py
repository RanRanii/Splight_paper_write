#!/usr/bin/env python3
"""
Fixed-endpoint external differential-trail clustering for Splight RK 18-round (8,2,8)
COPT-new authoritative distinguisher (source_frozen/copt_new_8-2-8.json)
using Z3 4.16.0 (Boolean CNF + exact Pseudo-Boolean cardinality constraints).

Runs three distinct, clearly separated clustering models:
  1. `fixed`:
     Fixes the accepted concrete 32-bit round-key differences rk_0..rk_7 on every round.
     Enumerates data-state differential trails (x, y, ak, z) only.
     All trails strictly share the exact same key domain Omega_K (|Omega_K|=2^110) and
     exact Em probability r_RK^(Omega_K) = 3347/16384.
  2. `segment_fixed_ks18`:
     Fixes 128-bit local key-state boundaries on both ends:
       - E0 (upper, global rounds 0..7): fixes KS0 and KS8
       - E1 (lower, global rounds 10..17): fixes KS10 AND KS18
     Jointly enumerates data + local key-schedule trails (x, y, ak, z, ks) with W_T = W_D + W_K.
  3. `segment_free_ks18`:
     Matches the historical Splight_test Stage-2 segment protocol:
       - E0: same as segment_fixed_ks18 (KS0 & KS8 fixed)
       - E1: fixes KS10, leaves KS18 free.
     Jointly enumerates data + local key-schedule trails (x, y, ak, z, ks) with W_T = W_D + W_K.

Every discovered trail is independently verified in pure Python (every data S-box & key S-box DDT weight,
Feistel round recurrence, key-schedule recurrence, projection SHA-256 uniqueness, and inclusion of the
original accepted trail from copt_new_8-2-8.json).
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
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
KEY_SBOX_POSITIONS = (3, 7)

DDT = [[0] * 16 for _ in range(16)]
for _a in range(16):
    for _x in range(16):
        DDT[_a][SBOX[_x] ^ SBOX[_x ^ _a]] += 1

BASE_DIR = Path(__file__).resolve().parent.parent
FROZEN_JSON = BASE_DIR / "source_frozen" / "copt_new_8-2-8.json"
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


def recompute_rk_trail(
    x_hex: list[str],
    y_hex: list[str],
    ak_hex: list[str],
    z_hex: list[str],
    rk_hex: list[str],
    ks_hex: list[str] | None = None,
) -> dict:
    rounds = len(y_hex)
    assert len(x_hex) == rounds + 1
    assert len(ak_hex) == rounds and len(z_hex) == rounds and len(rk_hex) == rounds

    w_data = 0
    for r in range(rounds):
        xr = [int(c, 16) for c in x_hex[r]]
        yr = [int(c, 16) for c in y_hex[r]]
        akr = [int(c, 16) for c in ak_hex[r]]
        zr = [int(c, 16) for c in z_hex[r]]
        rkr = [int(c, 16) for c in rk_hex[r]]
        xnext = [int(c, 16) for c in x_hex[r + 1]]

        # Feistel swap check
        assert xnext[8:] == xr[:8], f"Feistel swap mismatch at round {r}"
        # First S-box layer
        for j in range(8):
            w_data += ddt_weight(xr[j], yr[j])
        # Linear layer L
        lin = [0] * 8
        for off in (0, 4):
            u0, u1, u2, u3 = yr[off:off + 4]
            lin[off + 0] = u0 ^ u2 ^ u3
            lin[off + 1] = u0
            lin[off + 2] = u1 ^ u2
            lin[off + 3] = u0 ^ u2
        # Add round key diff
        for j in range(8):
            assert akr[j] == (lin[j] ^ rkr[j]), f"AK mismatch at round {r}, pos {j}"
        # Second S-box layer
        for j in range(8):
            w_data += ddt_weight(akr[j], zr[j])
        # Branch XOR and SHI^2
        for i in range(8):
            src = (i + 2) % 8
            assert xnext[i] == (zr[src] ^ xr[8 + src]), f"Xl next mismatch at round {r}, pos {i}"

    w_key = 0
    if ks_hex is not None:
        assert len(ks_hex) == rounds + 1
        for r in range(rounds):
            kin = [int(c, 16) for c in ks_hex[r]]
            kout = [int(c, 16) for c in ks_hex[r + 1]]
            assert kout[:8] == [int(c, 16) for c in rk_hex[r]], f"RK != KS[r+1][:8] at round {r}"
            # Block shifts
            assert kout[8:16] == kin[16:24]
            assert kout[16:24] == kin[24:32]
            assert kout[24:32] == kin[0:8]
            # Recover G(k0) = kout[:8] ^ kin[8:16], then undo SHI^1 (shift right by 1)
            gk0 = [kout[j] ^ kin[8 + j] for j in range(8)]
            kc = [gk0[(j - 1) % 8] for j in range(8)]
            for pos in range(8):
                if pos in KEY_SBOX_POSITIONS:
                    w_key += ddt_weight(kin[pos], kc[pos])
                else:
                    assert kc[pos] == kin[pos], f"Key non-S-box mismatch at round {r}, pos {pos}"

    return {"data_weight": w_data, "key_weight": w_key, "total_weight": w_data + w_key}


class RKSegmentZ3:
    def __init__(
        self,
        rounds: int,
        inp_hex: str,
        out_hex: str,
        fixed_rks: list[str] | None = None,
        initial_ks: str | None = None,
        fixed_final_ks: str | None = None,
    ):
        self.rounds = rounds
        self.inp_hex = inp_hex.upper()
        self.out_hex = out_hex.upper()
        self.fixed_rks = [k.upper() for k in fixed_rks] if fixed_rks is not None else None
        self.initial_ks = initial_ks.upper() if initial_ks is not None else None
        self.fixed_final_ks = fixed_final_ks.upper() if fixed_final_ks is not None else None
        self.mode = "fixed" if self.fixed_rks is not None else (
            "segment_fixed_ks18" if self.fixed_final_ks is not None else "segment_free_ks18"
        )

        self.solver = z3.Solver()
        self.data_w_terms: list[tuple[z3.BoolRef, int]] = []
        self.key_w_terms: list[tuple[z3.BoolRef, int]] = []

        self.x = [[self._nib(f"x_{r}_{j}") for j in range(16)] for r in range(rounds + 1)]
        self.y = [[self._nib(f"y_{r}_{j}") for j in range(8)] for r in range(rounds)]
        self.ak = [[self._nib(f"ak_{r}_{j}") for j in range(8)] for r in range(rounds)]
        self.z = [[self._nib(f"z_{r}_{j}") for j in range(8)] for r in range(rounds)]
        self.ks: list[list[tuple[z3.BoolRef, ...]]] | None = None

        self._fix_state(self.x[0], self.inp_hex)
        self._fix_state(self.x[rounds], self.out_hex)

        if self.fixed_rks is None:
            assert self.initial_ks is not None
            self._build_key_schedule()

        for r in range(rounds):
            self._add_round(r)

        self.total_w_terms = self.data_w_terms + self.key_w_terms

        self.projection: list[z3.BoolRef] = (
            [b for row in self.x for nib in row for b in nib]
            + [b for row in self.y for nib in row for b in nib]
            + [b for row in self.ak for nib in row for b in nib]
            + [b for row in self.z for nib in row for b in nib]
        )
        if self.ks is not None:
            self.projection += [b for row in self.ks for nib in row for b in nib]

    def _nib(self, name: str) -> tuple[z3.BoolRef, ...]:
        return tuple(z3.Bool(f"{name}_b{k}") for k in range(4))

    def _eq_nib(self, a: tuple[z3.BoolRef, ...], b: tuple[z3.BoolRef, ...]) -> None:
        for p, q in zip(a, b):
            self.solver.add(p == q)

    def _xor_nib(self, a: tuple[z3.BoolRef, ...], b: tuple[z3.BoolRef, ...]) -> tuple[z3.BoolRef, ...]:
        return tuple(z3.Xor(p, q) for p, q in zip(a, b))

    def _xor_const_nib(self, a: tuple[z3.BoolRef, ...], val: int) -> tuple[z3.BoolRef, ...]:
        return tuple(z3.Not(p) if bit else p for p, bit in zip(a, bits4(val)))

    def _fix_state(self, row: list[tuple[z3.BoolRef, ...]], hex_str: str) -> None:
        for nib, ch in zip(row, hex_str):
            for var, bit in zip(nib, bits4(int(ch, 16))):
                self.solver.add(var if bit else z3.Not(var))

    def _add_sbox(
        self,
        inp: tuple[z3.BoolRef, ...],
        out: tuple[z3.BoolRef, ...],
        tag: str,
        target_terms: list[tuple[z3.BoolRef, int]],
    ) -> None:
        w2 = z3.Bool(f"{tag}_w2")
        w3 = z3.Bool(f"{tag}_w3")
        target_terms.append((w2, 2))
        target_terms.append((w3, 3))
        self.solver.add(z3.Or(z3.Not(w2), z3.Not(w3)))
        # Compact zero-preservation: a == 0 <=> b == 0, and a == 0 => !w2 & !w3
        a_nonzero = z3.Or(*inp)
        b_nonzero = z3.Or(*out)
        self.solver.add(a_nonzero == b_nonzero)
        self.solver.add(z3.Or(a_nonzero, z3.Not(w2)))
        self.solver.add(z3.Or(a_nonzero, z3.Not(w3)))
        # Non-zero DDT table (15 x 15 = 225 entries; only ~290 clauses)
        vars8 = inp + out
        clauses = []
        for a in range(1, 16):
            ba = bits4(a)
            for b in range(1, 16):
                cnt = DDT[a][b]
                lits = [z3.Not(v) if bit else v for v, bit in zip(vars8, ba + bits4(b))]
                if cnt == 0:
                    clauses.append(z3.Or(*lits))
                elif cnt == 4:
                    clauses.append(z3.Or(*lits, w2))
                    clauses.append(z3.Or(*lits, z3.Not(w3)))
                elif cnt == 2:
                    clauses.append(z3.Or(*lits, z3.Not(w2)))
                    clauses.append(z3.Or(*lits, w3))
                else:
                    raise AssertionError(f"Unexpected nonzero DDT count {cnt}")
        self.solver.add(clauses)

    def _build_key_schedule(self) -> None:
        self.ks = [[self._nib(f"ks_{r}_{j}") for j in range(32)] for r in range(self.rounds + 1)]
        self._fix_state(self.ks[0], self.initial_ks)
        if self.fixed_final_ks is not None:
            self._fix_state(self.ks[self.rounds], self.fixed_final_ks)
        for r in range(self.rounds):
            kin = self.ks[r]
            kout = self.ks[r + 1]
            kc = list(kin[:8])
            for pos in KEY_SBOX_POSITIONS:
                kc_pos = self._nib(f"kc_{r}_{pos}")
                self._add_sbox(kin[pos], kc_pos, f"ks_{r}_s_{pos}", self.key_w_terms)
                kc[pos] = kc_pos
            rotated = [kc[(i + 1) % 8] for i in range(8)]
            for i in range(8):
                self._eq_nib(kout[i], self._xor_nib(rotated[i], kin[8 + i]))
                self._eq_nib(kout[8 + i], kin[16 + i])
                self._eq_nib(kout[16 + i], kin[24 + i])
                self._eq_nib(kout[24 + i], kin[i])

    def _add_round(self, r: int) -> None:
        st = self.x[r]
        ys = self.y[r]
        aks = self.ak[r]
        zs = self.z[r]
        for j in range(8):
            self._add_sbox(st[j], ys[j], f"r{r}_s1_{j}", self.data_w_terms)
        lin = []
        for off in (0, 4):
            u0, u1, u2, u3 = ys[off:off + 4]
            t = self._xor_nib(u0, u2)
            lin.extend((self._xor_nib(t, u3), u0, self._xor_nib(u1, u2), t))
        if self.fixed_rks is not None:
            rk_vals = [int(c, 16) for c in self.fixed_rks[r]]
            for j in range(8):
                self._eq_nib(aks[j], self._xor_const_nib(lin[j], rk_vals[j]))
        else:
            assert self.ks is not None
            rk_vars = self.ks[r + 1][:8]
            for j in range(8):
                self._eq_nib(aks[j], self._xor_nib(lin[j], rk_vars[j]))
        for j in range(8):
            self._add_sbox(aks[j], zs[j], f"r{r}_s2_{j}", self.data_w_terms)
        xored = [self._xor_nib(zs[j], st[8 + j]) for j in range(8)]
        for i in range(8):
            self._eq_nib(self.x[r + 1][i], xored[(i + 2) % 8])
            self._eq_nib(self.x[r + 1][8 + i], st[i])

    def check_bound(self, kind: str, bound: int, timeout_ms: int = 30000) -> tuple[str, float]:
        t0 = time.monotonic()
        self.solver.push()
        self.solver.set("timeout", timeout_ms)
        if kind == "atmost":
            self.solver.add(z3.PbLe(self.total_w_terms, bound))
        elif kind == "atleast":
            self.solver.add(z3.PbGe(self.total_w_terms, bound))
        else:
            raise ValueError(kind)
        res = self.solver.check()
        self.solver.pop()
        self.solver.set("timeout", 0)
        return str(res).upper(), round(time.monotonic() - t0, 4)

    def enumerate_total_weight(
        self,
        total_weight: int,
        timeout_sec: float = 120.0,
        max_models: int = 1000,
    ) -> dict:
        t0 = time.monotonic()
        self.solver.push()
        self.solver.add(z3.PbEq(self.total_w_terms, total_weight))
        trails = []
        status = "UNKNOWN"
        while True:
            rem = timeout_sec - (time.monotonic() - t0)
            if rem <= 0:
                status = "TIME_LIMIT"
                break
            self.solver.set("timeout", max(100, int(rem * 1000)))
            res = self.solver.check()
            if res == z3.unsat:
                status = "COMPLETE"
                break
            if res == z3.unknown:
                status = "TIME_LIMIT_OR_UNKNOWN"
                break
            if max_models and len(trails) >= max_models:
                status = "MODEL_LIMIT"
                break
            m = self.solver.model()
            x_h = [hex_row(m, row) for row in self.x]
            y_h = [hex_row(m, row) for row in self.y]
            ak_h = [hex_row(m, row) for row in self.ak]
            z_h = [hex_row(m, row) for row in self.z]
            ks_h = [hex_row(m, row) for row in self.ks] if self.ks is not None else None
            rk_h = self.fixed_rks if self.fixed_rks is not None else [ks_h[r + 1][:8] for r in range(self.rounds)]

            recomp = recompute_rk_trail(x_h, y_h, ak_h, z_h, rk_h, ks_h)
            if self.fixed_rks is not None:
                assert recomp["data_weight"] == total_weight
            else:
                assert recomp["total_weight"] == total_weight

            proj_obj = {"x": x_h, "y": y_h, "ak": ak_h, "z": z_h}
            if ks_h is not None:
                proj_obj["ks"] = ks_h
            proj_hash = hashlib.sha256(json.dumps(proj_obj, separators=(",", ":")).encode()).hexdigest()
            trails.append({
                "data_weight": recomp["data_weight"],
                "key_weight": recomp["key_weight"],
                "total_weight": recomp["total_weight"],
                "x": x_h,
                "y": y_h,
                "ak": ak_h,
                "z": z_h,
                "rk": rk_h,
                **({"ks": ks_h} if ks_h is not None else {}),
                "projection_sha256": proj_hash,
            })

            block = [z3.Not(v) if z3.is_true(m.evaluate(v, model_completion=True)) else v for v in self.projection]
            self.solver.add(z3.Or(*block))

        self.solver.pop()
        self.solver.set("timeout", 0)
        return {
            "query_weight": total_weight,
            "count": len(trails),
            "status": status,
            "elapsed_seconds": round(time.monotonic() - t0, 4),
            "trails": trails,
        }


def run_side_experiment(
    tag: str,
    side: str,
    model: RKSegmentZ3,
    w_base: int,
    accepted_char: dict,
    ks_start_idx: int | None,
    max_probe_delta: int = 16,
    fallback_window_delta: int = 8,
    fixed_kw_const: int = 0,
) -> dict:
    t0 = time.monotonic()
    lb_status, lb_sec = model.check_bound("atmost", w_base - 1, timeout_ms=60000)
    assert lb_status == "UNSAT", f"[{tag}/{side}] Unexpected SAT below w_base={w_base}!"

    # Probe global UNSAT upper bound up to w_base + max_probe_delta
    # Exponential probe first, then binary search if UNSAT found!
    probe_log = []
    unsat_ub = None
    sat_lb = w_base
    test_b = w_base + 1
    while test_b <= w_base + max_probe_delta:
        st, sec = model.check_bound("atleast", test_b, timeout_ms=45000)
        probe_log.append({"bound": test_b, "status": st, "elapsed_seconds": sec})
        print(f"  [{tag}/{side}] probe W>={test_b}: {st} ({sec}s)", flush=True)
        if st == "UNSAT":
            unsat_ub = test_b
            break
        elif st == "SAT":
            sat_lb = test_b
            step = max(1, (test_b - w_base))
            test_b = min(w_base + max_probe_delta + 1, test_b + step)
            if test_b == w_base + max_probe_delta + 1 and sat_lb < w_base + max_probe_delta:
                test_b = w_base + max_probe_delta
        else:
            # timeout/unknown during probe -> fall back to precision window
            break

    # If UNSAT upper bound found, binary search exact minimal UNSAT bound B*
    if unsat_ub is not None:
        lo, hi = sat_lb, unsat_ub
        while lo + 1 < hi:
            mid = (lo + hi) // 2
            st, sec = model.check_bound("atleast", mid, timeout_ms=45000)
            probe_log.append({"bound": mid, "status": st, "elapsed_seconds": sec})
            print(f"  [{tag}/{side}] bsearch W>={mid}: {st} ({sec}s)", flush=True)
            if st == "UNSAT":
                hi = mid
            elif st == "SAT":
                lo = mid
            else:
                break
        exact_unsat_bound = hi
        w_max = exact_unsat_bound - 1
        completeness_kind = "GLOBAL_COMPLETE_UNSAT_UPPER_BOUND"
    else:
        exact_unsat_bound = None
        w_max = w_base + fallback_window_delta
        completeness_kind = f"WINDOW_TRUNCATED_DELTA_{fallback_window_delta}"

    per_weight = []
    all_trails = []
    pair_counts = Counter()
    prob_sum = Fraction(0)
    all_weights_complete = True

    for w in range(w_base, w_max + 1):
        rec = model.enumerate_total_weight(w, timeout_sec=120.0, max_models=1000)
        if rec["status"] != "COMPLETE":
            all_weights_complete = False
        all_trails.extend(rec["trails"])
        for t in rec["trails"]:
            kw_eff = fixed_kw_const if model.fixed_rks is not None else t["key_weight"]
            pair_counts[(t["data_weight"], kw_eff)] += 1
        c = Fraction(rec["count"], 1 << w)
        prob_sum += c
        per_weight.append({
            "query_weight": w,
            "count": rec["count"],
            "contribution_exact": f"{c.numerator}/{c.denominator}",
            "status": rec["status"],
            "elapsed_seconds": rec["elapsed_seconds"],
        })
        print(f"  [{tag}/{side}] W={w:2}: count={rec['count']:4}, status={rec['status']}, "
              f"cum={float(prob_sum):.10g} ({rec['elapsed_seconds']}s)", flush=True)

    # Projection uniqueness check
    hashes = [t["projection_sha256"] for t in all_trails]
    assert len(hashes) == len(set(hashes)), f"Duplicate trail hash in {tag}/{side}!"

    # Accepted trail inclusion check
    acc_x = [accepted_char[f"x_{i}"] for i in range(9)]
    acc_y = [accepted_char[f"y_{i}"] for i in range(8)]
    if ks_start_idx is not None and model.ks is not None:
        acc_ks = [accepted_char[f"ks_global_{ks_start_idx + i}"] for i in range(9)]
        acc_included = any(t["x"] == acc_x and t["y"] == acc_y and t["ks"] == acc_ks for t in all_trails)
    else:
        acc_included = any(t["x"] == acc_x and t["y"] == acc_y for t in all_trails)
    assert acc_included, f"Original accepted trail missing in {tag}/{side}!"

    # Save JSONL inventory
    inv_path = RESULTS_DIR / f"{tag}_{side}_trails.jsonl"
    with inv_path.open("w", encoding="utf-8") as f:
        for t in all_trails:
            f.write(json.dumps(t, separators=(",", ":")) + "\n")

    # Distinct KS endpoints (useful for segment_free_ks18)
    distinct_ks_final = sorted({t["ks"][-1] for t in all_trails}) if model.ks is not None else None
    distinct_ks_paths = len({tuple(t["ks"]) for t in all_trails}) if model.ks is not None else None

    pair_table = []
    for (wd, wk), cnt in sorted(pair_counts.items()):
        c_data = Fraction(cnt, 1 << wd)
        c_tot = Fraction(cnt, 1 << (wd + wk))
        pair_table.append({
            "data_weight": wd,
            "key_weight": wk,
            "total_weight": wd + wk,
            "count": cnt,
            "data_contribution_exact": f"{c_data.numerator}/{c_data.denominator}",
            "total_contribution_exact": f"{c_tot.numerator}/{c_tot.denominator}",
        })

    out = {
        "mode": tag,
        "side": side,
        "rounds": 8,
        "input_diff": model.inp_hex,
        "output_diff": model.out_hex,
        "base_query_weight": w_base,
        "lower_bound_check": {"query": f"W <= {w_base - 1}", "status": lb_status, "elapsed_seconds": lb_sec},
        "upper_bound_probe_log": probe_log,
        "exact_unsat_upper_bound": exact_unsat_bound,
        "enumerated_window": [w_base, w_max],
        "completeness_kind": completeness_kind,
        "all_enumerated_weights_complete": all_weights_complete,
        "total_trails": len(all_trails),
        "accepted_trail_included": acc_included,
        "projection_hash_unique": True,
        "probability_exact": f"{prob_sum.numerator}/{prob_sum.denominator}",
        "probability_decimal": float(prob_sum),
        "minus_log2_probability": -math.log2(float(prob_sum)),
        "pair_breakdown": pair_table,
        "per_weight": per_weight,
        "elapsed_seconds": round(time.monotonic() - t0, 4),
    }
    if model.fixed_rks is not None and fixed_kw_const > 0:
        prob_with_kw = prob_sum * Fraction(1, 1 << fixed_kw_const)
        out["fixed_key_schedule_weight"] = fixed_kw_const
        out["probability_including_fixed_kw_exact"] = f"{prob_with_kw.numerator}/{prob_with_kw.denominator}"
        out["minus_log2_including_fixed_kw"] = -math.log2(float(prob_with_kw))
    if distinct_ks_final is not None:
        out["distinct_ks_paths"] = distinct_ks_paths
        out["distinct_ks_final_count"] = len(distinct_ks_final)
        out["distinct_ks_final"] = distinct_ks_final

    return out


def main() -> None:
    t_all = time.monotonic()
    src = json.loads(FROZEN_JSON.read_text(encoding="utf-8"))
    up = src["diff_upper_trail"]
    lo = src["diff_lower_trail"]

    up_rks = [up[f"rk_{r}"] for r in range(8)]
    lo_rks = [lo[f"rk_{r}"] for r in range(8)]
    up_wd = sum(-int(up[f"rw_{r}"]) for r in range(8))
    up_wk = sum(-int(up[f"kw_{r}"]) for r in range(8))
    lo_wd = sum(-int(lo[f"rw_{r}"]) for r in range(8))
    lo_wk = sum(-int(lo[f"kw_{r}"]) for r in range(8))

    assert (up_wd, up_wk) == (8, 0) and (lo_wd, lo_wk) == (14, 4)

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    results = {}

    # ------------------------------------------------------------------
    # 1. Mode `fixed` (same Omega_K, fixed round-key diffs)
    # ------------------------------------------------------------------
    print("=== [1/3] Running mode: fixed (same Omega_K, data-state trails) ===", flush=True)
    m_fix_u = RKSegmentZ3(8, up["x_0"], up["x_8"], fixed_rks=up_rks)
    res_fix_u = run_side_experiment("fixed", "upper", m_fix_u, up_wd, up, None, max_probe_delta=16, fallback_window_delta=8, fixed_kw_const=0)

    m_fix_l = RKSegmentZ3(8, lo["x_0"], lo["x_8"], fixed_rks=lo_rks)
    res_fix_l = run_side_experiment("fixed", "lower", m_fix_l, lo_wd, lo, None, max_probe_delta=16, fallback_window_delta=8, fixed_kw_const=lo_wk)
    results["fixed"] = {"upper": res_fix_u, "lower": res_fix_l}

    # ------------------------------------------------------------------
    # 2. Mode `segment_fixed_ks18` (KS0&KS8 fixed on E0; KS10&KS18 fixed on E1)
    # ------------------------------------------------------------------
    print("=== [2/3] Running mode: segment_fixed_ks18 ===", flush=True)
    m_seg_u = RKSegmentZ3(8, up["x_0"], up["x_8"], initial_ks=up["ks_global_0"], fixed_final_ks=up["ks_global_8"])
    res_seg_u = run_side_experiment("segment_fixed_ks18", "upper", m_seg_u, up_wd + up_wk, up, 0, max_probe_delta=16, fallback_window_delta=8)

    m_seg_l_fix = RKSegmentZ3(8, lo["x_0"], lo["x_8"], initial_ks=lo["ks_global_10"], fixed_final_ks=lo["ks_global_18"])
    res_seg_l_fix = run_side_experiment("segment_fixed_ks18", "lower", m_seg_l_fix, lo_wd + lo_wk, lo, 10, max_probe_delta=16, fallback_window_delta=8)
    results["segment_fixed_ks18"] = {"upper": res_seg_u, "lower": res_seg_l_fix}

    # ------------------------------------------------------------------
    # 3. Mode `segment_free_ks18` (E0 identical to above; E1 fixes KS10, KS18 free)
    # ------------------------------------------------------------------
    print("=== [3/3] Running mode: segment_free_ks18 (lower KS18 free) ===", flush=True)
    m_seg_l_free = RKSegmentZ3(8, lo["x_0"], lo["x_8"], initial_ks=lo["ks_global_10"], fixed_final_ks=None)
    res_seg_l_free = run_side_experiment("segment_free_ks18", "lower", m_seg_l_free, lo_wd + lo_wk, lo, 10, max_probe_delta=16, fallback_window_delta=8)
    results["segment_free_ks18"] = {"upper": res_seg_u, "lower": res_seg_l_free}

    # ------------------------------------------------------------------
    # Combined probability summaries (paired with r_RK^(Omega_K) = 3347/16384 and uniform 1361/8192)
    # ------------------------------------------------------------------
    r_om = Fraction(3347, 16384)
    r_unif = Fraction(1361, 8192)

    p_fix_u = Fraction(res_fix_u["probability_exact"])
    p_fix_l_data = Fraction(res_fix_l["probability_exact"])
    p_fix_l_with_kw = Fraction(res_fix_l["probability_including_fixed_kw_exact"])

    p_seg_u = Fraction(res_seg_u["probability_exact"])
    p_seg_l_fix = Fraction(res_seg_l_fix["probability_exact"])
    p_seg_l_free = Fraction(res_seg_l_free["probability_exact"])

    def combo(pu: Fraction, pl: Fraction, r: Fraction) -> dict:
        v = pu * pu * pl * pl * r
        return {"exact": f"{v.numerator}/{v.denominator}", "minus_log2": -math.log2(float(v))}

    combined = {
        "em_r_Omega_K_exact": "3347/16384",
        "em_r_uniform_16_exact": "1361/8192",
        "fixed_mode_conservative_with_Wl_key4": {
            "P_U": res_fix_u["probability_exact"],
            "P_L_with_kw4": res_fix_l["probability_including_fixed_kw_exact"],
            "with_r_Omega_K": combo(p_fix_u, p_fix_l_with_kw, r_om),
            "with_r_uniform_16": combo(p_fix_u, p_fix_l_with_kw, r_unif),
        },
        "fixed_mode_Omega_K_data_only": {
            "P_U_data": res_fix_u["probability_exact"],
            "P_L_data": res_fix_l["probability_exact"],
            "with_r_Omega_K": combo(p_fix_u, p_fix_l_data, r_om),
        },
        "segment_fixed_ks18_joint": {
            "P_U": res_seg_u["probability_exact"],
            "P_L": res_seg_l_fix["probability_exact"],
            "with_r_Omega_K": combo(p_seg_u, p_seg_l_fix, r_om),
            "with_r_uniform_16": combo(p_seg_u, p_seg_l_fix, r_unif),
        },
        "segment_free_ks18_joint": {
            "P_U": res_seg_u["probability_exact"],
            "P_L": res_seg_l_free["probability_exact"],
            "with_r_Omega_K": combo(p_seg_u, p_seg_l_free, r_om),
            "with_r_uniform_16": combo(p_seg_u, p_seg_l_free, r_unif),
        },
    }

    # Write flat CSV table of all (mode, side, W_D, W_K, W_T, count)
    with (RESULTS_DIR / "weight_distribution.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["mode", "side", "data_weight", "key_weight", "total_weight", "trail_count", "total_contribution_exact"])
        for mode_name in ("fixed", "segment_fixed_ks18", "segment_free_ks18"):
            for side in ("upper", "lower"):
                if mode_name == "segment_free_ks18" and side == "upper":
                    continue
                for row in results[mode_name][side]["pair_breakdown"]:
                    w.writerow([
                        mode_name, side, row["data_weight"], row["key_weight"],
                        row["total_weight"], row["count"], row["total_contribution_exact"],
                    ])

    summary = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "cipher": "Splight",
            "case": "RK 18-round (8,2,8) COPT-new (copt_new_8-2-8.json)",
            "solver": f"z3 {z3.get_version_string()}",
            "total_elapsed_seconds": round(time.monotonic() - t_all, 4),
        },
        "models": results,
        "combined": combined,
    }
    out_path = RESULTS_DIR / "summary.json"
    out_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n=== ALL DONE in {summary['metadata']['total_elapsed_seconds']}s -> {out_path} ===", flush=True)
    print(json.dumps(combined, indent=2), flush=True)


if __name__ == "__main__":
    main()
