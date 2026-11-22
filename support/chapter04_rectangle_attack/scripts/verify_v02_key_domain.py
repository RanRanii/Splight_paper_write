"""Bounded SMT feasibility for Chapter 4 key conditions; not an attack."""
import argparse
import hashlib
import json
import platform
import runpy
import time
from datetime import datetime, timezone
from pathlib import Path

import z3

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_IMPL = Path('E:/Codex_project/Splight_研究辅助/Splight算法绘图/Splight_implement_py/enc.py')
CORE_D = '00200000020000002000000000000002'
CORE_N = '002000A0000008002000000000020002'
MIDDLE_D = '00200000020000000000000000000000'
MIDDLE_N = '00000000000000000000200000020002'
ETA2, ETA6 = [8, 9, 10, 11, 13, 15], [2, 4, 8, 12]


def vec(value):
    return [int(c, 16) for c in value]


def hx(values):
    return ''.join(f'{v:X}' for v in values)


def xor(a, b):
    return [x ^ y for x, y in zip(a, b)]


def concrete_schedule(master, sbox):
    states, keys = [vec(master)], []
    for i in range(22):
        state = states[-1]
        first = state[:8].copy()
        for j in [3, 7]:
            first[j] = sbox[first[j]]
        first = first[1:] + first[:1]
        constant = vec(f'{i & 31:08X}')
        new = xor(xor(first, state[8:16]), constant)
        states.append(new + state[16:24] + state[24:32] + state[:8])
        keys.append(new)
    return states, keys


def add_pair_difference(solver, values, difference):
    for a, b in values:
        for x, y, d in zip(a, b, vec(difference)):
            solver.add(x ^ y == d)


def build(sbox, timeout_ms, include_middle):
    solver = z3.SolverFor('QF_BV')
    solver.set(timeout=timeout_ms, random_seed=20261122)
    masters = [[z3.BitVec(f'k_{u}_{j}', 4) for j in range(32)] for u in range(4)]
    states, keys = [], []
    for u in range(4):
        trajectory, rounds = [masters[u]], []
        for i in range(22):
            old = trajectory[-1]
            first = old[:8].copy()
            for j in [3, 7]:
                result = z3.BitVec(f's_{u}_{i}_{j}', 4)
                solver.add(z3.Or(*[z3.And(first[j] == v, result == sbox[v])
                                   for v in range(16)]))
                first[j] = result
            first = first[1:] + first[:1]
            constant = vec(f'{i & 31:08X}')
            new = [z3.BitVec(f'q_{u}_{i}_{j}', 4) for j in range(8)]
            for j in range(8):
                solver.add(new[j] == first[j] ^ old[8+j] ^ constant[j])
            trajectory.append(new + old[16:24] + old[24:32] + old[:8])
            rounds.append(new)
        states.append(trajectory)
        keys.append(rounds)
    for j in range(32):
        solver.add(masters[0][j] ^ masters[1][j] ^ masters[2][j] ^ masters[3][j] == 0)
    upper, lower = [(0, 1), (2, 3)], [(0, 2), (1, 3)]
    add_pair_difference(solver, [(states[a][2], states[b][2]) for a,b in upper], CORE_D)
    add_pair_difference(solver, [(states[a][2], states[b][2]) for a,b in lower], CORE_N)
    for i, diff in [(0, '00000002'), (1, '00200000')]:
        add_pair_difference(solver, [(keys[a][i], keys[b][i]) for a,b in upper], diff)
    add_pair_difference(solver, [(keys[a][20], keys[b][20]) for a,b in lower], '00080002')
    for a, b in lower:
        for j in range(8):
            d = keys[a][21][j] ^ keys[b][21][j]
            solver.add(z3.Or(*[d == v for v in (ETA2 if j==2 else ETA6 if j==6 else [0])]))
    if include_middle:
        add_pair_difference(solver, [(states[a][10], states[b][10]) for a,b in upper], MIDDLE_D)
        add_pair_difference(solver, [(states[a][10], states[b][10]) for a,b in lower], MIDDLE_N)
    return solver, masters


