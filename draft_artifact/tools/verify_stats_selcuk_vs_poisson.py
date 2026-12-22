#!/usr/bin/env python3
"""
Standalone pure-Python 3 script comparing Selcuk normal-approximation success
probability vs. exact Poisson tail probabilities, and checking operation/memory
exponents for SK 13r (1+10+2), RK 22r (2+18+2), SK 12r (2+10+0), RK 20r (2+18+0).

Outputs: stats_selcuk_vs_poisson.json (in CWD or --out).
"""

from __future__ import annotations

import argparse
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def norm_ppf(p: float) -> float:
    lo, hi = -12.0, 12.0
    for _ in range(120):
        mid = 0.5 * (lo + hi)
        if norm_cdf(mid) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def poisson_tail(lam: float, k: int) -> float:
    """Exact P(X >= k) for X ~ Poisson(lam)."""
    if k <= 0:
        return 1.0
    cdf = 0.0
    term = math.exp(-lam)
    for i in range(k):
        cdf += term
        term *= lam / (i + 1)
    return max(0.0, 1.0 - cdf)


def eval_case(label: str, mode: str, pb_log2: float, d_log2: float, log2_ng: float, h: int) -> Dict:
    if mode == "SK_rect":
        mu = 2.0 ** (2.0 * d_log2 - 66.0 + pb_log2)
    elif mode == "RK_rect":
        mu = 2.0 ** (2.0 * d_log2 - 64.0 + pb_log2)
    elif mode == "Boom_1side":
        # d_log2 is total ACPC queries = 4*A, so A = D/4
        mu = 2.0 ** (d_log2 - 2.0 + pb_log2)
    else:
        raise ValueError(f"Unknown mode: {mode}")

    sn = 2.0 ** (64.0 + pb_log2)
    lam_w = mu / sn
    rho = 2.0 ** (-h)
    z = norm_ppf(1.0 - rho)
    ps_normal = norm_cdf((math.sqrt(mu * sn) - z) / math.sqrt(sn + 1.0))

    tau_rows: List[Dict] = []
    for tau in range(1, 10):
        pt = poisson_tail(mu, tau)
        pw = poisson_tail(lam_w, tau)
        log2_pw = math.log2(pw) if pw > 0 else None
        log2_keep = (log2_ng + log2_pw) if log2_pw is not None else None
        tau_rows.append(
            {
                "tau": tau,
                "p_true_pct": round(100.0 * pt, 4),
                "log2_p_wrong": round(log2_pw, 4) if log2_pw is not None else None,
                "log2_expected_keep": round(log2_keep, 4) if log2_keep is not None else None,
            }
        )
        if log2_pw is not None and log2_pw < -h - 6:
            break

    return {
        "label": label,
        "mode": mode,
        "pb_log2": pb_log2,
        "d_log2": d_log2,
        "log2_ng": log2_ng,
        "h": h,
        "mu": round(mu, 4),
        "signal_to_noise": round(sn, 4),
        "wrong_lambda": round(lam_w, 8),
        "z_norm_ppf": round(z, 6),
        "selcuk_normal_ps_pct": round(100.0 * ps_normal, 4),
        "poisson_thresholds": tau_rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare Selcuk vs Poisson stats for Splight attacks.")
    parser.add_argument("--out", default="stats_selcuk_vs_poisson.json", help="Output JSON path.")
    args = parser.parse_args()

    cases = [
        eval_case("SK 13r (1+10+2), PB=2^-58, D=2^62, h=20", "SK_rect", -58.0, 62.0, 68.0, 20),
        eval_case("SK 13r (1+10+2), PB=2^-58, D=2^62, h=24", "SK_rect", -58.0, 62.0, 68.0, 24),
        eval_case("SK 13r (1+10+2), PB=2^-58, D=2^63, h=24", "SK_rect", -58.0, 63.0, 68.0, 24),
        eval_case("SK 13r (1+10+2), PB=2^-53.27, D=2^59.64, h=24", "SK_rect", -53.27, 59.64, 68.0, 24),
        eval_case("SK 13r (1+10+2), PB=2^-53.27, D=2^62, h=24", "SK_rect", -53.27, 62.0, 68.0, 24),
        eval_case("RK 22r (2+18+2), PB=2^-56, D=2^60 (4D=2^62), h=20", "RK_rect", -56.0, 60.0, 58.0, 20),
        eval_case("RK 22r (2+18+2), PB=2^-56, D=2^61 (4D=2^63), h=20", "RK_rect", -56.0, 61.0, 58.0, 20),
        eval_case("SK 12r Boomerang (2+10+0), PB=2^-58, D_tot=2^60, h=20", "Boom_1side", -58.0, 60.0, 52.0, 20),
        eval_case("RK 20r Boomerang (2+18+0), PB=2^-56, D_tot=2^58, h=20", "Boom_1side", -56.0, 58.0, 30.0, 20),
    ]

    log2_n_gf = math.log2(3.0 * (2.0 ** 36))
    cost_checks = {
        "sk13_pb58_d62": {
            "log2_partial_enc": 20.0 + 62.0,
            "log2_total_quartets": 20.0 + (2.0 * 62.0 - 34.0),
            "log2_counter_updates": 20.0 + (2.0 * 62.0 - 34.0) - 48.0,
            "log2_peak_bytes_34D": round(math.log2(34.0) + 62.0, 4),
        },
        "sk13_pb53_27_d59_64": {
            "log2_partial_enc": round(20.0 + 59.64, 4),
            "log2_total_quartets": round(20.0 + (2.0 * 59.64 - 34.0), 4),
            "log2_counter_updates": round(20.0 + (2.0 * 59.64 - 34.0) - 48.0, 4),
            "log2_peak_bytes_34D": round(math.log2(34.0) + 59.64, 4),
        },
        "rk22_opt_pb56_d60": {
            "log2_N_Gamma_f_exact": round(log2_n_gf, 6),
            "log2_sig_evals": round(62.0 + log2_n_gf, 4),
            "log2_total_emitted_quartets": round(56.0 + log2_n_gf, 4),
            "log2_plaintext_checks_upper_bound_NG_2e58": 56.0 + 58.0,
            "log2_explicit_pair_work": round(93.0 + log2_n_gf, 4),
            "log2_raw_data_bytes": 66.0,
            "log2_sig_cache_bytes": 65.0,
            "log2_pair_table_128_bytes": 98.0,
        },
    }

    report = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "note": (
                "Selcuk normal approximation vs exact Poisson tail probabilities; "
                "assumes homogeneous independent wrong keys. "
                "RK22 N_Gamma_f uses exact 3*2^36; N_G uses upper bound 2^58."
            ),
        },
        "cases": cases,
        "cost_checks": cost_checks,
    }
    out_path = Path(args.out)
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[STATS] Wrote {out_path}")
    for c in cases:
        print(f"  {c['label']}: mu={c['mu']}, SN={c['signal_to_noise']}, Selcuk={c['selcuk_normal_ps_pct']:.2f}%")


if __name__ == "__main__":
    main()
