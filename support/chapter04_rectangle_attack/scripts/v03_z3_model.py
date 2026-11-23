"""Fixed-difference Z3 model for V-03; base key K is the only free input."""
import argparse
import runpy
from pathlib import Path

import z3

IMPL = Path('E:/Codex_project/Splight_研究辅助/Splight算法绘图/Splight_implement_py/enc.py')
_module = runpy.run_path(str(IMPL))
_sbox = _module['SplightParams']().sbox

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
    """Return (new_state_4x8, round_key_8). state is list of 4x8-bit vectors."""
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


def build(include_middle):
    solver = z3.SolverFor('QF_BV')
    solver.set(timeout=20000, random_seed=20261122)
    base = [z3.BitVec(f'k_{j}', 4) for j in range(32)]
    base_hex = [z3.BitVecVal(v, 4) for v in vec(DELTA_K)]
    base_nab = [z3.BitVecVal(v, 4) for v in vec(NABLA_K)]
    masters = [
        base,
        [base[j] ^ base_hex[j] for j in range(32)],
        [base[j] ^ base_nab[j] for j in range(32)],
        [base[j] ^ base_hex[j] ^ base_nab[j] for j in range(32)],
    ]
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
    # core entry
    pair_eq(0, 1, 2, CORE_D)
    pair_eq(2, 3, 2, CORE_D)
    pair_eq(0, 2, 2, CORE_N)
    pair_eq(1, 3, 2, CORE_N)
    # extensions
    rk_eq(0, 1, 0, '00000002')
    rk_eq(0, 1, 1, '00200000')
    rk_eq(2, 3, 0, '00000002')
    rk_eq(2, 3, 1, '00200000')
    rk_eq(0, 2, 20, '00080002')
    rk_eq(1, 3, 20, '00080002')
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
        pair_eq(0, 1, 10, MIDDLE_D)
        pair_eq(2, 3, 10, MIDDLE_D)
        pair_eq(0, 2, 10, MIDDLE_N)
        pair_eq(1, 3, 10, MIDDLE_N)
    return solver, base, masters, keys


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--middle', action='store_true')
    args = parser.parse_args()
    solver, base, masters, keys = build(args.middle)
    print('middle=', args.middle)
    res = solver.check()
    print('result=', res)
    if res == z3.sat:
        model = solver.model()
        k = ''.join(f'{model.eval(v, model_completion=True).as_long():X}' for v in base)
        print('base_key=', k)
        # theta
        theta = model.eval(keys[0][10][1], model_completion=True).as_long()
        print('theta=', theta)
        # free nibbles: try flipping each base nibble
        free, fixed = [], []
        for j in range(32):
            s2 = z3.SolverFor('QF_BV')
            s2.set(timeout=5000, random_seed=1)
            s2.add(solver.assertions())
            s2.add(base[j] == ((base[j] + 1) & 0xF))
            r2 = s2.check()
            if r2 == z3.sat:
                free.append(j)
            else:
                fixed.append(j)
        print('free_nibbles=', free)
        print('fixed_nibbles=', fixed)
