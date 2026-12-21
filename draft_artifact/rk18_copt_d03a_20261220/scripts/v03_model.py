"""Fixed-difference base-key predicate for V-03 counting (ground truth)."""
import os
import runpy
from pathlib import Path

DEFAULT_IMPL = Path(__file__).resolve().parents[1] / 'vendor' / 'enc.py'
IMPL = Path(os.environ.get('SPLIGHT_ENC_PATH', str(DEFAULT_IMPL))).resolve()
_module = runpy.run_path(str(IMPL))
_params = _module['SplightParams'](rounds=22)

DELTA_K = '20000000000000000020008002000000'
NABLA_K = '200000000002000000C0002000000800'

CORE_D = '00200000020000002000000000000002'
CORE_N = '002000A0000008002000000000020002'
MIDDLE_D = '00200000020000000000000000000000'
MIDDLE_N = '00000000000000000000200000020002'
EXT0_U = '00000002'
EXT1_U = '00200000'
EXT20_L = '00080002'
ETA2 = [8, 9, 10, 11, 13, 15]
ETA6 = [2, 4, 8, 12]


def hx(xs):
    return ''.join(f'{v & 0xF:X}' for v in xs)


def xor(a, b):
    return [x ^ y for x, y in zip(a, b)]


def master_words(master_hex):
    """32-nibble hex -> four 8-nibble word lists (a,b,c,d)."""
    v = [int(c, 16) for c in master_hex]
    return [v[0:8], v[8:16], v[16:24], v[24:32]]


def schedule_words(master_hex):
    """Full 22-round key-state trajectory S_i=(a,b,c,d) and round keys."""
    a, b, c, d = master_words(master_hex)
    states, keys = [], []
    for i in range(22):
        states.append([a, b, c, d])
        first = a[:]
        for j in (3, 7):
            first[j] = _params.sbox[first[j]]
        first = first[1:] + first[:1]
        constant = [int(x, 16) for x in f'{i & 31:08X}']
        new = [first[j] ^ b[j] ^ constant[j] for j in range(8)]
        a, b, c, d = new, c, d, a
        keys.append(new)
    return states, keys


def upper_diff(a, b):
    return hx(xor(a, b))


def check(master_hex):
    """Return dict of base/middle predicate results plus detailed diffs."""
    words = master_words(master_hex)
    Kb = hx(xor([int(c,16) for c in master_hex], [int(c,16) for c in DELTA_K]))
    Kc = hx(xor([int(c,16) for c in master_hex], [int(c,16) for c in NABLA_K]))
    Kd = hx(xor([int(c,16) for c in Kb], [int(c,16) for c in NABLA_K]))
    keys = [master_hex, Kb, Kc, Kd]
    traj = [schedule_words(k) for k in keys]
    states = [t[0] for t in traj]
    rkeys = [t[1] for t in traj]
    def sw(u, v, i):
        s_u = states[u][i]
        s_v = states[v][i]
        return hx(xor(s_u[0] + s_u[1] + s_u[2] + s_u[3], s_v[0] + s_v[1] + s_v[2] + s_v[3]))
    def rkw(u, v, i):
        return hx(xor(rkeys[u][i], rkeys[v][i]))
    checks = {}
    # upper: (a,b),(c,d) with Delta
    checks['core_upper_ab'] = sw(0, 1, 2) == CORE_D
    checks['core_upper_cd'] = sw(2, 3, 2) == CORE_D
    checks['ext0_upper_ab'] = rkw(0, 1, 0) == EXT0_U
    checks['ext1_upper_ab'] = rkw(0, 1, 1) == EXT1_U
    checks['ext0_upper_cd'] = rkw(2, 3, 0) == EXT0_U
    checks['ext1_upper_cd'] = rkw(2, 3, 1) == EXT1_U
    # lower: (a,c),(b,d) with Nabla
    checks['core_lower_ac'] = sw(0, 2, 2) == CORE_N
    checks['core_lower_bd'] = sw(1, 3, 2) == CORE_N
    checks['ext20_lower_ac'] = rkw(0, 2, 20) == EXT20_L
    checks['ext20_lower_bd'] = rkw(1, 3, 20) == EXT20_L
    def eta21(u, v):
        d = [int(x, 16) for x in rkw(u, v, 21)]
        return (d[2] in ETA2) and (d[6] in ETA6) and all(d[j] == 0 for j in range(8) if j not in (2, 6))
    checks['ext21_lower_ac'] = eta21(0, 2)
    checks['ext21_lower_bd'] = eta21(1, 3)
    # middle (Delta upper, Nabla lower) at state 10
    checks['middle_upper_ab'] = sw(0, 1, 10) == MIDDLE_D
    checks['middle_upper_cd'] = sw(2, 3, 10) == MIDDLE_D
    checks['middle_lower_ac'] = sw(0, 2, 10) == MIDDLE_N
    checks['middle_lower_bd'] = sw(1, 3, 10) == MIDDLE_N
    return checks, traj, keys


if __name__ == '__main__':
    witness = 'A043F9645102B05409859E33DA128E71'
    checks, traj, keys = check(witness)
    import json
    print(json.dumps({'keys': keys, 'checks': checks}, indent=2))

    def nibbles(hexstr):
        return [int(c, 16) for c in hexstr]

    def hxword(x):
        return hx(x)

    base = nibbles(witness)
    dk = nibbles(DELTA_K)
    nk = nibbles(NABLA_K)
    kb = xor(base, dk)
    kc = xor(base, nk)
    kd = xor(kb, nk)
    tr = [schedule_words(hx(x)) for x in [base, kb, kc, kd]]
    states = [t[0] for t in tr]
    rkeys = [t[1] for t in tr]
    print('\n== state-2 diffs (32 nibbles) ==')
    print('upper (a^b):', hx(xor(states[0][2][0]+states[0][2][1]+states[0][2][2]+states[0][2][3],
                                 states[1][2][0]+states[1][2][1]+states[1][2][2]+states[1][2][3])))
    print('lower (a^c):', hx(xor(states[0][2][0]+states[0][2][1]+states[0][2][2]+states[0][2][3],
                                 states[2][2][0]+states[2][2][1]+states[2][2][2]+states[2][2][3])))
    print('\n== round-key diffs (upper a^b) ==')
    for i in range(22):
        print(i, hx(xor(rkeys[0][i], rkeys[1][i])))
    print('\n== round-key diffs (lower a^c) ==')
    for i in range(22):
        print(i, hx(xor(rkeys[0][i], rkeys[2][i])))
    print('\n== state-10 diffs ==')
    print('upper:', hx(xor(states[0][10][0]+states[0][10][1]+states[0][10][2]+states[0][10][3],
                           states[1][10][0]+states[1][10][1]+states[1][10][2]+states[1][10][3])))
    print('lower:', hx(xor(states[0][10][0]+states[0][10][1]+states[0][10][2]+states[0][10][3],
                           states[2][10][0]+states[2][10][1]+states[2][10][2]+states[2][10][3])))
