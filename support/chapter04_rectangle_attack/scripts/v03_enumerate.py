"""Enumerate distinct base master keys K in fixed-difference domains by SAT blocking."""
import argparse
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import z3
import runpy

ROOT = Path(__file__).resolve().parents[1]
IMPL = Path('E:/Codex_project/Splight_研究辅助/Splight算法绘图/Splight_implement_py/enc.py')
_module = runpy.run_path(str(IMPL))
_params = _module['SplightParams'](rounds=22)
_sbox = _params.sbox

DELTA_K = '20000000000000000020008002000000'
NABLA_K = '200000000002000000C0002000000800'
CORE_D = '00200000020000002000000000000002'
CORE_N = '002000A0000008002000000000020002'
MIDDLE_D = '00200000020000000000000000000000'
MIDDLE_N = '00000000000000000000200000020002'
ETA2 = [8, 9, 10, 11, 13, 15]
ETA6 = [2, 4, 8, 12]


def vec(h):
    return [int(c, 16) for c in h]


def xor(a, b):
    return [x ^ y for x, y in zip(a, b)]


def key_update(solver, state, prefix, i):
    old = state
    first = old[0][:]
    for j in (3, 7):
        result = z3.BitVec(f'{prefix}_{i}_{j}', 4)
        solver.add(z3.Or(*[z3.And(first[j] == v, result == _sbox[v]) for v in range(16)]))
        first[j] = result
    first = first[1:] + first[:1]
    constant = vec(f'{i & 31:08X}')
    new = [z3.BitVec(f'{prefix}_n{i}_{j}', 4) for j in range(8)]
    for j in range(8):
        solver.add(new[j] == first[j] ^ old[1][j] ^ constant[j])
    return [new, old[2], old[3], old[0]], new


def build_constraints(include_middle, return_states=False):
    solver = z3.SolverFor('QF_BV')
    solver.set(random_seed=20261122)
    base = [z3.BitVec(f'k_{j}', 4) for j in range(32)]
    dh = [z3.BitVecVal(v, 4) for v in vec(DELTA_K)]
    nh = [z3.BitVecVal(v, 4) for v in vec(NABLA_K)]
    masters = [base,
               [base[j] ^ dh[j] for j in range(32)],
               [base[j] ^ nh[j] for j in range(32)],
               [base[j] ^ dh[j] ^ nh[j] for j in range(32)]]
    states, keys = [], []
    for u in range(4):
        words = [masters[u][0:8], masters[u][8:16], masters[u][16:24], masters[u][24:32]]
        trajectory, rounds = [words], []
        for i in range(22):
            nxt, rk = key_update(solver, trajectory[-1], f'u{u}', i)
            trajectory.append(nxt)
            rounds.append(rk)
        states.append(trajectory)
        keys.append(rounds)
    def st_flat(u, i):
        w = states[u][i]
        return w[0] + w[1] + w[2] + w[3]
    def pair_eq(u, v, i, diff):
        for a, b, d in zip(st_flat(u, i), st_flat(v, i), vec(diff)):
            solver.add(a ^ b == d)
    def rk_eq(u, v, i, diff):
        for a, b, d in zip(keys[u][i], keys[v][i], vec(diff)):
            solver.add(a ^ b == d)
    pair_eq(0, 1, 2, CORE_D); pair_eq(2, 3, 2, CORE_D)
    pair_eq(0, 2, 2, CORE_N); pair_eq(1, 3, 2, CORE_N)
    rk_eq(0, 1, 0, '00000002'); rk_eq(0, 1, 1, '00200000')
    rk_eq(2, 3, 0, '00000002'); rk_eq(2, 3, 1, '00200000')
    rk_eq(0, 2, 20, '00080002'); rk_eq(1, 3, 20, '00080002')
    for u, v in [(0, 2), (1, 3)]:
        for j in range(8):
            d = keys[u][21][j] ^ keys[v][21][j]
            if j == 2:
                solver.add(z3.Or(*[d == e for e in ETA2]))
            elif j == 6:
                solver.add(z3.Or(*[d == e for e in ETA6]))
            else:
                solver.add(d == 0)
    if include_middle:
        pair_eq(0, 1, 10, MIDDLE_D); pair_eq(2, 3, 10, MIDDLE_D)
        pair_eq(0, 2, 10, MIDDLE_N); pair_eq(1, 3, 10, MIDDLE_N)
    return (solver, base, masters, keys, states) if return_states else (solver, base, masters, keys)


