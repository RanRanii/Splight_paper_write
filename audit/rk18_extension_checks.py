"""Check local RK18 extension equations, not full-schedule feasibility.

Usage: python -B audit/rk18_extension_checks.py --implementation PATH_TO_enc.py
Synthetic round-key pairs satisfy the explicitly assumed outer differences.
They are NOT asserted to come from four compatible 128-bit master keys.
"""

import argparse
import random
import runpy
from statistics import NormalDist


I0 = (0, 2, 3, 4, 6, 7)
I1 = (2, 6)
I20 = (0, 2, 3, 7)
I21 = (0, 1, 2, 3, 4, 6, 7)
ALPHA = [int(c, 16) for c in "0000000000000200"]
DELTA = [int(c, 16) for c in "00A0000000000000"]
MASK_B = "00*000*0*0***0**"
MASK_F = "***0******000**0"


def xor(a, b):
    return [x ^ y for x, y in zip(a, b)]


def support_mask(d, mask):
    return all(c == "*" or value == 0 for value, c in zip(d, mask))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--implementation", required=True)
    parser.add_argument("--trials", type=int, default=1000)
    args = parser.parse_args()
    module = runpy.run_path(args.implementation)
    params = module["SplightParams"](rounds=22)
    sbox = params.sbox
    rng = random.Random(20261023)

    def rand(n):
        return [rng.randrange(16) for _ in range(n)]

    def hpart(x, i):
        base, j = 4 * (i // 4), i % 4
        dependencies = ((0, 2, 3), (0,), (1, 2), (0, 2))[j]
        result = 0
        for t in dependencies:
            result ^= sbox[x[base + t]]
        return result

    def forward(x, key):
        left, right = x[:8], x[8:]
        z = module["round_function"](left, key, params)
        v = xor(z, right)
        return v[2:] + v[:2] + left

    def backward(x, key):
        left, right = x[:8], x[8:]
        z = module["round_function"](right, key, params)
        return right + xor(left[-2:] + left[:-2], z)

    def partial_front(p, k0, k1):
        x1 = {(i - 2) % 8: sbox[hpart(p[:8], i) ^ k0[i]] ^ p[8 + i]
              for i in I0}
        x2 = {(i - 2) % 8: sbox[hpart(x1, i) ^ k1[i]] ^ p[i]
              for i in I1}
        return x1, x2

    def front_test(a, b, ka, kb):
        if not support_mask(xor(a, b), MASK_B):
            return False
        a1, a2 = partial_front(a, *ka)
        b1, b2 = partial_front(b, *kb)
        return (all(a1[i] ^ b1[i] == ALPHA[8 + i] for i in a1)
                and all(a2[i] == b2[i] for i in a2))

    def suffix_signature(c, k20, k21):
        r21 = {i: c[(i - 2) % 8] ^ sbox[hpart(c[8:], i) ^ k21[i]]
               for i in I21}
        r20 = {i: c[8 + (i - 2) % 8] ^ sbox[hpart(r21, i) ^ k20[i]]
               for i in I20}
        fixed = [c[i] for i, v in enumerate(MASK_F) if v == "0"]
        return fixed + [r21[i] for i in I21] + [r20[i] for i in I20]

    def inverse_signature(sig, k20, k21):
        right = dict(zip((2, 3, 4, 7), sig[1:5]))
        r21 = dict(zip(I21, sig[5:12]))
        r20 = dict(zip(I20, sig[12:]))
        for i in I20:
            right[(i - 2) % 8] = r20[i] ^ sbox[hpart(r21, i) ^ k20[i]]
        left = {3: sig[0]}
        for i in I21:
            left[(i - 2) % 8] = r21[i] ^ sbox[hpart(right, i) ^ k21[i]]
        return [left[i] for i in range(8)] + [right[i] for i in range(8)]

    beta = [0] * 5 + [DELTA[i] for i in I21] + [0] * 4
    assert len(beta) == 16

    supports = {d: {sbox[x] ^ sbox[x ^ d] for x in range(16)} for d in (2, 8)}
    assert supports[2] == {2, 6, 8, 14}
    assert supports[8] == {8, 9, 10, 11, 13, 15}
    counts = {"front_positive": 0, "front_random": 0,
              "suffix_positive": 0, "suffix_random": 0,
              "suffix_perturbations": 0, "signature_inversions": 0}
    for _ in range(args.trials):
        ka = (rand(8), rand(8))
        kb = (xor(ka[0], [0, 0, 0, 0, 0, 0, 0, 2]),
              xor(ka[1], [0, 0, 2, 0, 0, 0, 0, 0]))
        a2 = rand(16)
        b2 = xor(a2, ALPHA)
        a = backward(backward(a2, ka[1]), ka[0])
        b = backward(backward(b2, kb[1]), kb[0])
        assert support_mask(xor(a, b), MASK_B)
        assert front_test(a, b, ka, kb)
        counts["front_positive"] += 1
        a = rand(16)
        diff = [rng.randrange(16) if c == "*" else 0 for c in MASK_B]
        b = xor(a, diff)
        actual = xor(forward(forward(a, ka[0]), ka[1]),
                     forward(forward(b, kb[0]), kb[1])) == ALPHA
        assert front_test(a, b, ka, kb) == actual
        counts["front_random"] += 1

        ka = (rand(8), rand(8))
        d21 = [0, 0, rng.choice(sorted(supports[8])), 0, 0, 0,
               rng.choice(sorted(supports[2])), 0]
        kb = (xor(ka[0], [0, 0, 0, 8, 0, 0, 0, 2]), xor(ka[1], d21))
        a20 = rand(16)
        b20 = xor(a20, DELTA)
        a = forward(forward(a20, ka[0]), ka[1])
        b = forward(forward(b20, kb[0]), kb[1])
        assert support_mask(xor(a, b), MASK_F)
        assert xor(suffix_signature(a, *ka), suffix_signature(b, *kb)) == beta
        counts["suffix_positive"] += 1
        for pos in range(16):
            changed = b.copy()
            changed[pos] ^= rng.randrange(1, 16)
            actual = xor(backward(backward(a, ka[1]), ka[0]),
                         backward(backward(changed, kb[1]), kb[0])) == DELTA
            partial = xor(suffix_signature(a, *ka),
                          suffix_signature(changed, *kb)) == beta
            assert partial == actual
            counts["suffix_perturbations"] += 1
        a, b = rand(16), rand(16)
        assert inverse_signature(suffix_signature(a, *ka), *ka) == a
        assert inverse_signature(suffix_signature(b, *kb), *kb) == b
        counts["signature_inversions"] += 2
        actual = xor(backward(backward(a, ka[1]), ka[0]),
                     backward(backward(b, kb[1]), kb[0])) == DELTA
        partial = xor(suffix_signature(a, *ka), suffix_signature(b, *kb)) == beta
        assert partial == actual
        counts["suffix_random"] += 1

    normal = NormalDist()
    probability = normal.cdf((16 - normal.inv_cdf(1 - 2 ** -20)) / 257 ** 0.5)
    print("PASS:", counts)
    print("Default ranking model P_S =", probability)
    print("Scope: local pairwise equations and partial signatures only.")
    print("Not tested: joint master-key feasibility, core probability, candidate counts.")


if __name__ == "__main__":
    main()
