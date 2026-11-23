"""Determine the support of theta = RK_10^(a)[1] over the fixed-difference domain."""
import argparse
import json
from pathlib import Path

import z3

from v03_enumerate import build_constraints

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--middle', action='store_true')
    parser.add_argument('--timeout-ms', type=int, default=10000)
    args = parser.parse_args()
    solver, base, masters, keys = build_constraints(args.middle)
    theta_expr = keys[0][10][1]
    support = {}
    for t in range(16):
        s = z3.SolverFor('QF_BV')
        s.set(timeout=args.timeout_ms, random_seed=20261123)
        s.add(solver.assertions())
        s.add(theta_expr == t)
        r = s.check()
        support[t] = str(r)
        print(f'theta={t:X}: {r}', flush=True)
    outdir = ROOT/'artifacts'/'rk'/'v03_20261123'
    outdir.mkdir(parents=True, exist_ok=True)
    name = ('theta_support_middle.json' if args.middle else 'theta_support_baseline.json')
    (outdir/name).write_text(json.dumps({
        'study_date': '2026-11-23', 'profile': 'with_middle' if args.middle else 'baseline',
        'support': {f'{t:X}': support[t] for t in range(16)},
        'scope': 'existential support per theta value; not a distribution or count'}, indent=2))


if __name__ == '__main__':
    main()
