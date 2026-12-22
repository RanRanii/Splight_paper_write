
"""
Verify Splight SK 13-round (1+10+2) Rectangle key recovery components.

Checks performed (pure Python 3, zero external dependencies):
1. Underlying primitive self-test & consistency against 3-4-3_636.json witnesses (if provided).
2. Exact 1-round backward (round 0) and 2-round forward (rounds 11-12) active/fixed mask propagation,
   confirming r_b=20, r_f=48, I_0={0,1,2,3,6}, I_11={0,2,3,6}, I_12={0..7}, and automatic 0->0 sites.
3. Full 2^20 plaintext-structure bijection test for tag tau_0(P; g_0) (both true and wrong g_0)
   and exact alpha-partner equivalence check.
4. Boundary-exact 13-round extension quartet replay under a real 13-round key schedule (rounds 0
   and 11-12; NOT a full 10-round core return witness).
5. End-to-end mini pipeline check: preguess g_0 -> exact pairing -> 32-bit ciphertext collision join
   -> rounds 12 & 11 DDT-intersection filtering -> true (g_0, g_11, g_12) hit verification
   -> backward key schedule recovery (Q_9..Q_12 -> Q_0..Q_3 -> master key).
6. Empirical sanity check on random 32-bit masked quartets for round-12 DDT support rate.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

# Default Splight constants (matching Splight_implement/implement_py/enc.py)
BUILTIN_SBOX = [
    0xA, 0xD, 0xC, 0xF,
    0x9, 0xE, 0x1, 0x0,
    0x7, 0x2, 0x5, 0x4,
    0x3, 0x6, 0xB, 0x8,
]
BUILTIN_MATRIX = (
    (1, 0, 1, 1),
    (1, 0, 0, 0),
    (0, 1, 1, 0),
    (1, 0, 1, 0),
)

# 10-round (3,4,3) SK distinguisher core boundaries (from 3-4-3_636.json)
ALPHA_HEX = "2000000022020200"
DELTA_HEX = "0020020000002000"

# 13-round (1+10+2) key positions and fixed mask coordinates
I0 = (0, 1, 2, 3, 6)
I11 = (0, 2, 3, 6)
I12 = (0, 1, 2, 3, 4, 5, 6, 7)
PLAIN_FIXED_XR0 = (4, 5, 7)
CIPHER_FIXED_XR13_ZERO = (3, 5, 7)
AUTO_ZERO_R0 = (4, 5, 7)
AUTO_ZERO_R11 = (1, 4, 5, 7)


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


def rot_right(x: Sequence[int], s: int) -> List[int]:
    s %= len(x)
    return list(x[-s:]) + list(x[:-s]) if s else list(x)


class SplightCipher:
    def __init__(self, enc_py_path: Optional[Path] = None) -> None:
        self.source = "builtin_fallback (matching enc.py)"
        self.sbox = BUILTIN_SBOX[:]
        self.round_shift = 2
        self.key_shift = 1
        self.key_sbox_positions = (3, 7)
        self.round_const_bits = 5
        self.round_const_start = 0
        self.matrix = BUILTIN_MATRIX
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
                    self.matrix = tuple(tuple(r) for r in params.matrix)
                    self.source = f"loaded_from:{cand}"
                    break

        self.inv_sbox = [0] * 16
        for x, y in enumerate(self.sbox):
            self.inv_sbox[y] = x

        self.ddt: List[List[List[int]]] = [[[] for _ in range(16)] for _ in range(16)]
        for x in range(16):
            sx = self.sbox[x]
            for dx in range(16):
                self.ddt[dx][sx ^ self.sbox[x ^ dx]].append(x)

    def s_layer(self, x: Sequence[int]) -> List[int]:
        return [self.sbox[v] for v in x]

    def linear_layer(self, x: Sequence[int]) -> List[int]:
        out: List[int] = []
        for i in range(0, len(x), 4):
            x0, x1, x2, x3 = x[i:i + 4]
            t = x0 ^ x2
            out.extend([(t ^ x3) & 0xF, x0 & 0xF, (x1 ^ x2) & 0xF, t & 0xF])
        return out

    def h_layer(self, x: Sequence[int]) -> List[int]:
        return self.linear_layer(self.s_layer(x))

    def round_function(self, left: Sequence[int], rk: Sequence[int]) -> List[int]:
        return self.s_layer(xor_nibbles(self.h_layer(left), rk))

    def round_const(self, round_index: int) -> List[int]:
        val = (self.round_const_start + round_index) & ((1 << self.round_const_bits) - 1)
        return [(val >> (4 * (7 - i))) & 0xF for i in range(8)]

    def key_core(self, k0: Sequence[int]) -> List[int]:
        y = list(k0)
        for pos in self.key_sbox_positions:
            y[pos] = self.sbox[y[pos]]
        return rot_left(y, self.key_shift)

    def key_schedule(self, mk_hex: str, rounds: int = 13) -> List[List[int]]:
        key = hex_to_nibbles(mk_hex, 32)
        k0, k1, k2, k3 = key[0:8], key[8:16], key[16:24], key[24:32]
        rks: List[List[int]] = []
        for r in range(rounds):
            c = self.round_const(r)
            new_k0 = xor_nibbles(xor_nibbles(self.key_core(k0), k1), c)
            k0, k1, k2, k3 = new_k0, k2, k3, k0
            rks.append(k0)
        return rks

    def inv_key_step(self, q_i: Sequence[int], q_im1: Sequence[int], i: int) -> List[int]:
        return xor_nibbles(xor_nibbles(q_i, self.key_core(q_im1)), self.round_const(i))

    def recover_master_key_from_q0_q3(
        self, q0: Sequence[int], q1: Sequence[int], q2: Sequence[int], q3: Sequence[int]
    ) -> List[int]:
        u0 = xor_nibbles(xor_nibbles(q3, self.key_core(q2)), self.round_const(3))
        v0 = xor_nibbles(xor_nibbles(q0, self.key_core(u0)), self.round_const(0))
        w0 = xor_nibbles(xor_nibbles(q1, self.key_core(q0)), self.round_const(1))
        t0 = xor_nibbles(xor_nibbles(q2, self.key_core(q1)), self.round_const(2))
        return u0 + v0 + w0 + t0

    def enc_range(self, state: Sequence[int], rks: Sequence[Sequence[int]], start: int, nrounds: int) -> List[int]:
        l, r = list(state[:8]), list(state[8:])
        for i in range(start, start + nrounds):
            nl = rot_left(xor_nibbles(self.round_function(l, rks[i]), r), self.round_shift)
            l, r = nl, l
        return l + r

    def dec_range(self, state: Sequence[int], rks: Sequence[Sequence[int]], start_after: int, nrounds: int) -> List[int]:
        l, r = list(state[:8]), list(state[8:])
        for i in range(start_after - 1, start_after - 1 - nrounds, -1):
            pl = r
            pr = xor_nibbles(self.round_function(pl, rks[i]), rot_right(l, self.round_shift))
            l, r = pl, pr
        return l + r

    def encrypt_block_test(self, pt_hex: str, mk_hex: str) -> str:
        if self._enc_mod is not None:
            return self._enc_mod.encrypt_block(pt_hex, mk_hex, self._params)
        rks = self.key_schedule(mk_hex, 32)
        st = self.enc_range(hex_to_nibbles(pt_hex, 16), rks, 0, 32)
        return nibbles_to_hex(st[8:] + st[:8])


def active_after_linear(active_in: Sequence[int]) -> List[int]:
    out = [0] * 8
    for base in (0, 4):
        x0, x1, x2, x3 = active_in[base:base + 4]
        out[base + 0] = int(bool(x0 or x2 or x3))
        out[base + 1] = int(bool(x0))
        out[base + 2] = int(bool(x1 or x2))
        out[base + 3] = int(bool(x0 or x2))
    return out


def pattern_str(fixed_vals: Sequence[Optional[int]]) -> str:
    return "".join("*" if v is None else f"{v:X}" for v in fixed_vals)


def verify_masks(cipher: SplightCipher) -> Dict:
    alpha = hex_to_nibbles(ALPHA_HEX, 16)
    delta = hex_to_nibbles(DELTA_HEX, 16)
    alpha_l, alpha_r = alpha[:8], alpha[8:]
    delta_l, delta_r = delta[:8], delta[8:]

    # Backward round 0: X1 = (alpha_l, alpha_r) -> X0
    dxl0 = alpha_r[:]
    l0_act = active_after_linear([int(v != 0) for v in dxl0])
    shi_inv_al = rot_right(alpha_l, cipher.round_shift)
    dxr0_pattern: List[Optional[int]] = [
        None if l0_act[j] else shi_inv_al[j] for j in range(8)
    ]
    i0_actual = tuple(j for j, a in enumerate(l0_act) if a)
    auto_zero_r0_actual = tuple(j for j in range(8) if not l0_act[j] and shi_inv_al[j] == 0)
    tb_target = [shi_inv_al[j] for j in i0_actual]

    assert i0_actual == I0
    assert auto_zero_r0_actual == AUTO_ZERO_R0
    assert pattern_str(dxr0_pattern) == "****00*0"
    assert nibbles_to_hex(tb_target) == "00200"

    # Forward round 11: X11 = (delta_l, delta_r) -> X12
    l11_act = active_after_linear([int(v != 0) for v in delta_l])
    z11_xor_dr: List[Optional[int]] = [
        None if l11_act[j] else delta_r[j] for j in range(8)
    ]
    dxl12_pattern = rot_left(z11_xor_dr, cipher.round_shift)
    dxr12_pattern: List[Optional[int]] = list(delta_l)

    # Forward round 12: X12 -> X13
    dxl12_act = [int(v is None or v != 0) for v in dxl12_pattern]
    l12_act = active_after_linear(dxl12_act)
    dxr13_pattern = dxl12_pattern[:]
    dxl13_pattern: List[Optional[int]] = [
        None if (l12_act[j] or dxr12_pattern[j] != 0) else 0
        for j in range(8)
    ]
    i11_actual = tuple(j for j, a in enumerate(l11_act) if a)
    i12_actual = tuple(j for j, a in enumerate(l12_act) if a)

    # Automatic 0->0 positions at round 11 given dXr13 matches dxr13_pattern
    b11_pattern: List[Optional[int]] = []
    dxr13_rr = rot_right(dxr13_pattern, cipher.round_shift)
    for j in range(8):
        if dxr13_rr[j] is None:
            b11_pattern.append(None)
        else:
            b11_pattern.append(dxr13_rr[j] ^ delta_r[j])
    auto_zero_r11_actual = tuple(
        j for j in range(8) if not l11_act[j] and b11_pattern[j] == 0
    )

    assert i11_actual == I11
    assert i12_actual == I12
    assert auto_zero_r11_actual == AUTO_ZERO_R11
    assert pattern_str(dxr13_pattern) == "**20*0*0"
    assert pattern_str(dxl13_pattern) == "********"

    return {
        "status": "PASS",
        "alpha": ALPHA_HEX,
        "delta": DELTA_HEX,
        "dXl0": nibbles_to_hex(dxl0),
        "dXr0_mask": pattern_str(dxr0_pattern),
        "dXl13_mask": pattern_str(dxl13_pattern),
        "dXr13_mask": pattern_str(dxr13_pattern),
        "r_b_bits": sum(v is None for v in dxr0_pattern) * 4,
        "r_f_bits": (sum(v is None for v in dxl13_pattern) + sum(v is None for v in dxr13_pattern)) * 4,
        "I_0": list(i0_actual),
        "I_11": list(i11_actual),
        "I_12": list(i12_actual),
        "m_b_bits": len(i0_actual) * 4,
        "m_f_bits": (len(i11_actual) + len(i12_actual)) * 4,
        "total_subkey_bits": (len(i0_actual) + len(i11_actual) + len(i12_actual)) * 4,
        "tau0_target_hex": nibbles_to_hex(tb_target),
        "pi_f_target_hex": "2000",
        "auto_zero_round_0": list(auto_zero_r0_actual),
        "auto_zero_round_11": list(auto_zero_r11_actual),
        "round_0_sbox_per_record": len(i0_actual),
    }


def tau0_tag(cipher: SplightCipher, pt: Sequence[int], g0: Sequence[int]) -> int:
    """Compute 20-bit integer tag tau_0(P; g_0) on I_0 = (0,1,2,3,6)."""
    l0 = cipher.h_layer(pt[:8])
    xr0 = pt[8:]
    tag = 0
    for idx, j in enumerate(I0):
        nib = cipher.sbox[l0[j] ^ g0[idx]] ^ xr0[j]
        tag = (tag << 4) | nib
    return tag


def verify_tau0_full_bijection(cipher: SplightCipher, rng: random.Random) -> Dict:
    alpha = hex_to_nibbles(ALPHA_HEX, 16)
    alpha_r = alpha[8:]
    tb_int = 0x00200

    mk_hex = nibbles_to_hex([rng.randrange(16) for _ in range(32)])
    rks = cipher.key_schedule(mk_hex, 13)
    g0_true = [rks[0][j] for j in I0]
    g0_wrong = [g0_true[0] ^ 0x5, g0_true[1] ^ 0xA, g0_true[2], g0_true[3] ^ 0x3, g0_true[4] ^ 0x9]

    xl0_a = [rng.randrange(16) for _ in range(8)]
    xl0_b = xor_nibbles(xl0_a, alpha_r)
    fixed_xr0 = {j: rng.randrange(16) for j in PLAIN_FIXED_XR0}

    l0_a = cipher.h_layer(xl0_a)
    l0_b = cipher.h_layer(xl0_b)
    sl_a_true = [cipher.sbox[l0_a[j] ^ g0_true[idx]] for idx, j in enumerate(I0)]
    sl_b_true = [cipher.sbox[l0_b[j] ^ g0_true[idx]] for idx, j in enumerate(I0)]
    sl_a_wrong = [cipher.sbox[l0_a[j] ^ g0_wrong[idx]] for idx, j in enumerate(I0)]

    base_a_true = (
        (sl_a_true[0] << 16) | (sl_a_true[1] << 12) | (sl_a_true[2] << 8)
        | (sl_a_true[3] << 4) | sl_a_true[4]
    )
    base_b_true = (
        (sl_b_true[0] << 16) | (sl_b_true[1] << 12) | (sl_b_true[2] << 8)
        | (sl_b_true[3] << 4) | sl_b_true[4]
    )
    base_a_wrong = (
        (sl_a_wrong[0] << 16) | (sl_a_wrong[1] << 12) | (sl_a_wrong[2] << 8)
        | (sl_a_wrong[3] << 4) | sl_a_wrong[4]
    )

    seen_true = bytearray(1 << 20)
    seen_wrong = bytearray(1 << 20)
    for x in range(1 << 20):
        seen_true[base_a_true ^ x] = 1
        seen_wrong[base_a_wrong ^ x] = 1
    assert sum(seen_true) == (1 << 20)
    assert sum(seen_wrong) == (1 << 20)

    checked_pairs = 0
    for _ in range(2000):
        x_a = rng.randrange(1 << 20)
        tag_a = base_a_true ^ x_a
        tag_b_target = tag_a ^ tb_int
        x_b = tag_b_target ^ base_b_true

        xr0_a = [0] * 8
        xr0_b = [0] * 8
        for j, v in fixed_xr0.items():
            xr0_a[j] = v
            xr0_b[j] = v
        for idx, j in enumerate(I0):
            shift = 4 * (4 - idx)
            xr0_a[j] = (x_a >> shift) & 0xF
            xr0_b[j] = (x_b >> shift) & 0xF
        pa = xl0_a + xr0_a
        pb = xl0_b + xr0_b
        assert tau0_tag(cipher, pa, g0_true) ^ tau0_tag(cipher, pb, g0_true) == tb_int
        x1_a = cipher.enc_range(pa, rks, 0, 1)
        x1_b = cipher.enc_range(pb, rks, 0, 1)
        assert xor_nibbles(x1_a, x1_b) == alpha
        checked_pairs += 1

    nonmatch_rejected = 0
    for _ in range(500):
        x_a = rng.randrange(1 << 20)
        x_b = rng.randrange(1 << 20)
        if (base_a_true ^ x_a) ^ (base_b_true ^ x_b) == tb_int:
            x_b ^= 1
        xr0_a = [0] * 8
        xr0_b = [0] * 8
        for j, v in fixed_xr0.items():
            xr0_a[j] = v
            xr0_b[j] = v
        for idx, j in enumerate(I0):
            shift = 4 * (4 - idx)
            xr0_a[j] = (x_a >> shift) & 0xF
            xr0_b[j] = (x_b >> shift) & 0xF
        x1_a = cipher.enc_range(xl0_a + xr0_a, rks, 0, 1)
        x1_b = cipher.enc_range(xl0_b + xr0_b, rks, 0, 1)
        assert xor_nibbles(x1_a, x1_b) != alpha
        nonmatch_rejected += 1

    return {
        "status": "PASS",
        "structure_size": 1 << 20,
        "true_g0_unique_tags": 1 << 20,
        "wrong_g0_unique_tags": 1 << 20,
        "exact_alpha_pairs_verified": checked_pairs,
        "mismatched_pairs_rejected": nonmatch_rejected,
        "sample_master_key": mk_hex,
        "sample_g0_true": nibbles_to_hex(g0_true),
    }


def compatible_keys_intersection(
    cipher: SplightCipher,
    l_a: Sequence[int],
    l_b: Sequence[int],
    l_c: Sequence[int],
    l_d: Sequence[int],
    b_ac: Sequence[int],
    b_bd: Sequence[int],
    pos_list: Sequence[int],
) -> List[Tuple[int, ...]]:
    opts_per_pos: List[List[int]] = []
    for j in pos_list:
        xs_ac = cipher.ddt[l_a[j] ^ l_c[j]][b_ac[j]]
        if not xs_ac:
            return []
        xs_bd = cipher.ddt[l_b[j] ^ l_d[j]][b_bd[j]]
        if not xs_bd:
            return []
        ks_ac = {x ^ l_a[j] for x in xs_ac}
        ks_bd = {x ^ l_b[j] for x in xs_bd}
        inter = sorted(ks_ac & ks_bd)
        if not inter:
            return []
        opts_per_pos.append(inter)
    combos: List[Tuple[int, ...]] = [()]
    for opts in opts_per_pos:
        combos = [c + (k,) for c in combos for k in opts]
    return combos


def pi_f_tag(cipher_state: Sequence[int]) -> int:
    xr13 = cipher_state[8:]
    return (xr13[2] << 12) | (xr13[3] << 8) | (xr13[5] << 4) | xr13[7]


def filter_ciphertext_rounds_12_11(
    cipher: SplightCipher,
    ca: Sequence[int],
    cb: Sequence[int],
    cc: Sequence[int],
    cd: Sequence[int],
    assert_auto_zero: bool = True,
) -> Tuple[List[Tuple[Tuple[int, ...], Tuple[int, ...]]], int]:
    """Return (surviving (g11, g12) tuples, count of surviving g12 candidates)."""
    delta = hex_to_nibbles(DELTA_HEX, 16)
    delta_l, delta_r = delta[:8], delta[8:]

    for u, v in ((ca, cc), (cb, cd)):
        if (pi_f_tag(u) ^ pi_f_tag(v)) != 0x2000:
            return [], 0

    l12_a = cipher.h_layer(ca[8:])
    l12_b = cipher.h_layer(cb[8:])
    l12_c = cipher.h_layer(cc[8:])
    l12_d = cipher.h_layer(cd[8:])
    b12_ac = xor_nibbles(rot_right(xor_nibbles(ca[:8], cc[:8]), cipher.round_shift), delta_l)
    b12_bd = xor_nibbles(rot_right(xor_nibbles(cb[:8], cd[:8]), cipher.round_shift), delta_l)

    g12_list = compatible_keys_intersection(cipher, l12_a, l12_b, l12_c, l12_d, b12_ac, b12_bd, I12)
    if not g12_list:
        return [], 0

    valid: List[Tuple[Tuple[int, ...], Tuple[int, ...]]] = []
    for g12 in g12_list:
        xr12_a = xor_nibbles(cipher.round_function(ca[8:], g12), rot_right(ca[:8], cipher.round_shift))
        xr12_b = xor_nibbles(cipher.round_function(cb[8:], g12), rot_right(cb[:8], cipher.round_shift))
        xr12_c = xor_nibbles(cipher.round_function(cc[8:], g12), rot_right(cc[:8], cipher.round_shift))
        xr12_d = xor_nibbles(cipher.round_function(cd[8:], g12), rot_right(cd[:8], cipher.round_shift))
        assert xor_nibbles(xr12_a, xr12_c) == delta_l
        assert xor_nibbles(xr12_b, xr12_d) == delta_l

        l11_a = cipher.h_layer(xr12_a)
        l11_b = cipher.h_layer(xr12_b)
        l11_c = cipher.h_layer(xr12_c)
        l11_d = cipher.h_layer(xr12_d)
        b11_ac = xor_nibbles(rot_right(xor_nibbles(ca[8:], cc[8:]), cipher.round_shift), delta_r)
        b11_bd = xor_nibbles(rot_right(xor_nibbles(cb[8:], cd[8:]), cipher.round_shift), delta_r)

        if assert_auto_zero:
            for pos in AUTO_ZERO_R11:
                assert (l11_a[pos] ^ l11_c[pos]) == 0 and b11_ac[pos] == 0
                assert (l11_b[pos] ^ l11_d[pos]) == 0 and b11_bd[pos] == 0

        g11_list = compatible_keys_intersection(cipher, l11_a, l11_b, l11_c, l11_d, b11_ac, b11_bd, I11)
        for g11 in g11_list:
            rk11_full = [0] * 8
            for idx, j in enumerate(I11):
                rk11_full[j] = g11[idx]
            xr11_a = xor_nibbles(cipher.round_function(xr12_a, rk11_full), rot_right(ca[8:], cipher.round_shift))
            xr11_c = xor_nibbles(cipher.round_function(xr12_c, rk11_full), rot_right(cc[8:], cipher.round_shift))
            xr11_b = xor_nibbles(cipher.round_function(xr12_b, rk11_full), rot_right(cb[8:], cipher.round_shift))
            xr11_d = xor_nibbles(cipher.round_function(xr12_d, rk11_full), rot_right(cd[8:], cipher.round_shift))
            assert xor_nibbles(xr11_a, xr11_c) == delta_r
            assert xor_nibbles(xr11_b, xr11_d) == delta_r
            valid.append((g11, g12))

    return valid, len(g12_list)


def verify_extension_replay_and_mini_pipeline(cipher: SplightCipher, rng: random.Random) -> Dict:
    alpha = hex_to_nibbles(ALPHA_HEX, 16)
    delta = hex_to_nibbles(DELTA_HEX, 16)
    tb_int = 0x00200
    tf_int = 0x2000

    trials_passed = 0
    sample_record: Optional[Dict] = None

    for t in range(10):
        mk_hex = nibbles_to_hex([rng.randrange(16) for _ in range(32)])
        rks = cipher.key_schedule(mk_hex, 13)
        g0_true = tuple(rks[0][j] for j in I0)
        g11_true = tuple(rks[11][j] for j in I11)
        g12_true = tuple(rks[12][j] for j in I12)

        # Boundary-exact quartet on rounds 0 & 11-12 (NOT a full 10-round core return witness)
        x1_a = [rng.randrange(16) for _ in range(16)]
        x1_b = xor_nibbles(x1_a, alpha)
        x1_c = [rng.randrange(16) for _ in range(16)]
        x1_d = xor_nibbles(x1_c, alpha)

        x11_a = [rng.randrange(16) for _ in range(16)]
        x11_c = xor_nibbles(x11_a, delta)
        x11_b = [rng.randrange(16) for _ in range(16)]
        x11_d = xor_nibbles(x11_b, delta)

        pa, pb, pc, pd = [cipher.dec_range(x, rks, 1, 1) for x in (x1_a, x1_b, x1_c, x1_d)]
        ca, cb, cc, cd = [cipher.enc_range(x, rks, 11, 2) for x in (x11_a, x11_b, x11_c, x11_d)]

        # Step 2: preguess g0_true -> exact pairing via tau_0
        assert (tau0_tag(cipher, pa, g0_true) ^ tau0_tag(cipher, pb, g0_true)) == tb_int
        assert (tau0_tag(cipher, pc, g0_true) ^ tau0_tag(cipher, pd, g0_true)) == tb_int

        # Step 3: 32-bit ciphertext collision key match
        sig_ab = (pi_f_tag(ca), pi_f_tag(cb))
        sig_cd = (pi_f_tag(cc) ^ tf_int, pi_f_tag(cd) ^ tf_int)
        assert sig_ab == sig_cd

        # Step 4: rounds 12 & 11 DDT intersection filtering
        cands, g12_surv = filter_ciphertext_rounds_12_11(cipher, ca, cb, cc, cd)
        assert (g11_true, g12_true) in cands

        # Step 5: backward key schedule recovery Q_9..Q_12 -> Q_0..Q_3 -> MK
        qs: Dict[int, List[int]] = {i: list(rks[i]) for i in (9, 10, 11, 12)}
        for i in range(12, 3, -1):
            qs[i - 4] = cipher.inv_key_step(qs[i], qs[i - 1], i)
        for i in range(9):
            assert qs[i] == rks[i]
        rec_mk = nibbles_to_hex(cipher.recover_master_key_from_q0_q3(qs[0], qs[1], qs[2], qs[3]))
        assert rec_mk == mk_hex

        trials_passed += 1
        if t == 0:
            sample_record = {
                "master_key": mk_hex,
                "g0_true_hex": nibbles_to_hex(g0_true),
                "g11_true_hex": nibbles_to_hex(g11_true),
                "g12_true_hex": nibbles_to_hex(g12_true),
                "P_a": nibbles_to_hex(pa),
                "P_b": nibbles_to_hex(pb),
                "P_c": nibbles_to_hex(pc),
                "P_d": nibbles_to_hex(pd),
                "X13_a": nibbles_to_hex(ca),
                "X13_b": nibbles_to_hex(cb),
                "X13_c": nibbles_to_hex(cc),
                "X13_d": nibbles_to_hex(cd),
                "surviving_g12_count": g12_surv,
                "surviving_g11_g12_count": len(cands),
                "recovered_master_key_match": True,
            }

    return {
        "status": "PASS",
        "scope_note": (
            "Boundary-exact quartet replay covers extension rounds 0 and 11-12 under a real "
            "13-round master key schedule; it does NOT constitute a full 10-round core return witness."
        ),
        "trials_passed": trials_passed,
        "sample_trial": sample_record,
    }


def verify_empirical_filter_rate(cipher: SplightCipher, rng: random.Random, samples: int = 20000) -> Dict:
    """Measure round-12 DDT support rate on random 32-bit masked quartets."""
    delta_l = hex_to_nibbles(DELTA_HEX, 16)[:8]
    single_edge_r12_pass = 0
    dual_edge_r12_pass = 0
    dual_edge_r12_r11_pass = 0
    for _ in range(samples):
        ca = [rng.randrange(16) for _ in range(16)]
        cb = [rng.randrange(16) for _ in range(16)]
        cc = [rng.randrange(16) for _ in range(16)]
        cd = [rng.randrange(16) for _ in range(16)]
        for u, v in ((ca, cc), (cb, cd)):
            v[8 + 2] = u[8 + 2] ^ 2
            for pos in CIPHER_FIXED_XR13_ZERO:
                v[8 + pos] = u[8 + pos]

        l12_a = cipher.h_layer(ca[8:])
        l12_c = cipher.h_layer(cc[8:])
        b12_ac = xor_nibbles(rot_right(xor_nibbles(ca[:8], cc[:8]), cipher.round_shift), delta_l)
        if all(cipher.ddt[l12_a[j] ^ l12_c[j]][b12_ac[j]] for j in I12):
            single_edge_r12_pass += 1

        cands, g12_surv = filter_ciphertext_rounds_12_11(cipher, ca, cb, cc, cd)
        if g12_surv > 0:
            dual_edge_r12_pass += 1
        if cands:
            dual_edge_r12_r11_pass += 1

    return {
        "samples": samples,
        "single_edge_r12_ddt_pass_count": single_edge_r12_pass,
        "single_edge_r12_ddt_pass_rate": single_edge_r12_pass / samples,
        "dual_edge_r12_g12_survive_count": dual_edge_r12_pass,
        "dual_edge_r12_r11_survive_count": dual_edge_r12_r11_pass,
        "reference_note": (
            "Splight S-box DDT nonzero fractions: (96/240)^8 = 0.4^8 ≈ 0.000655 (dx != 0), "
            "(97/256)^8 ≈ 0.000425 (uniform dx, dy). Dual-edge expected surviving (g11, g12) "
            "per masked quartet is 2^(48-96) = 2^-48."
        ),
    }


def verify_optional_343_json(cipher: SplightCipher, json_path: Optional[Path]) -> Dict:
    if json_path is None or not json_path.is_file():
        return {"status": "SKIPPED", "reason": "3-4-3_636.json not provided or not found"}
    data = json.loads(json_path.read_text(encoding="utf-8"))
    tp = data["exact_summary"]["truncated_paths"][0]
    for side, nrounds in (("upper", 3), ("lower", 3)):
        acc = tp[side]["accepted"]
        w = acc["witness"]
        rks = cipher.key_schedule(w["master_key"], 16)
        offset = acc["round_offset"]
        out_a = nibbles_to_hex(cipher.enc_range(hex_to_nibbles(w["state_A_0"], 16), rks, offset, nrounds))
        out_b = nibbles_to_hex(cipher.enc_range(hex_to_nibbles(w["state_B_0"], 16), rks, offset, nrounds))
        assert out_a == w["state_A_final"].upper()
        assert out_b == w["state_B_final"].upper()
    assert data["diff_upper_trail"]["x_0"].upper() == ALPHA_HEX
    assert data["diff_lower_trail"]["x_3"].upper() == DELTA_HEX
    return {"status": "PASS", "path": str(json_path), "alpha_match": True, "delta_match": True}


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify SK 13-round (1+10+2) Rectangle attack components.")
    parser.add_argument("--enc-py", type=Path, default=None, help="Optional path to Splight enc.py")
    parser.add_argument("--dist-json", type=Path, default=None, help="Optional path to 3-4-3_636.json")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "results" / "sk13_1_10_2_verify.json",
        help="Output JSON report path",
    )
    parser.add_argument("--seed", type=int, default=20261222)
    args = parser.parse_args()

    cipher = SplightCipher(args.enc_py)
    rng = random.Random(args.seed)

    tv_ct = cipher.encrypt_block_test("0123456789ABCDEF", "0123456789ABCDEF0123456789ABCDEF")
    assert tv_ct == "1A6CC67730856F30", f"Test vector mismatch: {tv_ct}"

    report = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "cipher": "Splight",
            "attack_rounds": "1+10+2=13",
            "setting": "SK (single-key, preguess m_b=20 bits)",
            "cipher_source": cipher.source,
            "round_constant_convention": "c_i = i mod 32 (i=0..12)",
            "seed": args.seed,
        },
        "enc_test_vector": {"status": "PASS", "ciphertext": tv_ct},
        "distinguisher_json_check": verify_optional_343_json(cipher, args.dist_json),
        "mask_and_positions": verify_masks(cipher),
        "tau0_bijection_check": verify_tau0_full_bijection(cipher, rng),
        "extension_replay_and_key_recovery": verify_extension_replay_and_mini_pipeline(cipher, rng),
        "empirical_filter_sanity": verify_empirical_filter_rate(cipher, rng, samples=20000),
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[PASS] Saved verification report to: {args.out}")
    print(json.dumps({
        "cipher_source": report["metadata"]["cipher_source"],
        "r_b_bits": report["mask_and_positions"]["r_b_bits"],
        "r_f_bits": report["mask_and_positions"]["r_f_bits"],
        "I_0": report["mask_and_positions"]["I_0"],
        "I_11": report["mask_and_positions"]["I_11"],
        "I_12": report["mask_and_positions"]["I_12"],
        "tau0_full_2p20": report["tau0_bijection_check"]["status"],
        "replay_trials_passed": report["extension_replay_and_key_recovery"]["trials_passed"],
        "single_edge_r12_pass_rate": round(report["empirical_filter_sanity"]["single_edge_r12_ddt_pass_rate"], 6),
        "dual_edge_r12_survive": report["empirical_filter_sanity"]["dual_edge_r12_g12_survive_count"],
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
