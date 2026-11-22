"""Reload exported constraints, pin each stored witness, and replay all keys."""
import argparse
import hashlib
import json
import runpy
from datetime import datetime, timezone
from pathlib import Path

import z3
from verify_v02_key_domain import DEFAULT_IMPL, ROOT, hx, replay, vec, xor


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--implementation', type=Path, default=DEFAULT_IMPL)
    args = parser.parse_args()
    module = runpy.run_path(str(args.implementation))
    reports = []
    for profile in ['baseline', 'with_middle']:
        directory = ROOT/'artifacts'/'rk'/'v02_20261122'/f'{profile}_20000ms'
        source = directory/'result.json'
        data = json.loads(source.read_text(encoding='utf-8'))
        masters = data['master_keys_abcd']
        solver = z3.SolverFor('QF_BV')
        solver.set(timeout=20000, random_seed=20261122)
        # Python reads Unicode Windows paths; Z3 receives the SMT text directly.
        solver.add(z3.parse_smt2_string((directory/'constraints.smt2').read_text(encoding='utf-8')))
        for u, master in enumerate(masters):
            for j, value in enumerate(vec(master)):
                solver.add(z3.BitVec(f'k_{u}_{j}', 4) == value)
        result = solver.check()
        checks = {
            'exported_constraints_with_fixed_four_keys_sat': result == z3.sat,
            'delta_key_matches_both_edges': all(hx(xor(vec(masters[a]), vec(masters[b]))) == data['fixed_delta_K'] for a,b in [(0,1),(2,3)]),
            'nabla_key_matches_both_edges': all(hx(xor(vec(masters[a]), vec(masters[b]))) == data['fixed_nabla_K'] for a,b in [(0,2),(1,3)]),
            'smt2_hash_matches': sha(directory/'constraints.smt2') == data['smt2_sha256'],
            'implementation_hash_matches': sha(args.implementation) == data['implementation_sha256'],
            'source_script_hash_matches': sha(Path(__file__).with_name('verify_v02_key_domain.py')) == data['script_sha256'],
            'fresh_replay_pass': replay(masters, module, profile == 'with_middle')['result'] == 'PASS',
        }
        reports.append({'profile': profile, 'source_result_sha256': sha(source),
                        'checks': checks, 'result': 'PASS' if all(checks.values()) else 'FAIL'})
    output = {'recorded_at_utc': datetime.now(timezone.utc).isoformat(),
              'script_sha256': sha(Path(__file__)), 'profiles': reports,
              'result': 'PASS' if all(r['result'] == 'PASS' for r in reports) else 'FAIL'}
    target = ROOT/'artifacts'/'rk'/'v02_20261122'/'certification.json'
    target.write_text(json.dumps(output, indent=2), encoding='utf-8')
    print(json.dumps(output, indent=2))
    assert output['result'] == 'PASS'


if __name__ == '__main__':
    main()