def concrete_keys(master_hex):
    """Pure-python round keys for four derived masters."""
    from v03_model import schedule_words
    b = [int(c, 16) for c in master_hex]
    kb = hx(xor(b, vec(DELTA_K)))
    kc = hx(xor(b, vec(NABLA_K)))
    kd = hx(xor([int(c, 16) for c in kb], vec(NABLA_K)))
    return [schedule_words(k)[1] for k in [master_hex, kb, kc, kd]]


def hx(xs):
    return ''.join(f'{v & 0xF:X}' for v in xs)


def project_joint(keys):
    """76-bit projection per trajectory per RK-03; return tuple of hex strings."""
    I = {0: [0,2,3,4,6,7], 1: [2,6], 20: [0,2,3,7], 21: [0,1,2,3,4,6,7]}
    proj = []
    for u in range(4):
        parts = []
        for i in [0, 1, 20, 21]:
            rk = keys[u][i]
            parts.append(hx([rk[j] for j in I[i]]))
        proj.append('|'.join(parts))
    return proj


def project_f(keys):
    """Ciphertext-side projection: round 20 and 21 positions."""
    I20 = [0, 2, 3, 7]
    I21 = [0, 1, 2, 3, 4, 6, 7]
    proj = []
    for u in range(4):
        parts = [hx([keys[u][20][j] for j in I20]), hx([keys[u][21][j] for j in I21])]
        proj.append('|'.join(parts))
    return proj


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--middle', action='store_true')
    parser.add_argument('--max-solutions', type=int, default=0)
    parser.add_argument('--timeout-ms', type=int, default=20000)
    args = parser.parse_args()
    solver, base, masters, keys = build_constraints(args.middle)
    found = []
    start = time.perf_counter()
    while True:
        solver.set(timeout=args.timeout_ms)
        res = solver.check()
        if res == z3.unsat:
            break
        if res == z3.unknown:
            print(json.dumps({'status': 'unknown', 'count': len(found)}), flush=True)
            break
        model = solver.model()
        k = ''.join(f'{model.eval(v, model_completion=True).as_long():X}' for v in base)
        found.append(k)
        print(f'[{len(found)}] {k}', flush=True)
        solver.add(z3.Or(*[base[j] != (int(k[j], 16)) for j in range(32)]))
        if args.max_solutions and len(found) >= args.max_solutions:
            break
    elapsed = time.perf_counter() - start
    report = {
        'study_date': '2026-11-23', 'profile': 'with_middle' if args.middle else 'baseline',
        'recorded_at_utc': datetime.now(timezone.utc).isoformat(),
        'result': 'sat' if found else ('unsat' if not found else 'unknown'),
        'base_key_count': len(found), 'elapsed_seconds': elapsed,
        'max_solutions_limit': args.max_solutions,
        'theta_distribution': {},
        'joint_projection_count': None,
        'ciphertext_projection_count': None,
    }
    theta_count = {}
    joint_set = set()
    f_set = set()
    for k in found:
        ck = concrete_keys(k)
        # verify full 22-round keys match enc.py
        enc = _module['key_schedule'](k, _params)
        if ck[0] != enc:
            report.setdefault('replay_mismatch', []).append(k)
        theta = ck[0][10][1]
        theta_count[theta] = theta_count.get(theta, 0) + 1
        joint_set.add(tuple(project_joint(ck)))
        f_set.add(tuple(project_f(ck)))
    report['theta_distribution'] = {str(t): c for t, c in sorted(theta_count.items())}
    report['joint_projection_count'] = len(joint_set)
    report['ciphertext_projection_count'] = len(f_set)
    report['replay_checked'] = len(found)
    outdir = ROOT/'artifacts'/'rk'/'v03_20261123'
    outdir.mkdir(parents=True, exist_ok=True)
    name = ('with_middle' if args.middle else 'baseline') + '.json'
    (outdir/name).write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2), flush=True)


if __name__ == '__main__':
    main()
