"""Auditable existential queries and exact restricted-space regressions."""
import argparse
import itertools
import json
import math
import time
from pathlib import Path

import z3

from v03_enumerate import build_constraints, vec, MIDDLE_D, MIDDLE_N
from v03_model import check, _module, _params
from v03_evidence import (DEFAULT_OUT, metadata, prepare, sha, write_json,
                          replay, key_from_model)


def middle_formula(states):
    terms = []
    for u, v, diff in ((0, 1, MIDDLE_D), (2, 3, MIDDLE_D),
                       (0, 2, MIDDLE_N), (1, 3, MIDDLE_N)):
        a, b = sum(states[u][10], []), sum(states[v][10], [])
        terms.extend(x ^ y == d for x, y, d in zip(a, b, vec(diff)))
    return z3.And(*terms)


class Queries:
    def __init__(self, middle, directory, timeout, resume=False):
        self.middle, self.directory, self.timeout = middle, directory, timeout
        self.solver, self.base, _, self.keys, self.states = build_constraints(middle, True)
        self.solver.set(timeout=timeout)
        self.path = directory / 'constraints.smt2'
        smt = self.solver.to_smt2()
        if resume:
            # SMT-LIB let names depend on the process's AST allocation order.
            saved = z3.parse_smt2_string(self.path.read_text(encoding='utf-8'))
            current = self.solver.assertions()
            if len(saved) != len(current) or not all(z3.eq(a, b) for a, b in zip(saved, current)):
                raise AssertionError('checkpoint constraints differ')
            checkpoints = []
            for name in ('queries.json', 'queries.json.tmp'):
                path = directory / name
                if path.exists():
                    checkpoints.append(json.loads(path.read_text(encoding='utf-8')))
            self.rows = max(checkpoints, key=len) if checkpoints else []
            for old in checkpoints:
                if old != self.rows[:len(old)]:
                    raise AssertionError('checkpoint prefixes differ')
            for path in sorted(directory.glob('queries_log_*.jsonl')):
                for line in path.read_text(encoding='utf-8').splitlines():
                    row = json.loads(line)
                    existing = [r for r in self.rows if r['label'] == row['label']]
                    if existing and existing[0] != row:
                        raise AssertionError('checkpoint log conflict')
                    if not existing:
                        self.rows.append(row)
        else:
            self.path.write_text(smt, encoding='utf-8')
            self.rows = []
        self.resumed_count = len(self.rows)
        log_index = len(list(directory.glob('queries_log_*.jsonl')))
        self.stream = (directory / f'queries_log_{log_index:04d}.jsonl').open('x', encoding='utf-8')

    def query(self, label, extra):
        for row in self.rows:
            if row['label'] == label:
                if row['extra_assertion'] != extra.sexpr():
                    raise AssertionError('checkpoint query differs')
                return row
        self.solver.push()
        self.solver.add(extra)
        start = time.perf_counter()
        result = self.solver.check()
        row = {'label': label, 'extra_assertion': extra.sexpr(),
               'result': str(result), 'seconds': time.perf_counter() - start}
        if result == z3.sat:
            model = self.solver.model()
            row['witness'] = replay(key_from_model(model, self.base), self.middle,
                                   (model, self.keys, self.states))
        elif result == z3.unknown:
            row['reason_unknown'] = self.solver.reason_unknown()
        self.rows.append(row)
        self.solver.pop()
        # Hold one append stream open; avoid repeatedly replacing a watched file.
        self.stream.write(json.dumps(row) + '\n')
        self.stream.flush()
        return row

    def save(self, extra):
        self.stream.close()
        final_queries = self.directory / 'queries_final.json'
        write_json(final_queries, self.rows)
        report = {**metadata(), 'profile': 'with_middle' if self.middle else 'baseline',
                  'timeout_ms': self.timeout, 'smt2_sha256': sha(self.path),
                  'queries_file': final_queries.name,
                  'queries_sha256': sha(final_queries),
                  'query_count': len(self.rows),
                  'resumed_query_count': self.resumed_count,
                  'unknown_count': sum(r['result'] == 'unknown' for r in self.rows),
                  **extra}
        write_json(self.directory / 'result.json', report)
        return report


def support(args, mode):
    tag = 'with_middle' if args.middle else 'baseline'
    if args.theta is not None:
        tag += f'_theta_{args.theta:X}'
    directory = args.outdir / (mode + '_' + tag)
    if args.resume_queries:
        if (directory / 'result.json').exists():
            raise FileExistsError('Completed output must not be overwritten')
    else:
        directory = prepare(directory)
    q = Queries(args.middle, directory, args.timeout_ms, args.resume_queries)
    condition = z3.BoolVal(True) if args.theta is None else q.keys[0][10][1] == args.theta
    expressions = [q.keys[0][10][1]] if mode == 'theta' else q.base
    sets = []
    for j, expression in enumerate(expressions):
        rows = [q.query(f'{mode}_{j}_{v:X}', z3.And(condition, expression == v))
                for v in range(16)]
        sets.append({r: [f'{v:X}' for v, row in enumerate(rows) if row['result'] == r]
                     for r in ('sat', 'unsat', 'unknown')})
        print(f'{mode} {tag} position {j}: {sets[-1]}', flush=True)
    extra = {'supports': sets, 'theta_filter': args.theta,
             'scope': 'marginal existential support; neither distribution nor independence'}
    if mode == 'theta':
        row = q.query('theta_bit2_nonzero', z3.And(condition, q.keys[0][10][1] & 4 != 0))
        extra['bit2_nonzero_result'] = row['result']
    else:
        extra['cartesian_upper_bound'] = math.prod(len(s['sat']) + len(s['unknown']) for s in sets)
        extra['upper_bound_rule'] = 'include unknown values; multiply marginal sizes, not exact domain count'
    q.save(extra)


