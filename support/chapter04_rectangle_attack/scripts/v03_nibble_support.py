"""For each base-key nibble, enumerate its achievable values in a domain."""
import argparse
import json
import z3

from v03_enumerate import build_constraints

ROOT = None


def main():
    import sys
    from pathlib import Path
    global ROOT
    ROOT = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser()
    parser.add_argument('--middle', action='store_true')
    parser.add_argument('--theta', type=lambda s: int(s, 16) if s != 'all' else None, default=None)
    parser.add_argument('--timeout-ms', type=int, default=8000)
    args = parser.parse_args()
    solver, base, masters, keys = build_constraints(args.middle)
    if args.theta is not None:
        solver.add(keys[0][10][1] == args.theta)
    support = {}
    for j in range(32):
        vals = []
        for v in range(16):
            s = z3.SolverFor('QF_BV')
            s.set(timeout=args.timeout_ms, random_seed=20261123)
            s.add(solver.assertions())
            s.add(base[j] == v)
            r = s.check()
            if r == z3.sat:
                vals.append(f'{v:X}')
        support[j] = vals
        print(f'nibble {j:2d}: {len(vals):2d} values -> {"".join(vals)}', flush=True)
    outdir = ROOT/'artifacts'/'rk'/'v03_20261123'
    outdir.mkdir(parents=True, exist_ok=True)
    tag = ('m' if args.middle else 'b') + ('_t'+f'{args.theta:X}' if args.theta is not None else '')
    (outdir/f'nibble_support_{tag}.json').write_text(json.dumps({
        'study_date': '2026-11-23', 'profile': 'with_middle' if args.middle else 'baseline',
        'theta': None if args.theta is None else f'{args.theta:X}',
        'nibble_support': support,
        'total_possible': 2**(sum(len(v) for v in support.values())),
        'scope': 'per-nibble achievable value sets; NOT a count and NOT a proof of independence'}, indent=2))


if __name__ == '__main__':
    main()
