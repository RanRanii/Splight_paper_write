"""Read-only deterministic local checks; stdout JSON, no full attack claim."""
import hashlib
import itertools
import json
import random
import runpy
from pathlib import Path

SOURCE = Path('E:/Codex_project/Splight_研究辅助/Splight算法绘图/Splight_implement_py/enc.py')
SEED = 20261023
rng = random.Random(SEED)
mod = runpy.run_path(str(SOURCE))
par = mod['SplightParams'](rounds=14)
S = par.sbox
SI = [S.index(i) for i in range(16)]
mix = lambda v: mod['linear_layer_fast'](v, par)
xor = lambda a, b: [u ^ v for u, v in zip(a, b)]
rol = lambda v: v[2:] + v[:2]
ror = lambda v: v[-2:] + v[:-2]
hx = lambda v: ''.join(format(x, 'X') for x in v)
vec = lambda: [rng.randrange(16) for _ in range(8)]
alpha = [int(x, 16) for x in '2000000022020200']
delta = [int(x, 16) for x in '0020020000002000']


def forward(x, k):
    return rol(xor(mod['round_function'](x[:8], k, par), x[8:])) + x[:8]


def backward(x, k):
    return x[8:] + xor(mod['round_function'](x[8:], k, par), ror(x[:8]))


def fixed_mask_ok(d, mask):
    """Check only fixed symbols; '*' is deliberately ignored."""
    return all(c == '*' or int(c, 16) == x for x, c in zip(d, mask))


def mask_ok(d, mask):
    """Check the full truncated-difference mask: '*' means NONZERO."""
    return all((x != 0) if c == '*' else (int(c, 16) == x)
               for x, c in zip(d, mask))


def trace_rounds(x, round_keys):
    """Trace states and intermediate Y/L/A/Z values using the current enc.py."""
    states = [x[:]]
    parts = []
    for rk in round_keys:
        state = states[-1]
        left, right = state[:8], state[8:]
        y = [S[v] for v in left]
        l = mix(y)
        a = xor(l, rk)
        z = [S[v] for v in a]
        next_state = forward(state, rk)
        assert next_state == rol(xor(z, right)) + left
        parts.append({'Xl': left, 'Xr': right, 'Y': y, 'L': l, 'A': a, 'Z': z})
        states.append(next_state)
    return states, parts


def formula_check(states_a, parts_a, states_b, parts_b, r):
    """Compare actual ΔZ_r against SHI^{-2}(ΔXl_{r+1}) XOR ΔXr_r."""
    actual = xor(parts_a[r]['Z'], parts_b[r]['Z'])
    target = xor(ror(xor(states_a[r + 1][:8], states_b[r + 1][:8])),
                 xor(states_a[r][8:], states_b[r][8:]))
    assert actual == target, {'round': r, 'actual': hx(actual), 'target': hx(target)}


def front_mask_status(states_a, parts_a, states_b, parts_b):
    items = [
        ('Xl0', xor(states_a[0][:8], states_b[0][:8]), '****00*0'),
        ('Xr0', xor(states_a[0][8:], states_b[0][8:]), '*****2**'),
        ('Y0', xor(parts_a[0]['Y'], parts_b[0]['Y']), '****00*0'),
        ('L0', xor(parts_a[0]['L'], parts_b[0]['L']), '*****0**'),
        ('A0', xor(parts_a[0]['A'], parts_b[0]['A']), '*****0**'),
        ('Z0', xor(parts_a[0]['Z'], parts_b[0]['Z']), '*****0**'),
        ('Xl1', xor(states_a[1][:8], states_b[1][:8]), '22020200'),
        ('Xr1', xor(states_a[1][8:], states_b[1][8:]), '****00*0'),
        ('Y1', xor(parts_a[1]['Y'], parts_b[1]['Y']), '**0*0*00'),
        ('L1', xor(parts_a[1]['L'], parts_b[1]['L']), '****00*0'),
        ('A1', xor(parts_a[1]['A'], parts_b[1]['A']), '****00*0'),
        ('Z1', xor(parts_a[1]['Z'], parts_b[1]['Z']), '****00*0'),
        ('Xl2', xor(states_a[2][:8], states_b[2][:8]), '20000000'),
        ('Xr2', xor(states_a[2][8:], states_b[2][8:]), '22020200'),
    ]
    return {name: {'diff': hx(d), 'fixed_ok': fixed_mask_ok(d, m),
                   'full_ok': mask_ok(d, m), 'mask': m}
            for name, d, m in items}


