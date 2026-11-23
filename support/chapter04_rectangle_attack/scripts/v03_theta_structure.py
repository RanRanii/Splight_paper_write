"""Inspect why theta bit2 is fixed to 0 across the middle domain."""
import z3

from v03_enumerate import build_constraints


def flat(states, u, i):
    su = states[u][i]
    return su[0] + su[1] + su[2] + su[3]


def main():
    solver, base, masters, keys, states = build_constraints(True, return_states=True)
    # Check: is RK_10^(a) equal across all four trajectories? (expected from middle cond)
    for t in range(16):
        s = z3.SolverFor('QF_BV')
        s.set(timeout=10000, random_seed=1)
        s.add(solver.assertions())
        # require theta bit2 = 1
        s.add((keys[0][10][1] & 4) == 4)
        print(f'theta bit2=1 (theta in 4..7,C..F) with value t={t:X}:', s.check(), flush=True)
        if t > 3:
            break


if __name__ == '__main__':
    main()
