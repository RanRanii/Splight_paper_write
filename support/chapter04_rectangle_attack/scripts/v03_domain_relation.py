"""Check whether the base domain strictly contains the middle domain."""
import json
from pathlib import Path

import z3

from v03_enumerate import build_constraints, vec, MIDDLE_D, MIDDLE_N

ROOT = Path(__file__).resolve().parents[1]


def flat(states, u, i):
    su = states[u][i]
    return su[0] + su[1] + su[2] + su[3]


def main():
    solver, base, masters, keys, states = build_constraints(False, return_states=True)
    target_diffs = [
        (0, 1, MIDDLE_D), (2, 3, MIDDLE_D),
        (0, 2, MIDDLE_N), (1, 3, MIDDLE_N),
    ]
    ors = []
    for u, v, diff in target_diffs:
        a = flat(states, u, 10)
        b = flat(states, v, 10)
        disj = []
        for j, dv in enumerate(vec(diff)):
            disj.append(a[j] ^ b[j] != dv)
        ors.append(z3.Or(*disj))
    solver.add(z3.Or(*ors))
    solver.set(timeout=20000)
    res = solver.check()
    print('base_domain_has_key_outside_middle:', res)
    if res == z3.sat:
        model = solver.model()
        k = ''.join(f'{model.eval(v, model_completion=True).as_long():X}' for v in base)
        print('outside_key=', k)


if __name__ == '__main__':
    main()