def relation(args):
    directory = prepare(args.outdir / 'relation')
    q = Queries(False, directory, args.timeout_ms)
    outside = q.query('base_outside_middle', z3.Not(middle_formula(q.states)))
    inside = q.query('middle_nonempty', middle_formula(q.states))
    if outside['result'] == 'sat' and outside['witness']['in_middle']:
        raise AssertionError('outside witness satisfies middle')
    if inside['result'] == 'sat' and not inside['witness']['in_middle']:
        raise AssertionError('inside witness fails middle')
    q.save({'strict_inclusion_verified': outside['result'] == 'sat',
            'middle_nonempty_verified': inside['result'] == 'sat',
            'subset_basis': 'middle model adds constraints to identical fixed-difference base model'})


def regression(args):
    directory = prepare(args.outdir / 'regression')
    anchors = ['A043F9645102B05409859E33DA128E71',
               '087E7A543AB0863C40104C15C414ABE3']
    results = []
    # Enumerate all 256 settings of nibbles 0 and 15; freeze the other 120 bits.
    for index, anchor in enumerate(anchors):
        for middle in (False, True):
            tag = f'anchor{index}_' + ('middle' if middle else 'base')
            expected = {}
            for x, y in itertools.product(range(16), repeat=2):
                chars = list(anchor)
                chars[0], chars[15] = f'{x:X}', f'{y:X}'
                k = ''.join(chars)
                checks, trajectories, masters = check(k)
                # Include rejected keys in the independent schedule comparison.
                if [t[1] for t in trajectories] != [
                        _module['key_schedule'](v, _params) for v in masters]:
                    raise AssertionError('restricted-space schedule mismatch')
                accepted = all(v for name, v in checks.items()
                               if middle or not name.startswith('middle_'))
                if accepted:
                    expected[k] = replay(k, middle)
            solver, base, _, keys, states = build_constraints(middle, True)
            solver.set(timeout=args.timeout_ms)
            solver.add(*[v == int(c, 16) for j, (v, c) in enumerate(zip(base, anchor))
                         if j not in (0, 15)])
            smt = directory / (tag + '.smt2')
            smt.write_text(solver.to_smt2(), encoding='utf-8')
            observed = {}
            while True:
                answer = solver.check()
                if answer != z3.sat:
                    break
                model = solver.model()
                k = key_from_model(model, base)
                if k in observed:
                    raise AssertionError('regression duplicate key')
                observed[k] = replay(k, middle, (model, keys, states))
                solver.add(z3.Or(*[v != int(c, 16) for v, c in zip(base, k)]))
            complete = answer == z3.unsat
            equal = set(expected) == set(observed)
            if complete and not equal:
                raise AssertionError('SMT/concrete exact key-set mismatch')
            projections = {}
            for field in ('joint_projection', 'ciphertext_projection'):
                e = {tuple(v[field]) for v in expected.values()}
                o = {tuple(v[field]) for v in observed.values()}
                if complete and e != o:
                    raise AssertionError('projection-set mismatch')
                projections[field] = {'concrete': len(e), 'smt': len(o), 'equal': e == o}
            write_json(directory / (tag + '_witnesses.json'), list(observed.values()))
            results.append({'case': tag, 'anchor': anchor, 'varying_nibbles': [0, 15],
                            'concrete_trials': 256, 'concrete_accepted': len(expected),
                            'smt_accepted': len(observed), 'terminal_result': str(answer),
                            'reason_unknown': solver.reason_unknown() if answer == z3.unknown else None,
                            'smt2_sha256': sha(smt), 'key_sets_equal': equal,
                            'projections': projections, 'result': 'PASS' if complete and equal else 'UNRESOLVED'})
            print(f'regression {tag}: {results[-1]["result"]} ({len(expected)} keys)', flush=True)
    write_json(directory / 'result.json', {**metadata(), 'timeout_ms': args.timeout_ms,
               'scope': 'four 256-key slices only; no full-domain extrapolation',
               'cases': results, 'result': 'PASS' if all(r['result'] == 'PASS' for r in results) else 'UNRESOLVED'})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=['theta', 'nibbles', 'relation', 'regression', 'all'], default='all')
    parser.add_argument('--middle', action='store_true')
    parser.add_argument('--theta', type=lambda s: int(s, 16), choices=range(16))
    parser.add_argument('--timeout-ms', type=int, default=15000)
    parser.add_argument('--outdir', type=Path, default=DEFAULT_OUT)
    parser.add_argument('--resume-queries', action='store_true')
    args = parser.parse_args(argv)
    if args.timeout_ms <= 0:
        parser.error('timeout must be positive')
    if args.resume_queries and args.mode not in ('theta', 'nibbles'):
        parser.error('--resume-queries requires theta or nibbles mode')
    if args.mode == 'all':
        if args.theta is not None:
            parser.error('use --theta with theta or nibbles mode only')
        relation(args)
        regression(args)
        args.middle = False
        support(args, 'theta')
        args.middle = True
        support(args, 'theta')
        support(args, 'nibbles')
    elif args.mode in ('theta', 'nibbles'):
        support(args, args.mode)
    else:
        if args.theta is not None:
            parser.error('--theta requires theta or nibbles mode')
        (relation if args.mode == 'relation' else regression)(args)


if __name__ == '__main__':
    main()