def back_mask_status(states_a, parts_a, states_b, parts_b):
    items = [
        ('Xl12', xor(states_a[0][:8], states_b[0][:8]), '00200200'),
        ('Xr12', xor(states_a[0][8:], states_b[0][8:]), '00002000'),
        ('Y12', xor(parts_a[0]['Y'], parts_b[0]['Y']), '00*00*00'),
        ('L12', xor(parts_a[0]['L'], parts_b[0]['L']), '*0**00*0'),
        ('A12', xor(parts_a[0]['A'], parts_b[0]['A']), '*0**00*0'),
        ('Z12', xor(parts_a[0]['Z'], parts_b[0]['Z']), '*0**00*0'),
        ('Xl13', xor(states_a[1][:8], states_b[1][:8]), '**20*0*0'),
        ('Xr13', xor(states_a[1][8:], states_b[1][8:]), '00200200'),
        ('Y13', xor(parts_a[1]['Y'], parts_b[1]['Y']), '***0*0*0'),
        ('L13', xor(parts_a[1]['L'], parts_b[1]['L']), '********'),
        ('A13', xor(parts_a[1]['A'], parts_b[1]['A']), '********'),
        ('Z13', xor(parts_a[1]['Z'], parts_b[1]['Z']), '********'),
        ('Xl14', xor(states_a[2][:8], states_b[2][:8]), '********'),
        ('Xr14', xor(states_a[2][8:], states_b[2][8:]), '**20*0*0'),
    ]
    return {name: {'diff': hx(d), 'fixed_ok': fixed_mask_ok(d, m),
                   'full_ok': mask_ok(d, m), 'mask': m}
            for name, d, m in items}


def keymask(a, ap, b):
    return sum(1 << k for k in range(16) if S[a ^ k] ^ S[ap ^ k] == b)


def pair_masks(x, y, side):
    if side == 'front':
        ax, ay = mix([S[v] for v in x[:8]]), mix([S[v] for v in y[:8]])
        target = xor(ror(alpha[8:]), xor(x[8:], y[8:]))
    else:
        ax, ay = mix([S[v] for v in x[8:]]), mix([S[v] for v in y[8:]])
        target = xor(delta[:8], ror(xor(x[:8], y[:8])))
    return [keymask(a, b, c) for a, b, c in zip(ax, ay, target)]


def synthetic_pair(side):
    mask = '****00*0*****2**' if side == 'front' else '**********20*0*0'
    x = vec() + vec()
    # In these truncated-difference masks, '*' means a NONZERO nibble difference.
    d = [rng.randrange(1, 16) if c == '*' else int(c, 16) for c in mask]
    return x, xor(x, d)


def exhaustive_local():
    ddt = [[sum(S[x] ^ S[x ^ a] == b for x in range(16)) for b in range(16)] for a in range(16)]
    tests = 0
    for a, ap, b in itertools.product(range(16), repeat=3):
        assert keymask(a, ap, b).bit_count() == ddt[a ^ ap][b]
        tests += 1
    return {'equations_checked': tests, 'nonzero_input_ddt_values': sorted({v for row in ddt[1:] for v in row}),
            'lookup_entries': 16 ** 3, 'lookup_bytes_uint16': 2 * 16 ** 3}