def replay(master_hex, module, include_middle):
    params = module['SplightParams'](rounds=22)
    trails = [concrete_schedule(k, params.sbox) for k in master_hex]
    checks = {}
    for u, master in enumerate(master_hex):
        checks[f'independent_roundkeys_{u}'] = trails[u][1] == module['key_schedule'](master, params)
    checks['master_affine'] = xor(xor(vec(master_hex[0]), vec(master_hex[1])),
                                  xor(vec(master_hex[2]), vec(master_hex[3]))) == [0]*32
    observed = {}
    for name, pairs, core in [('upper', [(0,1),(2,3)], CORE_D),
                              ('lower', [(0,2),(1,3)], CORE_N)]:
        for a,b in pairs:
            label = f'{name}_{a}{b}'
            states_diff = [hx(xor(x,y)) for x,y in zip(trails[a][0],trails[b][0])]
            keys_diff = [hx(xor(x,y)) for x,y in zip(trails[a][1],trails[b][1])]
            observed[label] = {'state_differences': states_diff, 'roundkey_differences': keys_diff}
            checks[label+'_core_entry'] = states_diff[2] == core
            if name == 'upper':
                checks[label+'_extension_0'] = keys_diff[0] == '00000002'
                checks[label+'_extension_1'] = keys_diff[1] == '00200000'
            else:
                checks[label+'_extension_20'] = keys_diff[20] == '00080002'
                d21 = vec(keys_diff[21])
                checks[label+'_extension_21'] = all(d21[j] in (ETA2 if j==2 else ETA6 if j==6 else [0])
                                                          for j in range(8))
            if include_middle:
                checks[label+'_middle_entry'] = states_diff[10] == (MIDDLE_D if name=='upper' else MIDDLE_N)
                checks[label+'_middle_RK10'] = keys_diff[10] == '00000000'
                checks[label+'_middle_RK11'] = keys_diff[11] == ('00000000' if name=='upper' else '00002000')
    return {'result': 'PASS' if all(checks.values()) else 'FAIL', 'checks': checks,
            'observed': observed,
            'roundkeys': [list(map(hx, t[1])) for t in trails],
            'theta_at_full_round_10': f'{trails[0][1][10][1]:X}'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', choices=['baseline', 'with_middle'], required=True)
    parser.add_argument('--timeout-ms', type=int, default=20000)
    parser.add_argument('--implementation', type=Path, default=DEFAULT_IMPL)
    args = parser.parse_args()
    module = runpy.run_path(str(args.implementation))
    include_middle = args.profile == 'with_middle'
    solver, masters = build(module['SplightParams']().sbox, args.timeout_ms, include_middle)
    output = ROOT/'artifacts'/'rk'/'v02_20261122'/f'{args.profile}_{args.timeout_ms}ms'
    output.mkdir(parents=True, exist_ok=True)
    (output/'constraints.smt2').write_text(solver.to_smt2(), encoding='utf-8')
    start = time.perf_counter()
    result = solver.check()
    elapsed = time.perf_counter()-start
    report = {'study_date': '2026-11-22', 'profile': args.profile,
              'recorded_at_utc': datetime.now(timezone.utc).isoformat(),
              'result': str(result), 'solve_seconds': elapsed,
              'timeout_ms': args.timeout_ms, 'random_seed': 20261122,
              'z3_version': z3.get_version_string(), 'python': platform.python_version(),
              'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'implementation_sha256': hashlib.sha256(args.implementation.read_bytes()).hexdigest(),
              'smt2_sha256': hashlib.sha256((output/'constraints.smt2').read_bytes()).hexdigest(),
              'scope': 'key-schedule conditions only; no data-path or probability proof',
              'fixed_differences_policy': 'existential candidate discovery, not author adoption'}
    if result == z3.sat:
        model = solver.model()
        master_hex = [hx([model.eval(v, model_completion=True).as_long() for v in track]) for track in masters]
        report['master_keys_abcd'] = master_hex
        report['fixed_delta_K'] = hx(xor(vec(master_hex[0]), vec(master_hex[1])))
        report['fixed_nabla_K'] = hx(xor(vec(master_hex[0]), vec(master_hex[2])))
        report['replay'] = replay(master_hex, module, include_middle)
    elif result == z3.unknown:
        report['reason_unknown'] = solver.reason_unknown()
    report['solver_statistics'] = str(solver.statistics())
    (output/'result.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps({'profile': args.profile, 'result': str(result), 'seconds': elapsed,
                      'replay': report.get('replay', {}).get('result')}, ensure_ascii=True))
    if result == z3.sat and report['replay']['result'] != 'PASS':
        raise SystemExit('Replay failed')


if __name__ == '__main__':
    main()
