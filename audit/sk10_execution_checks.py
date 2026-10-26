"""Endpoint-only SK checks; no nonzero-star assumption, no full attack claim."""
import hashlib
import itertools
import json
import random
import runpy
from fractions import Fraction
from pathlib import Path

BASE = Path(__file__).resolve().parent
a = runpy.run_path(str(BASE / 'sk10_optimization_checks.py'))
S, mix, xor = a['S'], a['mix'], a['xor']
fwd, inv, hx = a['forward'], a['backward'], a['hx']
alpha, delta = a['alpha'], a['delta']
mod, par = a['mod'], a['par']
rng = random.Random(20261027)


def projection_check(x, y, ko, ki, front):
    if front:
        u, v = fwd(x, ko), fwd(y, ko)
        if xor(u[:8], v[:8]) != alpha[8:]:
            return False
        aa, bb = mix([S[t] for t in u[:8]]), mix([S[t] for t in v[:8]])
        target = xor(a['ror'](alpha[:8]), xor(x[:8], y[:8]))
        positions = {0, 1, 2, 3, 6}
    else:
        u, v = inv(x, ko), inv(y, ko)
        if xor(u[8:], v[8:]) != delta[:8]:
            return False
        aa, bb = mix([S[t] for t in u[8:]]), mix([S[t] for t in v[8:]])
        target = xor(delta[8:], a['ror'](xor(x[8:], y[8:])))
        positions = {0, 2, 3, 6}
    return all((S[aa[j] ^ ki[j]] ^ S[bb[j] ^ ki[j]] == target[j])
               if j in positions else (aa[j] == bb[j] and target[j] == 0)
               for j in range(8))


def endpoint_tests(n=2000):
    comparisons = 0
    zeros = 0
    for _ in range(n):
        master = [rng.randrange(16) for _ in range(32)]
        keys = mod['key_schedule'](hx(master), par)
        z = [rng.randrange(16) for _ in range(16)]
        p, pp = [inv(inv(t, keys[1]), keys[0]) for t in (z, xor(z, alpha))]
        c, cp = [fwd(fwd(t, keys[12]), keys[13]) for t in (z, xor(z, delta))]
        assert a['fixed_mask_ok'](xor(p, pp), '****00*0*****2**')
        assert a['fixed_mask_ok'](xor(c, cp), '**********20*0*0')
        assert [p[i] ^ pp[i] for i in (4, 5, 7, 13)] == [0, 0, 0, 2]
        zeros += not a['mask_ok'](xor(p, pp), '****00*0*****2**')
        for front, x, y, outer, inner in ((True, p, pp, keys[0], keys[1]),
                                        (False, c, cp, keys[13], keys[12])):
            for changed in (False, True):
                ko = outer.copy()
                if changed:
                    ko[rng.randrange(8)] ^= rng.randrange(1, 16)
                op = fwd if front else inv
                truth = xor(op(op(x, ko), inner), op(op(y, ko), inner)) == (alpha if front else delta)
                assert projection_check(x, y, ko, inner, front) == truth
                comparisons += 1
        g = lambda q: mod['key_core'](q, par)
        rc = lambda i: mod['round_constant_nibbles'](i, par)
        u = xor(xor(keys[3], g(keys[2])), rc(3))
        v = xor(xor(keys[0], g(u)), rc(0))
        w = xor(xor(keys[1], g(keys[0])), rc(1))
        t = xor(xor(keys[2], g(keys[1])), rc(2))
        assert u + v + w + t == master
        assert keys[0][4] ^ keys[1][3] == keys[13][3] ^ S[keys[13][7] ^ keys[12][0] ^ 13]
    return {'endpoint_comparisons': comparisons, 'master_and_bridge_checks': n,
            'valid_front_pairs_rejected_by_nonzero_star_mask': zeros}


