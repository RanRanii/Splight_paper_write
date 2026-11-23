"""Independently certify saved V-03 evidence, without rerunning full searches.

Exit codes: 0 PASS, 1 FAIL, 2 INCOMPLETE/UNRESOLVED. A PASS for capped
counts certifies only witnessed lower bounds, never a key distribution.
Only ROOT/certification.json is written. Run after all producers finish.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys

import z3

PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parents[1]
SCRIPTS = Path(__file__).resolve().parent
DEFAULT_ROOT = PACKAGE / 'artifacts/rk/v03_corrected_20261123'
REQUIRED = {'count_baseline', 'count_with_middle', 'theta_baseline',
            'theta_with_middle', 'nibbles_with_middle', 'relation', 'regression'}
FIELDS = ('base_key', 'masters_abcd', 'checks', 'in_base', 'in_middle',
          'theta', 'joint_projection', 'ciphertext_projection',
          'round_keys_abcd', 'external_replay')


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Certificate:
    def __init__(self, timeout):
        self.timeout = timeout
        self.files, self.issues, self.directories = {}, [], {}

    def issue(self, status, where, message):
        self.issues.append({'status': status, 'where': str(where), 'message': message})
        print(f'{status}: {where}: {message}', file=sys.stderr, flush=True)

    def read(self, path, expected=None):
        path = Path(path).resolve()
        if not path.is_file():
            self.files[str(path)] = {'status': 'INCOMPLETE', 'sha256': None}
            raise FileNotFoundError(path)
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        entry = self.files.setdefault(str(path), {'sha256': digest, 'status': 'PASS',
                                                  'expected_sha256': []})
        require(entry['sha256'] == digest, f'file changed during certification: {path}')
        if expected is not None:
            entry['expected_sha256'].append(expected)
            if digest != str(expected).lower():
                entry['status'] = 'FAIL'
                raise ValueError(f'SHA256 mismatch: {path}')
        return data

    def json(self, path, expected=None):
        return json.loads(self.read(path, expected).decode('utf-8-sig'))

    def guard(self, name, action):
        start = len(self.issues)
        details = None
        try:
            details = action()
        except FileNotFoundError as exc:
            self.issue('INCOMPLETE', name, str(exc))
        except Exception as exc:
            self.issue('FAIL', name, f'{type(exc).__name__}: {exc}')
        statuses = {i['status'] for i in self.issues[start:]}
        status = next((s for s in ('FAIL', 'INCOMPLETE', 'UNRESOLVED') if s in statuses), 'PASS')
        self.directories[str(name)] = {'status': status, 'details': details}


def domain(info):
    require(info['profile'] in ('baseline', 'with_middle'), 'invalid profile')
    return info['profile'] == 'with_middle'


def verify_metadata(cert, info, root):
    from v03_model import IMPL
    require(info['delta_K'] == '20000000000000000020008002000000', 'Delta K mismatch')
    require(info['nabla_K'] == '200000000002000000C0002000000800', 'Nabla K mismatch')
    require(Path(info['implementation']).resolve() == IMPL.resolve(), 'external enc path mismatch')
    cert.read(IMPL, info['implementation_sha256'])
    sources = info['source_sha256']
    require(set(sources) == {p.name for p in SCRIPTS.glob('v03_*.py')}, 'source inventory mismatch')
    matches = {}
    for name, expected in sources.items():
        require(Path(name).name == name, 'invalid source filename')
        candidates = [('current', SCRIPTS / name),
                      ('source_initial', root / 'source_initial' / name)]
        checked, matching = {}, []
        for label, path in candidates:
            if path.is_file():
                digest = hashlib.sha256(cert.read(path)).hexdigest()
                checked[label] = digest
                if digest == expected.lower():
                    matching.append(label)
        require(matching, f'no current/archived source matches {name}: {expected}')
        matches[name] = {'recorded_sha256': expected, 'matched_sources': matching,
                         'observed_sha256': checked}
    return matches


class SavedSMT:
    def __init__(self, cert, path, expected):
        self.cert = cert
        assertions = z3.parse_smt2_string(cert.read(path, expected).decode('utf-8'))
        # Visit the expression DAG once. z3util.get_vars repeatedly deduplicates
        # an expanding list of stringified variables and is costly here.
        self.decls, visited, pending = {}, set(), list(assertions)
        while pending:
            node = pending.pop()
            if node.get_id() in visited:
                continue
            visited.add(node.get_id())
            if z3.is_const(node) and node.decl().kind() == z3.Z3_OP_UNINTERPRETED:
                self.decls[node.decl().name()] = node
            pending.extend(node.children())
        self.base = [self.decls[f'k_{j}'] for j in range(32)]
        require(all(z3.is_bv(v) and v.size() == 4 for v in self.base), 'invalid base key sorts')
        self.solver = z3.SolverFor('QF_BV')
        self.solver.set(timeout=cert.timeout, random_seed=20261122)
        self.solver.add(assertions)

    def extra(self, text):
        terms = z3.parse_smt2_string('(assert ' + text + ')', decls=self.decls)
        require(len(terms) == 1, 'expected exactly one extra assertion')
        return terms[0]

    def pin(self, key):
        return [v == int(c, 16) for v, c in zip(self.base, key)]

    def block(self, key):
        self.solver.add(z3.Or(*[v != int(c, 16) for v, c in zip(self.base, key)]))

    def verify(self, where, expected, extra=None, key=None, record=None):
        self.solver.push()
        try:
            if extra is not None:
                self.solver.add(extra)
            if key is not None:
                self.solver.add(*self.pin(key))
            answer = self.solver.check()
            if answer == z3.unknown:
                self.cert.issue('UNRESOLVED', where, self.solver.reason_unknown())
            else:
                require(str(answer) == expected, f'{where}: expected {expected}, got {answer}')
                if record is not None and answer == z3.sat:
                    model = self.solver.model()
                    rounds = [[''.join(f'{model.eval(self.decls[f"u{u}_n{i}_{j}"]).as_long():X}'
                                       for j in range(8)) for i in range(22)] for u in range(4)]
                    require(rounds == record['round_keys_abcd'], f'{where}: SMT round-key mismatch')
            return str(answer)
        finally:
            self.solver.pop()


def replay_record(record, middle, theta=None):
    from v03_evidence import replay
    key = record['base_key']
    require(re.fullmatch('[0-9A-F]{32}', key) is not None, 'invalid base key encoding')
    actual = replay(key, middle)
    for field in FIELDS:
        require(record[field] == actual[field], f'{key}: replay mismatch in {field}')
    require(record['symbolic_replay'] == 'PASS', f'{key}: missing original symbolic replay')
    if theta is not None:
        require(int(actual['theta'], 16) == theta, f'{key}: theta filter mismatch')
    return actual


def certify_count(cert, directory, info):
    manifest = cert.json(directory / 'manifest.json')
    for key, value in manifest.items():
        require(info[key] == value, f'manifest/result mismatch: {key}')
    sources = verify_metadata(cert, manifest, directory.parent)
    middle, theta = domain(info), info['theta_filter']
    smt = SavedSMT(cert, directory / 'constraints.smt2', info['smt2_sha256'])
    data = cert.read(directory / 'witnesses.jsonl', info['witnesses_sha256'])
    records = [json.loads(line) for line in data.decode('utf-8').splitlines()]
    seen, joint, rear, frequencies = set(), set(), set(), Counter()
    for index, record in enumerate(records):
        actual = replay_record(record, middle, theta)
        key = actual['base_key']
        require(key not in seen, f'duplicate count key at row {index}: {key}')
        smt.verify(f'{directory.name}/row{index}', 'sat', key=key, record=actual)
        seen.add(key)
        joint.add(tuple(actual['joint_projection']))
        rear.add(tuple(actual['ciphertext_projection']))
        frequencies[actual['theta']] += 1
        if (index + 1) % 256 == 0:
            print(f'{directory.name}: {index + 1} saved witnesses certified', flush=True)
    expected = {'base_key_count': len(seen), 'joint_projection_count': len(joint),
                'ciphertext_projection_count': len(rear), 'replayed_keys': len(seen),
                'replayed_tracks': 4 * len(seen),
                'enumerated_theta_counts_not_distribution': dict(frequencies)}
    for key, value in expected.items():
        require(info[key] == value, f'count result mismatch: {key}')
    status = info['status']
    require(status in ('exhausted', 'capped', 'wall_limit_partial', 'unknown_partial'),
            f'invalid or unfinished count status: {status}')
    require(info['count_semantics'] == ('exact' if status == 'exhausted' else 'lower_bounds'),
            'invalid count semantics')
    if status == 'exhausted':
        for key in seen:
            smt.block(key)
        smt.verify(directory.name + '/exhaustion', 'unsat')
    elif status == 'capped':
        require(info['cap'] > 0 and len(seen) == info['cap'], 'cap/count mismatch')
    elif status == 'unknown_partial':
        cert.issue('UNRESOLVED', directory.name, 'producer stopped UNKNOWN; witnessed counts are lower bounds')
    return {'sources': sources, **expected, 'producer_status': status,
            'count_semantics': info['count_semantics'], 'distribution_inferred': False}


def summarize_queries(cert, directory, info, rows):
    labels = {r['label']: r for r in rows}
    require(len(labels) == len(rows), 'duplicate query labels')
    require(info['query_count'] == len(rows), 'query count mismatch')
    require(info['unknown_count'] == sum(r['result'] == 'unknown' for r in rows),
            'unknown count mismatch')
    resumed = info.get('resumed_query_count', 0)
    require(type(resumed) is int and 0 <= resumed <= len(rows), 'invalid resumed_query_count')
    if directory.name == 'relation':
        require(set(labels) == {'base_outside_middle', 'middle_nonempty'}, 'relation queries incomplete')
        for label, flag, in_middle in (
                ('base_outside_middle', 'strict_inclusion_verified', False),
                ('middle_nonempty', 'middle_nonempty_verified', True)):
            row = labels[label]
            require(info[flag] == (row['result'] == 'sat'), f'relation summary mismatch: {flag}')
            if row['result'] == 'sat':
                require(row['witness']['in_middle'] == in_middle, f'relation witness mismatch: {label}')
    else:
        mode = 'theta' if directory.name.startswith('theta_') else 'nibbles'
        size = 1 if mode == 'theta' else 32
        expected_labels = {f'{mode}_{j}_{v:X}' for j in range(size) for v in range(16)}
        if mode == 'theta':
            expected_labels.add('theta_bit2_nonzero')
        require(set(labels) == expected_labels, 'missing or unexpected support queries')
        supports = [{answer: [f'{v:X}' for v in range(16)
                     if labels[f'{mode}_{j}_{v:X}']['result'] == answer]
                     for answer in ('sat', 'unsat', 'unknown')} for j in range(size)]
        require(info['supports'] == supports, 'support summary mismatch')
        if mode == 'theta':
            require(info['bit2_nonzero_result'] == labels['theta_bit2_nonzero']['result'],
                    'bit2 summary mismatch')
        else:
            upper = 1
            for support in supports:
                upper *= len(support['sat']) + len(support['unknown'])
            require(info['cartesian_upper_bound'] == upper, 'marginal upper bound mismatch')
    return resumed


def expected_query(smt, label, theta):
    theta_expr = smt.decls['u0_n10_1']
    condition = z3.BoolVal(True) if theta is None else theta_expr == theta
    if label == 'theta_bit2_nonzero':
        return z3.And(condition, theta_expr & 4 != 0)
    match = re.fullmatch(r'(theta|nibbles)_(\d+)_([0-9A-F])', label)
    if match:
        mode, position, value = match.groups()
        expr = theta_expr if mode == 'theta' else smt.base[int(position)]
        return z3.And(condition, expr == int(value, 16))
    # Independently recover KS_10 from the schedule rotation:
    # (RK_9, RK_6, RK_7, RK_8), for each of the four trajectories.
    states = [[smt.decls[f'u{u}_n{i}_{j}'] for i in (9, 6, 7, 8)
               for j in range(8)] for u in range(4)]
    terms = []
    delta = '00200000020000000000000000000000'
    nabla = '00000000000000000000200000020002'
    for u, v, difference in ((0, 1, delta), (2, 3, delta), (0, 2, nabla), (1, 3, nabla)):
        terms.extend(a ^ b == int(c, 16) for a, b, c in zip(states[u], states[v], difference))
    require(label in ('middle_nonempty', 'base_outside_middle'), 'unknown query label')
    middle = z3.And(*terms)
    return middle if label == 'middle_nonempty' else z3.Not(middle)


def certify_queries(cert, directory, info):
    sources = verify_metadata(cert, info, directory.parent)
    filename = info.get('queries_file', 'queries.json')
    require(Path(filename).name == filename, 'invalid queries_file path')
    rows = cert.json(directory / filename, info['queries_sha256'])
    resumed = summarize_queries(cert, directory, info, rows)
    smt = SavedSMT(cert, directory / 'constraints.smt2', info['smt2_sha256'])
    checked = []
    for row in rows:
        label, expected = row['label'], row['result']
        require(expected in ('sat', 'unsat', 'unknown'), 'invalid query result')
        extra = smt.extra(row['extra_assertion'])
        intended = expected_query(smt, label, info.get('theta_filter'))
        require(z3.eq(z3.simplify(extra), z3.simplify(intended)),
                f'{label}: saved assertion does not match the labelled query')
        if expected == 'unknown':
            cert.issue('UNRESOLVED', directory.name + '/' + label,
                       'saved query remains UNKNOWN: ' + str(row.get('reason_unknown')))
            answer = 'not_rerun_unknown'
        elif expected == 'sat':
            actual = replay_record(row['witness'], domain(info), info.get('theta_filter'))
            answer = smt.verify(label, 'sat', extra, actual['base_key'], actual)
        else:
            require('witness' not in row, f'{label}: unexpected UNSAT witness')
            answer = smt.verify(label, 'unsat', extra)
        checked.append({'label': label, 'saved_result': expected, 'recheck_result': answer})
    return {'sources': sources, 'queries_file': filename, 'resumed_query_count': resumed,
            'query_count': len(rows), 'queries': checked, 'distribution_inferred': False}


def enumerate_slice(cert, smt, where, middle):
    from v03_evidence import replay
    observed = {}
    while True:
        answer = smt.solver.check()
        if answer == z3.unknown:
            cert.issue('UNRESOLVED', where, smt.solver.reason_unknown())
            return observed, False
        if answer == z3.unsat:
            return observed, True
        require(len(observed) < 256, f'{where}: restricted SMT has more than 256 keys')
        model = smt.solver.model()
        key = ''.join(f'{model.eval(v, model_completion=True).as_long():X}' for v in smt.base)
        require(key not in observed, f'{where}: duplicate enumerated key')
        observed[key] = replay(key, middle)
        smt.block(key)


def certify_regression(cert, directory, info):
    from v03_model import check, _module, _params
    from v03_evidence import replay
    sources = verify_metadata(cert, info, directory.parent)
    cases = info['cases']
    names = [case['case'] for case in cases]
    require(len(names) == 4 and set(names) == {
        f'anchor{i}_{d}' for i in range(2) for d in ('base', 'middle')}, 'regression cases incomplete')
    results = []
    for case in cases:
        name, anchor = case['case'], case['anchor']
        middle = name.endswith('_middle')
        require(re.fullmatch('[0-9A-F]{32}', anchor) is not None, 'invalid regression anchor')
        require(case['varying_nibbles'] == [0, 15] and case['concrete_trials'] == 256,
                'unexpected regression slice')
        stored = cert.json(directory / (name + '_witnesses.json'), case.get('witnesses_sha256'))
        saved = {}
        for record in stored:
            actual = replay_record(record, middle)
            require(actual['base_key'] not in saved, 'duplicate regression witness')
            saved[actual['base_key']] = actual
        expected = {}
        for x, y in itertools.product(range(16), repeat=2):
            chars = list(anchor)
            chars[0], chars[15] = f'{x:X}', f'{y:X}'
            key = ''.join(chars)
            checks, tracks, masters = check(key)
            require([t[1] for t in tracks] == [_module['key_schedule'](k, _params) for k in masters],
                    'regression external replay mismatch (including rejected keys)')
            if all(v for k, v in checks.items() if middle or not k.startswith('middle_')):
                expected[key] = replay(key, middle)
        smt = SavedSMT(cert, directory / (name + '.smt2'), case['smt2_sha256'])
        for key, record in saved.items():
            smt.verify(name + '/saved', 'sat', key=key, record=record)
        observed, exhausted = enumerate_slice(cert, smt, name, middle)
        require(set(saved) <= set(expected), 'stored regression witness outside concrete slice')
        require(case['smt_accepted'] == len(saved), 'stored SMT count mismatch')
        require(case['concrete_accepted'] == len(expected), 'concrete count mismatch')
        require(case['key_sets_equal'] == (set(saved) == set(expected)), 'key equality flag mismatch')
        terminal = case['terminal_result']
        require(terminal in ('unsat', 'unknown'), 'unfinished regression terminal status')
        if terminal == 'unsat':
            require(set(saved) == set(expected), 'original exhausted set mismatch')
        else:
            cert.issue('UNRESOLVED', name, 'original restricted enumeration stopped UNKNOWN')
        if exhausted:
            require(set(observed) == set(expected), 'reloaded SMT/concrete key sets differ')
            if terminal == 'unsat':
                require(set(observed) == set(saved), 'reloaded SMT/saved key sets differ')
        for field in ('joint_projection', 'ciphertext_projection'):
            e = {tuple(r[field]) for r in expected.values()}
            s = {tuple(r[field]) for r in saved.values()}
            require(case['projections'][field] == {'concrete': len(e), 'smt': len(s), 'equal': e == s},
                    f'{name}: projection summary mismatch: {field}')
            if exhausted:
                require(e == {tuple(r[field]) for r in observed.values()}, 'reloaded projection mismatch')
        require(case['result'] == ('PASS' if terminal == 'unsat' and set(saved) == set(expected)
                                  else 'UNRESOLVED'), 'regression status mismatch')
        results.append({'case': name, 'saved_keys': len(saved), 'reloaded_keys': len(observed),
                        'exhausted': exhausted, 'producer_terminal_result': terminal,
                        'witness_original_digest_present': 'witnesses_sha256' in case})
    require(info['result'] == ('PASS' if all(c['result'] == 'PASS' for c in cases)
                              else 'UNRESOLVED'), 'overall regression status mismatch')
    return {'sources': sources, 'cases': results,
            'scope': 'four restricted slices only; no full-domain extrapolation'}


def certify_inputs(cert):
    manifest = cert.json(PACKAGE / 'artifacts/input_manifest.json')
    inputs = manifest['inputs']
    paths = [entry['path'] for entry in inputs]
    require(len(paths) == 11 and len(set(paths)) == 11, 'expected exactly eleven distinct inputs')
    require({'draft/chapters/03_boomerang_search.md', 'draft/chapters/04_rectangle_attack.md'}
            <= set(paths), 'chapter03/04 missing from input manifest')
    for entry in inputs:
        path = (REPO / entry['path']).resolve()
        require(path.is_relative_to(REPO.resolve()), 'input path escapes repository')
        cert.read(path, entry['sha256'])
    return {'verified_input_count': 11, 'chapter03_and_chapter04_included': True}


def certify_directory(cert, directory):
    info = cert.json(directory / 'result.json')
    # An optional manifest from a producer must agree with its final result.
    manifest_path = directory / 'manifest.json'
    if manifest_path.is_file() and not directory.name.startswith('count_'):
        manifest = cert.json(manifest_path)
        for key, value in manifest.items():
            require(info[key] == value, f'manifest/result mismatch: {key}')
    if directory.name.startswith('count_'):
        return certify_count(cert, directory, info)
    if directory.name == 'regression':
        return certify_regression(cert, directory, info)
    require(directory.name == 'relation' or directory.name.startswith(('theta_', 'nibbles_')),
            'unknown experiment directory')
    return certify_queries(cert, directory, info)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', '--outdir', dest='root', type=Path, default=DEFAULT_ROOT)
    parser.add_argument('--timeout-ms', type=int, default=15000,
                        help='timeout per replayed SMT check, not a full-domain search')
    args = parser.parse_args(argv)
    if args.timeout_ms <= 0:
        parser.error('timeout must be positive')
    root = args.root.resolve()
    cert = Certificate(args.timeout_ms)
    cert.read(Path(__file__))
    cert.guard('input_manifest', lambda: certify_inputs(cert))
    # Hash all evidence, including retained checkpoints, without interpreting
    # source_initial as an experiment or rewriting any producer artifacts.
    files = sorted(p for p in root.rglob('*') if p.is_file()
                   and p != root / 'certification.json') if root.exists() else []
    for path in files:
        try:
            cert.read(path)
        except Exception as exc:
            cert.issue('INCOMPLETE', path, f'cannot snapshot evidence: {exc}')
    directories = {p.name: p for p in root.iterdir() if p.is_dir()
                   and p.name != 'source_initial'} if root.exists() else {}
    for name in sorted(REQUIRED | set(directories)):
        directory = root / name
        print('Certifying ' + name, flush=True)
        cert.guard(name, lambda d=directory: certify_directory(cert, d))
    # Detect concurrent modifications after the initial hash snapshot.
    for name, entry in list(cert.files.items()):
        if entry['sha256'] is None:
            continue
        try:
            require(hashlib.sha256(Path(name).read_bytes()).hexdigest() == entry['sha256'],
                    'file changed during certification')
        except Exception as exc:
            entry['status'] = 'FAIL'
            cert.issue('FAIL', name, str(exc))
    statuses = {i['status'] for i in cert.issues}
    status = next((s for s in ('FAIL', 'INCOMPLETE', 'UNRESOLVED') if s in statuses), 'PASS')
    report = {'status': status, 'recorded_at_utc': datetime.now(timezone.utc).isoformat(),
              'certifier': str(Path(__file__).resolve()),
              'certifier_sha256': cert.files[str(Path(__file__).resolve())]['sha256'],
              'python_version': sys.version, 'z3_version': z3.get_version_string(),
              'timeout_ms': args.timeout_ms, 'root': str(root),
              'files': cert.files, 'checks': cert.directories, 'issues': cert.issues,
              'scope': 'saved evidence consistency and concrete/SMT replay; no distribution inference',
              'limits': ['Capped counts remain lower bounds.',
                         'Witness hashes absent from producer metadata are newly observed hashes only.',
                         'replay reuses the shared predicate and compares all tracks with external enc.']}
    root.mkdir(parents=True, exist_ok=True)
    (root / 'certification.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(f'{status}: {root / "certification.json"}', flush=True)
    return 0 if status == 'PASS' else (1 if status == 'FAIL' else 2)


if __name__ == '__main__':
    sys.exit(main())
