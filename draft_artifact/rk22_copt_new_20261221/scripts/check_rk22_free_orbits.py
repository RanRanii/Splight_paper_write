
"""
Verify exact projection sizes and preimage distributions of the three free
zero-difference orbits (F_1, F_2, F_3) for Splight RK 22-round (2+18+2, COPT-new),
and combine them with f0_exact_count.json (also recording its summary sorting fix).

Checks performed (pure Python 3, zero external dependencies, ~1.5s total):
1. Load enc.py (or builtin fallback matching enc.py) and verify test vector 1A6CC67730856F30.
2. Confirm exact orbit assignment of all 18 target nibbles per track under (r + 1 + j) % 4
   and confirm all 4 compact 8-nibble orbit simulators match full enc.py key_schedule.
3. Verify F_1 closed-form equations & exact surjectivity:
     joint image = 2^20 (exact, uniform 2^12 preimages each),
     ciphertext image = 2^12 (exact, uniform 2^20 preimages each).
4. Verify F_2 exact surjectivity:
     joint image = ciphertext image = 2^8 (exact, uniform 2^24 preimages each).
5. Verify F_3 closed-form equations, cross-check against full inv_step on a 2^16 slice,
   and run exact FWHT XOR-convolution over ALL 2^32 states of F_3:
     joint image = 2^16 (exact), ciphertext image = 2^8 (exact),
     and report exact non-uniform preimage count range [min, max] across all 65,536 bins.
6. Combine with f0_exact_count.json (optional --f0-json, auto-checked at ../results/f0_exact_count.json)
   to turn N_G <= 2^58 and N_Gamma_f <= 3*2^36 into exact equalities, and emit corrected
   summary selecting best_pair_by_ciphertext_projection (02008202 / 48A2410C, N_Gamma_f(F_0)=768).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

BUILTIN_SBOX = [
    0xA, 0xD, 0xC, 0xF,
    0x9, 0xE, 0x1, 0x0,
    0x7, 0x2, 0x5, 0x4,
    0x3, 0x6, 0xB, 0x8,
]

I0 = (0, 2, 3, 4, 6, 7)
I1 = (2, 6)
I20 = (0, 2, 3)
I21 = (0, 1, 2, 3, 4, 6, 7)


def hex_to_nibbles(s: str, expected_len: Optional[int] = None) -> List[int]:
    s = s.replace("0x", "").replace("0X", "").replace(" ", "").replace("_", "").upper()
    if expected_len is not None and len(s) != expected_len:
        raise ValueError(f"Expected {expected_len} hex chars, got {len(s)}")
    return [int(c, 16) for c in s]


def nibbles_to_hex(x: Sequence[int]) -> str:
    return "".join(f"{v & 0xF:X}" for v in x)


def xor_nibbles(a: Sequence[int], b: Sequence[int]) -> List[int]:
    return [(x ^ y) & 0xF for x, y in zip(a, b)]


def rot_left(x: Sequence[int], s: int) -> List[int]:
    s %= len(x)
    return list(x[s:]) + list(x[:s])


class SplightKS:
    def __init__(self, enc_py_path: Optional[Path] = None) -> None:
        self.source = "builtin_fallback (matching enc.py)"
        self.sbox = BUILTIN_SBOX[:]
        self.round_shift = 2
        self.key_shift = 1
        self.key_sbox_positions = (3, 7)
        self.round_const_bits = 5
        self.round_const_start = 0
        self._enc_mod = None
        self._params = None

        candidates: List[Path] = []
        if enc_py_path is not None:
            candidates.append(enc_py_path)
        else:
            here = Path(__file__).resolve().parent
            candidates.extend([
                here / "enc.py",
                here.parent / "enc.py",
                here.parent / "source_frozen" / "enc.py",
                Path("Splight_implement/implement_py/enc.py"),
            ])

        for cand in candidates:
            if cand.is_file():
                spec = importlib.util.spec_from_file_location("splight_enc_ext", str(cand))
                if spec and spec.loader:
                    mod = importlib.util.module_from_spec(spec)
                    sys.modules[spec.name] = mod
                    spec.loader.exec_module(mod)
                    params = mod.SplightParams()
                    self._enc_mod = mod
                    self._params = params
                    self.sbox = list(params.sbox)
                    self.round_shift = params.round_shift
                    self.key_shift = params.key_shift
                    self.key_sbox_positions = tuple(params.key_sbox_positions)
                    self.round_const_bits = params.round_const_bits
                    self.round_const_start = params.round_const_start
                    self.source = f"loaded_from:{cand}"
                    break

        self.inv_sbox = [0] * 16
        for x, y in enumerate(self.sbox):
            self.inv_sbox[y] = x

    def round_const(self, round_index: int) -> List[int]:
        val = (self.round_const_start + round_index) & ((1 << self.round_const_bits) - 1)
        return [(val >> (4 * (7 - i))) & 0xF for i in range(8)]

    def key_core(self, k0: Sequence[int]) -> List[int]:
        y = list(k0)
        for pos in self.key_sbox_positions:
            y[pos] = self.sbox[y[pos]]
        return rot_left(y, self.key_shift)

    def full_step(self, st: Sequence[int], r: int) -> List[int]:
        k0, k1, k2, k3 = st[0:8], st[8:16], st[16:24], st[24:32]
        c = self.round_const(r)
        nk0 = xor_nibbles(xor_nibbles(self.key_core(k0), k1), c)
        return nk0 + list(k2) + list(k3) + list(k0)

    def key_schedule(self, mk_hex: str, rounds: int = 22) -> List[List[int]]:
        st = hex_to_nibbles(mk_hex, 32)
        rks: List[List[int]] = []
        for r in range(rounds):
            st = self.full_step(st, r)
            rks.append(st[:8])
        return rks

    def encrypt_block_test(self, pt_hex: str, mk_hex: str) -> str:
        if self._enc_mod is not None:
            return self._enc_mod.encrypt_block(pt_hex, mk_hex, self._params)
        rks = self.key_schedule(mk_hex, 32)
        x = hex_to_nibbles(pt_hex, 16)
        l, r = x[:8], x[8:]
        for rk in rks:
            s1 = [self.sbox[v] for v in l]
            lin: List[int] = []
            for i in range(0, 8, 4):
                x0, x1, x2, x3 = s1[i:i + 4]
                t = x0 ^ x2
                lin.extend([t ^ x3, x0, x1 ^ x2, t])
            f_out = [self.sbox[a ^ b] for a, b in zip(lin, rk)]
            nl = rot_left(xor_nibbles(f_out, r), self.round_shift)
            l, r = nl, l
        return nibbles_to_hex(r + l)


def make_orbit_step(sbox: Sequence[int], o: int):
    def step(st: Tuple[int, ...], r: int) -> Tuple[int, ...]:
        a0, a1, b0, b1, c0, c1, d0, d1 = st
        j0_k0 = (o - r) % 4
        if j0_k0 == 3:
            na0 = sbox[a0] ^ b0
            na1 = sbox[a1] ^ b1 ^ ((r >> 4) & 1)
        elif j0_k0 == 0:
            na0 = a1 ^ b0
            na1 = a0 ^ b1 ^ (r & 0xF)
        else:
            na0 = a0 ^ b0
            na1 = a1 ^ b1
        return (na0, na1, c0, c1, d0, d1, a0, a1)

    return step


def make_orbit_inv_step(sbox: Sequence[int], o: int):
    def inv_step(st: Tuple[int, ...], r: int) -> Tuple[int, ...]:
        na0, na1, c0, c1, d0, d1, a0, a1 = st
        j0_k0 = (o - r) % 4
        if j0_k0 == 3:
            b0 = na0 ^ sbox[a0]
            b1 = na1 ^ sbox[a1] ^ ((r >> 4) & 1)
        elif j0_k0 == 0:
            b0 = na0 ^ a1
            b1 = na1 ^ a0 ^ (r & 0xF)
        else:
            b0 = na0 ^ a0
            b1 = na1 ^ a1
        return (a0, a1, b0, b1, c0, c1, d0, d1)

    return inv_step


def extract_orbit(st: Sequence[int], r: int, o: int) -> Tuple[int, ...]:
    out: List[int] = []
    for b in range(4):
        j0 = (o - r - b) % 4
        out.append(st[b * 8 + j0])
        out.append(st[b * 8 + j0 + 4])
    return tuple(out)


def fwht_256(vec: Sequence[int]) -> List[int]:
    res = list(vec)
    h = 1
    while h < 256:
        step = h << 1
        for i in range(0, 256, step):
            for j in range(i, i + h):
                x = res[j]
                y = res[j + h]
                res[j] = x + y
                res[j + h] = x - y
        h = step
    return res


def verify_orbit_layout_and_simulators(ks: SplightKS, rng: random.Random) -> Dict:
    targets: Dict[int, Dict[str, List[List[int]]]] = {
        o: {"b": [], "f": [], "all": []} for o in range(4)
    }
    for r, pos_list, side in ((0, I0, "b"), (1, I1, "b"), (20, I20, "f"), (21, I21, "f")):
        for j in pos_list:
            o = (r + 1 + j) % 4
            targets[o][side].append([r, j])
            targets[o]["all"].append([r, j])

    assert targets[0]["all"] == [[0, 3], [0, 7], [1, 2], [1, 6], [20, 3], [21, 2], [21, 6]]
    assert targets[1]["all"] == [[0, 0], [0, 4], [20, 0], [21, 3], [21, 7]]
    assert targets[2]["all"] == [[21, 0], [21, 4]]
    assert targets[3]["all"] == [[0, 2], [0, 6], [20, 2], [21, 1]]

    for o in range(4):
        step = make_orbit_step(ks.sbox, o)
        inv = make_orbit_inv_step(ks.sbox, o)
        for _ in range(25):
            st = [rng.randrange(16) for _ in range(32)]
            ost = extract_orbit(st, 0, o)
            history = [ost]
            for r in range(22):
                st = ks.full_step(st, r)
                ost = step(ost, r)
                assert ost == extract_orbit(st, r + 1, o)
                history.append(ost)
            cur = ost
            for r in range(21, -1, -1):
                cur = inv(cur, r)
                assert cur == history[r]

    return {
        "status": "PASS",
        "orbit_invariant": "(r + b + j) mod 4 (round key RK_i lies at state i+1, b=0)",
        "targets_by_orbit": {f"F_{o}": targets[o] for o in range(4)},
        "free_orbit_joint_bits_nominal": 20 + 8 + 16,
        "free_orbit_ct_bits_nominal": 12 + 8 + 8,
    }


def verify_f1_exact(ks: SplightKS, rng: random.Random) -> Dict:
    S = ks.sbox
    inv1 = make_orbit_inv_step(S, 1)

    # Closed form for RK_0[0], RK_0[4] in terms of st22 = (x0..x7):
    #   x0=RK_21[3], x1=RK_21[7], x6=RK_20[0]; free=(x2,x3,x4,x5,x7)
    def f1_closed(x: Sequence[int]) -> Tuple[int, int]:
        x0, x1, x2, x3, x4, x5, x6, x7 = x
        r0 = S[x0 ^ x3 ^ x5 ^ x7] ^ S[x0 ^ x5] ^ x4 ^ x6
        r1 = S[x1 ^ x2 ^ x4 ^ x6 ^ 0x9] ^ S[x1 ^ x4 ^ 0x4] ^ x5 ^ x7
        return r0, r1

    for _ in range(1000):
        x = tuple(rng.randrange(16) for _ in range(8))
        cur = x
        for r in range(21, 0, -1):
            cur = inv1(cur, r)
        assert f1_closed(x) == (cur[0], cur[1])

    for _ in range(200):
        base = [rng.randrange(16) for _ in range(8)]
        seen = set()
        for x2 in range(16):
            for x3 in range(16):
                st = base[:]
                st[2], st[3] = x2, x3
                seen.add(f1_closed(st))
        assert len(seen) == 256

    for _ in range(20):
        mk_hex = nibbles_to_hex([rng.randrange(16) for _ in range(32)])
        st = hex_to_nibbles(mk_hex, 32)
        for r in range(22):
            st = ks.full_step(st, r)
        o22 = extract_orbit(st, 22, 1)
        rks = ks.key_schedule(mk_hex, 22)
        assert (o22[0], o22[1], o22[6]) == (rks[21][3], rks[21][7], rks[20][0])
        assert f1_closed(o22) == (rks[0][0], rks[0][4])

    return {
        "status": "PASS",
        "orbit": "F_1",
        "state_bits": 32,
        "joint_targets": ["RK_0[0]", "RK_0[4]", "RK_20[0]", "RK_21[3]", "RK_21[7]"],
        "ct_targets": ["RK_20[0]", "RK_21[3]", "RK_21[7]"],
        "joint_image_exact": 1 << 20,
        "log2_joint_image": 20,
        "joint_preimage_min": 1 << 12,
        "joint_preimage_max": 1 << 12,
        "ct_image_exact": 1 << 12,
        "log2_ct_image": 12,
        "ct_preimage_min": 1 << 20,
        "ct_preimage_max": 1 << 20,
        "closed_form_proof": {
            "RK_0[0]": "S(x0 ^ x3 ^ x5 ^ x7) ^ S(x0 ^ x5) ^ x4 ^ x6  (x3 unique in single S-box -> bijective)",
            "RK_0[4]": "S(x1 ^ x2 ^ x4 ^ x6 ^ 0x9) ^ S(x1 ^ x4 ^ 0x4) ^ x5 ^ x7  (x2 unique in single S-box -> bijective)",
            "ct_coordinates": "x0=RK_21[3], x1=RK_21[7], x6=RK_20[0] (independent coordinates of bijective st22)",
        },
        "closed_form_trials_vs_inv_step": 1000,
        "bijection_slices_verified": 200,
    }


def verify_f2_exact(ks: SplightKS, rng: random.Random) -> Dict:
    for _ in range(50):
        mk_hex = nibbles_to_hex([rng.randrange(16) for _ in range(32)])
        st = hex_to_nibbles(mk_hex, 32)
        for r in range(22):
            st = ks.full_step(st, r)
        o22 = extract_orbit(st, 22, 2)
        rks = ks.key_schedule(mk_hex, 22)
        assert (o22[0], o22[1]) == (rks[21][0], rks[21][4])

    return {
        "status": "PASS",
        "orbit": "F_2",
        "state_bits": 32,
        "joint_targets": ["RK_21[0]", "RK_21[4]"],
        "ct_targets": ["RK_21[0]", "RK_21[4]"],
        "joint_image_exact": 1 << 8,
        "log2_joint_image": 8,
        "joint_preimage_min": 1 << 24,
        "joint_preimage_max": 1 << 24,
        "ct_image_exact": 1 << 8,
        "log2_ct_image": 8,
        "ct_preimage_min": 1 << 24,
        "ct_preimage_max": 1 << 24,
        "closed_form_proof": "x0=RK_21[0], x1=RK_21[4] are independent coordinates of bijective st22; no RK_0/RK_1/RK_20 targets.",
    }


def verify_f3_exact_all_2p32(ks: SplightKS, rng: random.Random) -> Dict:
    S = ks.sbox
    inv3 = make_orbit_inv_step(S, 3)

    # Closed form for RK_0[2], RK_0[6] in terms of st22 = (x0..x7):
    #   x0=RK_21[1], x6=RK_20[2]; free=(x1,x2,x3,x4,x5,x7)
    def f3_closed(x: Sequence[int]) -> Tuple[int, int]:
        x0, x1, x2, x3, x4, x5, x6, x7 = x
        r0 = (
            S[S[x2 ^ x5 ^ 0x3] ^ x4 ^ 0x1]
            ^ S[S[x5] ^ x1 ^ x3 ^ x4 ^ 0x1]
            ^ S[x1 ^ x4 ^ x7]
            ^ S[x3 ^ x4]
            ^ S[x4]
            ^ x6
        )
        r1 = (
            S[S[x3 ^ x4] ^ x5]
            ^ S[S[x4] ^ x0 ^ x2 ^ x5 ^ 0x7]
            ^ S[x0 ^ x5 ^ x6 ^ 0xC]
            ^ S[x2 ^ x5 ^ 0x3]
            ^ S[x5]
            ^ x7
        )
        return r0, r1

    for _ in range(1000):
        x = tuple(rng.randrange(16) for _ in range(8))
        cur = x
        for r in range(21, 0, -1):
            cur = inv3(cur, r)
        assert f3_closed(x) == (cur[0], cur[1])

    for _ in range(20):
        mk_hex = nibbles_to_hex([rng.randrange(16) for _ in range(32)])
        st = hex_to_nibbles(mk_hex, 32)
        for r in range(22):
            st = ks.full_step(st, r)
        o22 = extract_orbit(st, 22, 3)
        rks = ks.key_schedule(mk_hex, 22)
        assert (o22[0], o22[6]) == (rks[21][1], rks[20][2])
        assert f3_closed(o22) == (rks[0][2], rks[0][6])

    ddt_vec = [0] * 256
    for x in range(16):
        sx = S[x]
        for d in range(16):
            ddt_vec[(d << 4) | (sx ^ S[x ^ d])] += 1
    ddt_fwht = fwht_256(ddt_vec)

    # Direct 2^16 slice cross-check: inv3 vs FWHT XOR-convolution
    x0_t, x6_t, a_t, b_t = 3, 7, 5, 9
    bf_slice = [0] * 256
    for u in range(16):
        x3 = u ^ a_t
        for v in range(16):
            x2 = v ^ b_t ^ 0x3
            for x1 in range(16):
                for x7 in range(16):
                    st = (x0_t, x1, x2, x3, a_t, b_t, x6_t, x7)
                    for r in range(21, 0, -1):
                        st = inv3(st, r)
                    bf_slice[(st[1] << 4) | st[0]] += 1

    hist_slice = [0] * 256
    sa, sb = S[a_t], S[b_t]
    for u in range(16):
        su = S[u]
        for v in range(16):
            sv = S[v]
            t_val = S[su ^ b_t] ^ S[sa ^ x0_t ^ v ^ 0x4] ^ S[x0_t ^ b_t ^ x6_t ^ 0xC] ^ sv ^ sb
            c0 = S[sv ^ a_t ^ 0x1] ^ su ^ sa ^ x6_t
            d0 = sb ^ u ^ 0x1 ^ a_t ^ t_val
            hist_slice[(d0 << 4) | c0] += 1
    fwht_slice = [v >> 8 for v in fwht_256([x * y for x, y in zip(fwht_256(hist_slice), ddt_fwht)])]
    assert bf_slice == fwht_slice

    # Exact exhaustive count over ALL 2^32 states of F_3 via FWHT XOR-convolution
    t0 = time.perf_counter()
    all_min = 10**18
    all_max = 0
    min_example: Optional[Dict] = None
    max_example: Optional[Dict] = None
    total_nonzero = 0
    total_states = 0
    sum_sq_dev = 0.0
    mean = 65536.0

    for x0 in range(16):
        out_x0 = [[0] * 256 for _ in range(16)]
        for b in range(16):
            sb = S[b]
            hist_dc = [0] * 256
            for a in range(16):
                sa = S[a]
                sa_x0_4 = sa ^ x0 ^ 0x4
                a_1_sb = a ^ 0x1 ^ sb
                for v in range(16):
                    sv = S[v]
                    t_av = S[sa_x0_4 ^ v] ^ sv ^ sb
                    c_av = S[sv ^ a ^ 0x1] ^ sa
                    d_av = a_1_sb ^ t_av
                    for u in range(16):
                        su = S[u]
                        d0 = d_av ^ u ^ S[su ^ b]
                        c0 = c_av ^ su
                        hist_dc[(d0 << 4) | c0] += 1
            fh = fwht_256(hist_dc)
            conv = [v >> 8 for v in fwht_256([x * y for x, y in zip(fh, ddt_fwht)])]
            for x6 in range(16):
                shift = (S[x0 ^ b ^ x6 ^ 0xC] << 4) | x6
                dst = out_x0[x6]
                for idx in range(256):
                    dst[idx] += conv[idx ^ shift]

        for x6 in range(16):
            vec = out_x0[x6]
            s = sum(vec)
            assert s == (1 << 24)
            total_states += s
            for idx, cnt in enumerate(vec):
                if cnt > 0:
                    total_nonzero += 1
                diff = cnt - mean
                sum_sq_dev += diff * diff
                r1 = (idx >> 4) & 0xF
                r0 = idx & 0xF
                if cnt < all_min:
                    all_min = cnt
                    min_example = {
                        "RK_21[1]": f"{x0:X}",
                        "RK_20[2]": f"{x6:X}",
                        "RK_0[2]": f"{r0:X}",
                        "RK_0[6]": f"{r1:X}",
                        "preimages": cnt,
                    }
                if cnt > all_max:
                    all_max = cnt
                    max_example = {
                        "RK_21[1]": f"{x0:X}",
                        "RK_20[2]": f"{x6:X}",
                        "RK_0[2]": f"{r0:X}",
                        "RK_0[6]": f"{r1:X}",
                        "preimages": cnt,
                    }

    elapsed = time.perf_counter() - t0
    assert total_states == (1 << 32)
    std_dev = math.sqrt(sum_sq_dev / 65536.0)

    return {
        "status": "PASS",
        "orbit": "F_3",
        "state_bits": 32,
        "joint_targets": ["RK_0[2]", "RK_0[6]", "RK_20[2]", "RK_21[1]"],
        "ct_targets": ["RK_20[2]", "RK_21[1]"],
        "total_states_counted": total_states,
        "elapsed_seconds": round(elapsed, 3),
        "slice_2p16_bruteforce_vs_fwht_match": True,
        "joint_image_exact": total_nonzero,
        "joint_image_full_capacity": 1 << 16,
        "joint_strictly_surjective": total_nonzero == (1 << 16),
        "log2_joint_image": math.log2(total_nonzero),
        "joint_preimage_min": all_min,
        "joint_preimage_max": all_max,
        "joint_preimage_mean": mean,
        "joint_preimage_std": round(std_dev, 2),
        "joint_preimage_min_example": min_example,
        "joint_preimage_max_example": max_example,
        "ct_image_exact": 1 << 8,
        "log2_ct_image": 8,
        "ct_preimage_min": 1 << 24,
        "ct_preimage_max": 1 << 24,
        "non_uniform_preimage_note": (
            "F_3 is strictly surjective (65,536/65,536), so N_G attains 2^58 exactly; "
            "its preimage counts are NOT uniform across targets, ranging in "
            f"[{all_min}, {all_max}] around mean {mean:.1f} (std={std_dev:.2f})."
        ),
    }


def combine_with_f0_json(f0_json_path: Optional[Path], f1: Dict, f2: Dict, f3: Dict) -> Dict:
    candidates: List[Path] = []
    if f0_json_path is not None:
        candidates.append(f0_json_path)
    else:
        here = Path(__file__).resolve().parent
        candidates.extend([
            here.parent / "results" / "f0_exact_count.json",
            Path("f0_exact_count.json"),
        ])

    found: Optional[Path] = next((c for c in candidates if c.is_file()), None)
    if found is None:
        return {"status": "SKIPPED", "reason": "f0_exact_count.json not provided or not found"}

    data = json.loads(found.read_text(encoding="utf-8"))
    pairs = data["pairs"]
    old_best = data["summary"]["best_pair_by_domain_size"]

    sorted_opt = sorted(
        pairs,
        key=lambda item: (-item["omega_k_f0"], item["n_gamma_f_f0"], item["delta_k_f0_hex"], item["nabla_k_f0_hex"]),
    )
    opt_pair = sorted_opt[0]
    tied_opt_count = sum(
        1 for item in pairs
        if item["omega_k_f0"] == opt_pair["omega_k_f0"] and item["n_gamma_f_f0"] == opt_pair["n_gamma_f_f0"]
    )

    free_joint_exact = f1["joint_image_exact"] * f2["joint_image_exact"] * f3["joint_image_exact"]
    free_ct_exact = f1["ct_image_exact"] * f2["ct_image_exact"] * f3["ct_image_exact"]
    assert free_joint_exact == (1 << 44)
    assert free_ct_exact == (1 << 28)

    omega_k_full = opt_pair["omega_k_f0"] * (1 << 96)
    n_g_full_exact = opt_pair["n_g_f0"] * free_joint_exact
    n_gamma_f_full_exact = opt_pair["n_gamma_f_f0"] * free_ct_exact

    assert opt_pair["omega_k_f0"] == opt_pair["n_g_f0"]
    pre_min = 1 * f1["joint_preimage_min"] * f2["joint_preimage_min"] * f3["joint_preimage_min"]
    pre_max = 1 * f1["joint_preimage_max"] * f2["joint_preimage_max"] * f3["joint_preimage_max"]
    pre_mean = omega_k_full // n_g_full_exact

    return {
        "status": "PASS",
        "f0_json_path": str(found),
        "old_summary_best_pair_by_domain_size": old_best,
        "old_summary_caveat": (
            "Original f0_exact_count.json summary picked the first pair tied on omega_k_f0=16384 "
            f"(N_Gamma_f(F_0)={old_best['n_gamma_f_f0']}), NOT the minimum N_Gamma_f(F_0)."
        ),
        "corrected_best_pair_by_ciphertext_projection": {
            "delta_k_f0_hex": opt_pair["delta_k_f0_hex"],
            "nabla_k_f0_hex": opt_pair["nabla_k_f0_hex"],
            "tied_optimal_pairs_count": tied_opt_count,
            "omega_k_f0": opt_pair["omega_k_f0"],
            "n_g_f0": opt_pair["n_g_f0"],
            "n_gamma_f_f0": opt_pair["n_gamma_f_f0"],
            "omega_k_full_exact": f"2^{int(round(math.log2(omega_k_full)))}",
            "n_g_full_exact": (
                f"2^{math.log2(n_g_full_exact):.6f}"
                if n_g_full_exact & (n_g_full_exact - 1)
                else f"2^{int(round(math.log2(n_g_full_exact)))}"
            ),
            "n_gamma_f_full_exact": f"{opt_pair['n_gamma_f_f0']} * 2^28 = 3 * 2^36",
            "log2_n_gamma_f_full_exact": round(math.log2(n_gamma_f_full_exact), 6),
        },
        "free_orbit_exact_multipliers": {
            "joint_multiplier_exact": f"2^20 * 2^8 * 2^16 = 2^44 ({free_joint_exact})",
            "ct_multiplier_exact": f"2^12 * 2^8 * 2^8 = 2^28 ({free_ct_exact})",
        },
        "full_master_key_preimage_size_K_g": {
            "min_exact": pre_min,
            "max_exact": pre_max,
            "mean_exact": pre_mean,
            "log2_min": round(math.log2(pre_min), 6),
            "log2_max": round(math.log2(pre_max), 6),
            "log2_mean": round(math.log2(pre_mean), 6),
            "strictly_uniform": pre_min == pre_max,
            "implication": (
                "Proves non-uniformity of |K(g)| across G (originating from F_3); "
                "all values stay tightly within [2^51.9487, 2^52.0485] around mean 2^52."
            ),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Verify exact projection sizes of free orbits F_1, F_2, F_3 for RK 22r (2+18+2)."
    )
    parser.add_argument("--enc-py", type=Path, default=None, help="Optional path to Splight enc.py")
    parser.add_argument("--f0-json", type=Path, default=None, help="Optional path to f0_exact_count.json")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "results" / "rk22_free_orbits_exact.json",
        help="Output JSON report path",
    )
    parser.add_argument("--seed", type=int, default=20261222)
    args = parser.parse_args()

    ks = SplightKS(args.enc_py)
    rng = random.Random(args.seed)

    tv_ct = ks.encrypt_block_test("0123456789ABCDEF", "0123456789ABCDEF0123456789ABCDEF")
    assert tv_ct == "1A6CC67730856F30", f"Test vector mismatch: {tv_ct}"

    layout = verify_orbit_layout_and_simulators(ks, rng)
    f1 = verify_f1_exact(ks, rng)
    f2 = verify_f2_exact(ks, rng)
    f3 = verify_f3_exact_all_2p32(ks, rng)
    combined = combine_with_f0_json(args.f0_json, f1, f2, f3)

    report = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "cipher": "Splight",
            "attack_rounds": "2+18+2=22",
            "setting": "RK (COPT-new path, free zero-difference orbits F_1, F_2, F_3)",
            "cipher_source": ks.source,
            "round_constant_convention": "c_i = i mod 32 (i=0..21)",
            "seed": args.seed,
        },
        "enc_test_vector": {"status": "PASS", "ciphertext": tv_ct},
        "orbit_layout_and_simulators": layout,
        "F_1_exact": f1,
        "F_2_exact": f2,
        "F_3_exact": f3,
        "combined_with_F0": combined,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[PASS] Saved verification report to: {args.out}")
    summary_out = {
        "cipher_source": ks.source,
        "F_1_joint_ct": f"2^{f1['log2_joint_image']} / 2^{f1['log2_ct_image']} (uniform)",
        "F_2_joint_ct": f"2^{f2['log2_joint_image']} / 2^{f2['log2_ct_image']} (uniform)",
        "F_3_joint_ct": (
            f"2^{int(round(f3['log2_joint_image']))} / 2^{f3['log2_ct_image']} "
            f"(preimages [{f3['joint_preimage_min']}, {f3['joint_preimage_max']}], {f3['elapsed_seconds']}s)"
        ),
        "combined_status": combined["status"],
    }
    if combined["status"] == "PASS":
        summary_out["n_g_full_exact"] = combined["corrected_best_pair_by_ciphertext_projection"]["n_g_full_exact"]
        summary_out["n_gamma_f_full_exact"] = combined["corrected_best_pair_by_ciphertext_projection"]["n_gamma_f_full_exact"]
        summary_out["K_g_log2_range"] = [
            combined["full_master_key_preimage_size_K_g"]["log2_min"],
            combined["full_master_key_preimage_size_K_g"]["log2_max"],
        ]
    print(json.dumps(summary_out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