def counting_tests():
    # Two paired complete fibres, four elements per fibre.
    B, D = 4, 16
    edges = [(i, j) for i in range(D) for j in range(i + 1, D)
             if (i // B) ^ (j // B) == 1]
    disjoint = [(e, f) for e, f in itertools.combinations(edges, 2)
                if len(set(e + f)) == 4]
    assert len(edges) == D * B // 2
    assert 2 * len(disjoint) == len(edges) * (len(edges) - 1) - D * B * (B - 1)
    # Exhaustively count two nonzero projected differences for distinct outputs.
    N, B = 8, 2
    outputs = list(itertools.permutations(range(N), 4))
    passed = sum(((u // B) ^ (w // B) == 1 and (v // B) ^ (z // B) == 1)
                 for u, v, w, z in outputs)
    exact = Fraction(B * ((N - 2) * B - 2 * (B - 1)), (N - 1) * (N - 2) * (N - 3))
    assert Fraction(passed, len(outputs)) == exact
    # Actual signature join equals brute force, with both cross directions.
    perm = list(range(D))
    rng.shuffle(perm)
    signatures = {e: tuple(perm[v] // 4 for v in e) for e in edges}
    buckets = {}
    for e, s in signatures.items():
        buckets.setdefault(s, []).append(e)
    joined, brute = set(), set()
    for e in edges:
        s = signatures[e]
        for direction in (0, 1):
            target = tuple(v ^ 1 for v in (s if direction == 0 else s[::-1]))
            for f in buckets.get(target, []):
                if e < f and len(set(e + f)) == 4:
                    joined.add((e, f, direction))
    for e, f in disjoint:
        for direction in (0, 1):
            ff = f if direction == 0 else f[::-1]
            if all((perm[u] // 4) ^ (perm[v] // 4) == 1 for u, v in zip(e, ff)):
                brute.add((e, f, direction))
    assert joined == brute
    return {'toy_edges': len(edges), 'oriented_disjoint_quartets': 2 * len(disjoint),
            'permutation_output_tuples': len(outputs), 'exact_mask_probability': str(exact),
            'hash_join_equals_brute_force': True}


def dependency_tests():
    support = [{0, 2, 3}, {0}, {1, 2}, {0, 2},
               {4, 6, 7}, {4}, {5, 6}, {4, 6}]
    for k in range(8):
        v = [0] * 8
        v[k] = 1
        assert [int(k in row) for row in support] == mix(v)
    front = [{(j + 2) % 8 for j in row} for row in support]
    assert front == [{2, 4, 5}, {2}, {3, 4}, {2, 4}, {0, 1, 6}, {6}, {0, 7}, {0, 6}]
    return {'linear_columns': 8, 'dependency_rows': 16}


def optimization_tests(n=1000):
    for _ in range(n):
        # Shared-key intersection equals direct checking of both pair equations.
        triples = [tuple(rng.randrange(16) for _ in range(3)) for _ in range(2)]
        masks = [a['keymask'](*v) for v in triples]
        direct = {k for k in range(16)
                  if all(S[x ^ k] ^ S[y ^ k] == b for x, y, b in triples)}
        lookup = {k for k in range(16) if (masks[0] & masks[1]) >> k & 1}
        assert direct == lookup
        # Preserve multiplicities with unique IDs, even for repeated tag values.
        left = [rng.randrange(16) for _ in range(20)]
        right = [rng.randrange(16) for _ in range(15)]
        brute = {(i, j) for i, t in enumerate(left) for j, u in enumerate(right) if t == u}
        buckets = {}
        for j, tag in enumerate(right):
            buckets.setdefault(tag, []).append(j)
        joined = {(i, j) for i, tag in enumerate(left) for j in buckets.get(tag, [])}
        assert joined == brute
    return {'shared_key_intersections': n, 'tag_joins_with_multiplicity': n}


if __name__ == '__main__':
    result = {'seed': 20261027, 'result': 'PASS',
              'source_sha256': hashlib.sha256(a['SOURCE'].read_bytes()).hexdigest(),
              'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'endpoint': endpoint_tests(), 'counting': counting_tests(),
              'dependencies': dependency_tests(), 'lookup': a['exhaustive_local'](),
              'optimization': optimization_tests(),
              'scope': 'local endpoint, recovery and counting checks; not a full attack experiment'}
    print(json.dumps(result, ensure_ascii=False, indent=2))