def projected_check(x, y, k_outer, k_inner, side):
    """Exact local check including '*' => nonzero activity requirements."""
    if side == 'front':
        u, v = forward(x, k_outer), forward(y, k_outer)
        if xor(u[:8], v[:8]) != alpha[8:]:
            return False
        ax, ay = mix([S[t] for t in u[:8]]), mix([S[t] for t in v[:8]])
        target = xor(ror(alpha[:8]), xor(u[8:], v[8:]))
        active = {0, 1, 2, 3, 6}
    else:
        u, v = backward(x, k_outer), backward(y, k_outer)
        if xor(u[8:], v[8:]) != delta[:8]:
            return False
        ax, ay = mix([S[t] for t in u[8:]]), mix([S[t] for t in v[8:]])
        target = xor(delta[8:], ror(xor(u[:8], v[:8])))
        active = {0, 2, 3, 6}
    for j in range(8):
        a = ax[j] ^ ay[j]
        b = target[j]
        if j in active:
            if a == 0 or b == 0:
                return False
            if S[ax[j] ^ k_inner[j]] ^ S[ay[j] ^ k_inner[j]] != b:
                return False
        elif a != 0 or b != 0:
            return False
    return True

def positive_checks(n):
    witness = None
    front_altered_endpoint_changes = 0
    back_altered_endpoint_changes = 0
    front_same_endpoint_mask_rejections = 0
    back_same_endpoint_mask_rejections = 0
    front_fixed_pass = front_full_pass = front_projected_pass = 0
    back_fixed_pass = back_full_pass = back_projected_pass = 0
    front_key_retained = back_key_retained = 0
    formula_checks = 0

    for _ in range(n):
        master = hx(vec() + vec() + vec() + vec())
        keys = mod['key_schedule'](master, par)
        constant = lambda r: mod['round_constant_nibbles'](r, par)
        core = lambda q: mod['key_core'](q, par)
        u0 = xor(xor(keys[3], core(keys[2])), constant(3))
        v0 = xor(xor(keys[0], core(u0)), constant(0))
        w0 = xor(xor(keys[1], core(keys[0])), constant(1))
        t0 = xor(xor(keys[2], core(keys[1])), constant(2))
        assert hx(u0 + v0 + w0 + t0) == master
        assert keys[13][7] == keys[12][0] ^ SI[keys[13][3] ^ keys[0][4] ^ keys[1][3]] ^ 13

        # Front: sample X2 with exact ΔX2=alpha, then invert rounds 1 and 0.
        z = vec() + vec()
        zp = xor(z, alpha)
        p = backward(backward(z, keys[1]), keys[0])
        pp = backward(backward(zp, keys[1]), keys[0])
        states, parts = trace_rounds(p, keys[:2])
        states_p, parts_p = trace_rounds(pp, keys[:2])
        assert states[2] == z and states_p[2] == zp
        assert xor(states[2], states_p[2]) == alpha
        front_status = front_mask_status(states, parts, states_p, parts_p)
        assert all(v['fixed_ok'] for v in front_status.values())
        front_fixed_pass += 1
        front_full_ok = all(v['full_ok'] for v in front_status.values())
        front_full_pass += int(front_full_ok)
        formula_check(states, parts, states_p, parts_p, 0)
        formula_check(states, parts, states_p, parts_p, 1)
        formula_checks += 2

        # The true round key satisfies the exact local equations even if the
        # pair fails the separate truncated-path activity mask.
        assert all(m & (1 << k) for m, k in zip(pair_masks(p, pp, 'front'), keys[0]))
        front_key_retained += 1
        inner1_mask_ok = all(front_status[name]['full_ok'] for name in ('Y1', 'L1', 'A1', 'Z1'))
        front_projected = projected_check(p, pp, keys[0], keys[1], 'front')
        assert front_projected == inner1_mask_ok
        front_projected_pass += int(front_projected)
        assert forward(forward(p, keys[0]), keys[1]) == z

        altered = keys[0].copy()
        altered[5] ^= 1
        da = xor(forward(forward(p, altered), keys[1]),
                 forward(forward(pp, altered), keys[1]))
        altered_projected = projected_check(p, pp, altered, keys[1], 'front')
        if da != alpha:
            front_altered_endpoint_changes += 1
            assert not altered_projected
            if witness is None:
                witness = {'master_key': master, 'P': hx(p), 'P_prime': hx(pp),
                           'K0': hx(keys[0]), 'K0_altered': hx(altered), 'K1': hx(keys[1]),
                           'original_delta_X2': hx(alpha), 'altered_delta_X2': hx(da),
                           'scope': 'free round-key dependency witness, not two master-key collision'}
        elif not altered_projected:
            front_same_endpoint_mask_rejections += 1
        if altered_projected:
            assert da == alpha

        # Back: sample X12 with exact ΔX12=delta, then encrypt rounds 12 and 13.
        w = vec() + vec()
        wp = xor(w, delta)
        states_b, parts_b = trace_rounds(w, keys[12:14])
        states_bp, parts_bp = trace_rounds(wp, keys[12:14])
        assert states_b[0] == w and states_bp[0] == wp
        assert xor(states_b[0], states_bp[0]) == delta
        c, cp = states_b[2], states_bp[2]
        back_status = back_mask_status(states_b, parts_b, states_bp, parts_bp)
        assert all(v['fixed_ok'] for v in back_status.values())
        back_fixed_pass += 1
        back_full_ok = all(v['full_ok'] for v in back_status.values())
        back_full_pass += int(back_full_ok)
        formula_check(states_b, parts_b, states_bp, parts_bp, 0)
        formula_check(states_b, parts_b, states_bp, parts_bp, 1)
        formula_checks += 2

        assert all(m & (1 << k) for m, k in zip(pair_masks(c, cp, 'back'), keys[13]))
        back_key_retained += 1
        inner12_mask_ok = all(back_status[name]['full_ok'] for name in ('Y12', 'L12', 'A12', 'Z12'))
        back_projected = projected_check(c, cp, keys[13], keys[12], 'back')
        assert back_projected == inner12_mask_ok
        back_projected_pass += int(back_projected)
        assert backward(backward(c, keys[13]), keys[12]) == w

        changed = keys[13].copy()
        changed[rng.randrange(8)] ^= rng.randrange(1, 16)
        altered_w = backward(backward(c, changed), keys[12])
        altered_wp = backward(backward(cp, changed), keys[12])
        altered_delta = xor(altered_w, altered_wp)
        altered_back_projected = projected_check(c, cp, changed, keys[12], 'back')
        if altered_delta != delta:
            back_altered_endpoint_changes += 1
            assert not altered_back_projected
        elif not altered_back_projected:
            back_same_endpoint_mask_rejections += 1
        if altered_back_projected:
            assert altered_delta == delta

    return {
        'boundary_samples_each_side': n,
        'fixed_symbols_passed_front': front_fixed_pass,
        'fixed_symbols_passed_back': back_fixed_pass,
        'front_full_activity_mask_passes': front_full_pass,
        'front_full_activity_mask_rejected': n - front_full_pass,
        'back_full_activity_mask_passes': back_full_pass,
        'back_full_activity_mask_rejected': n - back_full_pass,
        'front_round1_projected_check_passes': front_projected_pass,
        'back_round12_projected_check_passes': back_projected_pass,
        'true_local_key_retained_front': front_key_retained,
        'true_local_key_retained_back': back_key_retained,
        'boundary_formula_checks': formula_checks,
        'front_K0_5_altered_endpoint_changes': front_altered_endpoint_changes,
        'back_outer_key_altered_endpoint_changes': back_altered_endpoint_changes,
        'altered_key_endpoint_changes_combined': front_altered_endpoint_changes + back_altered_endpoint_changes,
        'front_same_endpoint_but_activity_rejections': front_same_endpoint_mask_rejections,
        'back_same_endpoint_but_activity_rejections': back_same_endpoint_mask_rejections,
        'dependency_witness': witness,
        'warning': 'boundary samples are conditioned on the central difference, not a full Rectangle quartet or attack-probability sample'
    }

