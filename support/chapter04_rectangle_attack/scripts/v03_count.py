"""Exact count of base master keys in a fixed-difference domain via SAT blocking.

Progress is throttled and results are written incrementally so the run can be
observed and resumed. Distinct base keys K (128-bit) are the counted object.
"""
import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import z3

from v03_enumerate import build_constraints, concrete_keys, project_joint, project_f
from v03_model import _params, _module

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--middle', action='store_true')
    parser.add_argument('--timeout-ms', type=int, default=15000)
    parser.add_argument('--cap', type=int, default=0, help='stop after this many keys; 0 = run to UNSAT')
    args = parser.parse_args()
    profile = 'with_middle' if args.middle else 'baseline'
    solver, base, masters, keys = build_constraints(args.middle)
    found = []
    theta_count = {}
    joint_set = set()
    f_set = set()
    start = time.perf_counter()
    status = 'running'
    while True:
        solver.set(timeout=args.timeout_ms)
        res = solver.check()
        if res == z3.unsat:
            status = 'exhausted'
            break
        if res == z3.unknown:
            status = 'timeout_partial'
            break
        model = solver.model()
        k = ''.join(f'{model.eval(v, model_completion=True).as_long():X}' for v in base)
        if k in found:
            break
        found.append(k)
        solver.add(z3.Or(*[base[j] != int(k[j], 16) for j in range(32)]))
        ck = concrete_keys(k)
        t = ck[0][10][1]
        theta_count[t] = theta_count.get(t, 0) + 1
        joint_set.add(tuple(project_joint(ck)))
        f_set.add(tuple(project_f(ck)))
        n = len(found)
        if n % 2000 == 0:
            elapsed = time.perf_counter() - start
            print(f'progress keys={n} theta={len(theta_count)} joint={len(joint_set)} f={len(f_set)} t={elapsed:.1f}s', flush=True)
        if args.cap and n >= args.cap:
            status = 'capped'
            break
    elapsed = time.perf_counter() - start
    report = {
        'study_date': '2026-11-23', 'profile': profile,
        'recorded_at_utc': datetime.now(timezone.utc).isoformat(),
        'status': status, 'base_key_count': len(found),
        'elapsed_seconds': elapsed,
        'theta_distribution': {f'{t:X}': c for t, c in sorted(theta_count.items())},
        'joint_projection_count': len(joint_set),
        'ciphertext_projection_count': len(f_set),
        'timeout_ms': args.timeout_ms,
    }
    outdir = ROOT/'artifacts'/'rk'/'v03_20261123'
    outdir.mkdir(parents=True, exist_ok=True)
    path = outdir/f'{profile}_count.json'
    path.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2), flush=True)


if __name__ == '__main__':
    main()
