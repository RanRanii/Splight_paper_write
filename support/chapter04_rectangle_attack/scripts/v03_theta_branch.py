"""Count base keys for a fixed theta value (rare branch), and verify replay."""
import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import z3

from v03_enumerate import build_constraints, concrete_keys, project_joint, project_f

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--middle', action='store_true')
    parser.add_argument('--theta', type=lambda s: int(s, 16), required=True)
    parser.add_argument('--timeout-ms', type=int, default=15000)
    parser.add_argument('--cap', type=int, default=0)
    args = parser.parse_args()
    solver, base, masters, keys = build_constraints(args.middle)
    solver.add(keys[0][10][1] == args.theta)
    found = []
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
        found.append(k)
        solver.add(z3.Or(*[base[j] != int(k[j], 16) for j in range(32)]))
        ck = concrete_keys(k)
        joint_set.add(tuple(project_joint(ck)))
        f_set.add(tuple(project_f(ck)))
        if args.cap and len(found) >= args.cap:
            status = 'capped'
            break
    elapsed = time.perf_counter() - start
    report = {
        'study_date': '2026-11-23', 'profile': 'with_middle' if args.middle else 'baseline',
        'recorded_at_utc': datetime.now(timezone.utc).isoformat(),
        'theta': f'{args.theta:X}', 'status': status,
        'base_key_count': len(found), 'elapsed_seconds': elapsed,
        'joint_projection_count': len(joint_set),
        'ciphertext_projection_count': len(f_set),
    }
    outdir = ROOT/'artifacts'/'rk'/'v03_20261123'
    outdir.mkdir(parents=True, exist_ok=True)
    path = outdir/f'theta_{args.theta:X}.json'
    path.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2), flush=True)


if __name__ == '__main__':
    main()
