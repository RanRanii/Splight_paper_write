"""Enumerate distinct base master keys K in fixed-difference domains by SAT blocking."""
import z3
from v03_model import (DELTA_K, NABLA_K, CORE_D, CORE_N, MIDDLE_D,
                       MIDDLE_N, ETA2, ETA6, _params)
_sbox = _params.sbox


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
    import sys
    from v03_count import main as count_main
    argv = ['--cap' if a == '--max-solutions' else a for a in sys.argv[1:]]
    count_main(argv)


if __name__ == '__main__':
    main()
