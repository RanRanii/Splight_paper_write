"""Bounded, witnessed enumeration. Only UNSAT exhaustion gives exact counts."""
import argparse
import json
import time
from collections import Counter
from pathlib import Path

import z3

from v03_enumerate import build_constraints
from v03_evidence import (DEFAULT_OUT, metadata, prepare, sha, write_json,
                          replay, key_from_model)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--middle', action='store_true')
    parser.add_argument('--theta', type=lambda s: int(s, 16), choices=range(16))
    parser.add_argument('--timeout-ms', type=int, default=15000)
    parser.add_argument('--cap', type=int, default=1024)
    parser.add_argument('--max-seconds', type=float, default=180)
    parser.add_argument('--outdir', type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)
    if args.cap < 0 or args.timeout_ms <= 0 or args.max_seconds <= 0:
        parser.error('cap must be nonnegative and time limits positive')
    profile = 'with_middle' if args.middle else 'baseline'
    tag = profile + (f'_theta_{args.theta:X}' if args.theta is not None else '')
    directory = prepare(args.outdir / ('count_' + tag))
    solver, base, _, keys, states = build_constraints(args.middle, True)
    if args.theta is not None:
        solver.add(keys[0][10][1] == args.theta)
    smt = directory / 'constraints.smt2'
    smt.write_text(solver.to_smt2(), encoding='utf-8')
    info = {**metadata(), 'profile': profile, 'theta_filter': args.theta,
            'timeout_ms': args.timeout_ms, 'cap': args.cap,
            'max_seconds': args.max_seconds, 'smt2_sha256': sha(smt)}
    write_json(directory / 'manifest.json', info)
    seen, joint, rear, theta = set(), set(), set(), Counter()
    start, status, reason = time.perf_counter(), 'running', None
    witness_path = directory / 'witnesses.jsonl'
    with witness_path.open('x', encoding='utf-8') as stream:
        while True:
            remaining = args.max_seconds - (time.perf_counter() - start)
            if remaining <= 0:
                status = 'wall_limit_partial'
                break
            solver.set(timeout=max(1, min(args.timeout_ms, int(1000 * remaining))))
            result = solver.check()
            if result == z3.unsat:
                status = 'exhausted'
                break
            if result == z3.unknown:
                status, reason = 'unknown_partial', solver.reason_unknown()
                break
            model = solver.model()
            k = key_from_model(model, base)
            if k in seen:
                raise AssertionError('duplicate base key despite blocking')
            record = replay(k, args.middle, (model, keys, states))
            if args.theta is not None and int(record['theta'], 16) != args.theta:
                raise AssertionError('theta filter mismatch')
            stream.write(json.dumps(record) + '\n')
            stream.flush()
            seen.add(k)
            joint.add(tuple(record['joint_projection']))
            rear.add(tuple(record['ciphertext_projection']))
            theta[record['theta']] += 1
            solver.add(z3.Or(*[v != int(c, 16) for v, c in zip(base, k)]))
            if len(seen) % 256 == 0:
                print(f'{tag}: {len(seen)} replayed keys', flush=True)
            if args.cap and len(seen) >= args.cap:
                status = 'capped'
                break
    report = {**info, 'status': status, 'reason_unknown': reason,
              'elapsed_seconds': time.perf_counter() - start,
              'count_semantics': 'exact' if status == 'exhausted' else 'lower_bounds',
              'base_key_count': len(seen), 'joint_projection_count': len(joint),
              'ciphertext_projection_count': len(rear),
              'enumerated_theta_counts_not_distribution': dict(sorted(theta.items())),
              'replayed_keys': len(seen), 'replayed_tracks': 4 * len(seen),
              'witnesses_sha256': sha(witness_path)}
    write_json(directory / 'result.json', report)
    print(json.dumps({k: report[k] for k in ('profile', 'status', 'base_key_count',
          'joint_projection_count', 'ciphertext_projection_count')}), flush=True)


if __name__ == '__main__':
    main()