def synthetic_checks(n, side):
    # Two independent mask-conditioned pairs, not linked through encryption.
    feasible = [0] * 8
    joint_nonempty = [0] * 8
    pair_sizes = [0] * 8
    joint_sizes = [0] * 8
    product_sums = [0] * 256
    for _ in range(n):
        p, pp = synthetic_pair(side)
        q, qp = synthetic_pair(side)
        first, second = pair_masks(p, pp, side), pair_masks(q, qp, side)
        sizes = [(a & b).bit_count() for a, b in zip(first, second)]
        for j in range(8):
            feasible[j] += first[j] != 0
            joint_nonempty[j] += sizes[j] != 0
            pair_sizes[j] += first[j].bit_count()
            joint_sizes[j] += sizes[j]
        products = [1] * 256
        for subset in range(1, 256):
            bit = subset & -subset
            products[subset] = products[subset ^ bit] * sizes[bit.bit_length() - 1]
        for subset, count in enumerate(products):
            product_sums[subset] += count
    # Exact DP optimum for THIS finite sample and unit-cost enumeration model.
    # Not a global optimum, and no precomputation/key-schedule/recovery cost.
    costs, orders = [0] + [float('inf')] * 255, [[] for _ in range(256)]
    for subset in range(1, 256):
        for j in range(8):
            if subset & (1 << j):
                prev = subset ^ (1 << j)
                cost = costs[prev] + product_sums[subset]
                if cost < costs[subset]:
                    costs[subset], orders[subset] = cost, orders[prev] + [j]
    return {'model': 'independent synthetic masked pairs; NOT cipher quartet distribution',
            'trials': n, 'side': side,
            'per_position': [{'j': j, 'pair_feasible_count': feasible[j],
                              'mean_pair_key_count': pair_sizes[j] / n,
                              'joint_nonempty_count': joint_nonempty[j],
                              'mean_shared_key_count': joint_sizes[j] / n} for j in range(8)],
            'sample_unit_enumeration_optimal_order': orders[255],
            'sample_mean_enumerated_prefixes': costs[255] / n,
            'mean_complete_local_key_assignments': product_sums[255] / n,
            'warning': 'input stars are sampled nonzero, but these synthetic pairs are not filtered by all internal path masks or DDT support; zero observations are not impossibility proofs and no attack exponent is inferred'}


def activity_semantics_checks():
    """Regression checks: active '*' positions must be nonzero before DDT use."""
    ddt00 = sum((S[x] ^ S[x]) == 0 for x in range(16))
    assert ddt00 == 16
    assert not mask_ok([0] * 8, '********')
    assert not mask_ok([1, 2, 0, 4, 0, 0, 5, 0], '****00*0')
    assert mask_ok([1, 2, 3, 4, 0, 0, 5, 0], '****00*0')
    return {'DDT_0_0': ddt00,
            'active_a0_b0_rejected_before_DDT': True,
            'fixed_zero_positions_accept_zero_difference': True,
            'result': 'PASS'}


def direct_formula_checks(n=5000):
    local_rng = random.Random(SEED + 1)
    checks = 0
    for _ in range(n):
        master = [local_rng.randrange(16) for _ in range(32)]
        keys = mod['key_schedule'](hx(master), par)
        p = [local_rng.randrange(16) for _ in range(16)]
        pp = [local_rng.randrange(16) for _ in range(16)]
        states, parts = trace_rounds(p, keys)
        states_p, parts_p = trace_rounds(pp, keys)
        for r in (0, 1, 12, 13):
            formula_check(states, parts, states_p, parts_p, r)
            checks += 1
    return {'random_state_pairs': n, 'rounds_checked': [0, 1, 12, 13],
            'formula_checks': checks, 'result': 'PASS'}


def run():
    result = {'seed': SEED, 'source_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
              'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'local_exhaustive': exhaustive_local(),
              'activity_semantics': activity_semantics_checks(),
              'direct_formula_replay': direct_formula_checks(5000),
              'boundary_replay': positive_checks(10000),
              'synthetic': [synthetic_checks(20000, side) for side in ('front', 'back')]}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    run()
