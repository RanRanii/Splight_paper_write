
"""
Verify Splight RK 22-round (2+18+2, COPT-new path) Rectangle key recovery components.

Checks performed (pure Python 3, zero external dependencies):
1. Primitive self-test against enc.py test vector (1A6CC67730856F30).
2. Optimal 128-bit master key differential pair (Delta K, Nabla K) orbit alignment with
   F_0 projection (02008202, 48A2410C) and core-entrance state diff (Delta kappa, Nabla kappa).
   Optional --rk-json hook records presence and top-level keys of copt_new_8-2-8.json.
3. Real 4-key witness search & replay under Phi_2 + extension round-key differentials
   (Delta RK_0, Delta RK_1, Nabla RK_17[2,6]=(8,0), Nabla RK_20, Nabla RK_21 with
   eta_2 in {0,6,A,E}).
4. Exact extension mask propagation (r_b=32, r_f=40, t_f=000020) and data-path S-box
   operation counts (r21=60, r20=28, r0=56, r1=24; single signature=22).
5. 64-bit bijective signature encode/decode roundtrip (both C->sig->C and sig->C->sig) and
   exact equivalence: sigma_u(C^(u);gamma_u) ^ sigma_v(C^(v);gamma_v) == beta <=> dX_20 == delta,
   including adversarial pairs passing pi_f and round 21 but failing round 20.
6. Mini-dataset equivalence check confirming Count_opt(g) == Count_base(g) over a pool of
   realizable/perturbed projections (boundary-exact extension quartets + masked random quartets;
   NOT full 18-round core return witnesses).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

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

# 18-round (8,2,8) COPT-new RK distinguisher core parameters (2+18+2=22)
ALPHA_HEX = "0000000002000000"
DELTA_HEX = "0020000000000002"
DKAPPA_HEX = "00000020000002000000200000020000"
NKAPPA_HEX = "00C0004000000C004000800000020006"

# Optimal pair from f0_exact_count.json (N_Gamma_f(F_0) = 768)
DK_OPT_HEX = "00002000000000000080002000000200"
NK_OPT_HEX = "40008000000A00020040001000000C00"
DK_F0_HEX = "02008202"
NK_F0_HEX = "48A2410C"

# Extension round-key differentials
DRK0_HEX = "00020000"
DRK1_HEX = "00000020"
NRK20_HEX = "00020000"
ETA2_ALLOWED = (0x0, 0x6, 0xA, 0xE)

# Target round-key positions per track (18 nibbles = 72 bits)
I0 = (0, 2, 3, 4, 6, 7)
I1 = (2, 6)
I20 = (0, 2, 3)
I21 = (0, 1, 2, 3, 4, 6, 7)

# pi_f(C) extracts Xl_22[3], Xr_22[2,3,4,5,7] (24 bits), target t_f = 000020
PI_F_XL22 = (3,)
PI_F_XR22 = (2, 3, 4, 5, 7)
TF_HEX = "000020"

# Linear layer H(x) = L(S(x)) input dependencies per output nibble
L_DEPS: Tuple[Tuple[int, ...], ...] = (
    (0, 2, 3), (0,), (1, 2), (0, 2),
    (4, 6, 7), (4,), (5, 6), (4, 6),
)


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


def nibbles_to_int(x: Sequence[int]) -> int:
    val = 0
    for v in x:
        val = (val << 4) | (v & 0xF)
    return val


def int_to_nibbles(val: int, count: int) -> List[int]:
    return [(val >> (4 * (count - 1 - i))) & 0xF for i in range(count)]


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

    def key_schedule_states(
        self, mk_nibbles: Sequence[int], rounds: int = 22
    ) -> Tuple[List[List[int]], List[List[int]]]:
        k0, k1, k2, k3 = (
            list(mk_nibbles[0:8]),
            list(mk_nibbles[8:16]),
            list(mk_nibbles[16:24]),
            list(mk_nibbles[24:32]),
        )
        states = [k0 + k1 + k2 + k3]
        rks: List[List[int]] = []
        for r in range(rounds):
            c = self.round_const(r)
            new_k0 = xor_nibbles(xor_nibbles(self.key_core(k0), k1), c)
            k0, k1, k2, k3 = new_k0, k2, k3, k0
            states.append(k0 + k1 + k2 + k3)
            rks.append(k0)
        return states, rks

    def ks_step_state(self, st: Sequence[int], r: int) -> List[int]:
        k0, k1, k2, k3 = st[0:8], st[8:16], st[16:24], st[24:32]
        c = self.round_const(r)
        new_k0 = xor_nibbles(xor_nibbles(self.key_core(k0), k1), c)
        return list(new_k0) + list(k2) + list(k3) + list(k0)

    def ks_inv_step_state(self, st: Sequence[int], r: int) -> List[int]:
        nk0, k2, k3, k0 = st[0:8], st[8:16], st[16:24], st[24:32]
        c = self.round_const(r)
        k1 = xor_nibbles(xor_nibbles(nk0, self.key_core(k0)), c)
        return list(k0) + list(k1) + list(k2) + list(k3)

    def enc_range(
        self, state: Sequence[int], rks: Sequence[Sequence[int]], start: int, nrounds: int
    ) -> List[int]:
        l, r = list(state[:8]), list(state[8:])
        for i in range(start, start + nrounds):
            nl = rot_left(xor_nibbles(self.round_function(l, rks[i]), r), self.round_shift)
            l, r = nl, l
        return l + r

    def dec_range(
        self, state: Sequence[int], rks: Sequence[Sequence[int]], start_after: int, nrounds: int
    ) -> List[int]:
        l, r = list(state[:8]), list(state[8:])
        for i in range(start_after - 1, start_after - 1 - nrounds, -1):
            pl = r
            pr = xor_nibbles(self.round_function(pl, rks[i]), rot_right(l, self.round_shift))
            l, r = pl, pr
        return l + r

    def encrypt_block_test(self, pt_hex: str, mk_hex: str) -> str:
        if self._enc_mod is not None:
            return self._enc_mod.encrypt_block(pt_hex, mk_hex, self._params)
        _, rks = self.key_schedule_states(hex_to_nibbles(mk_hex, 32), 32)
        st = self.enc_range(hex_to_nibbles(pt_hex, 16), rks, 0, 32)
        return nibbles_to_hex(st[8:] + st[:8])


def extract_orbit_positions(round_idx: int, orbit: int) -> List[Tuple[int, int, int]]:
    return [
        (b, j, b * 8 + j)
        for b in range(4)
        for j in range(8)
        if (round_idx + b + j) % 4 == orbit
    ]


def verify_orbit_diff_alignment(cipher: SplightCipher) -> Dict:
    dk = hex_to_nibbles(DK_OPT_HEX, 32)
    nk = hex_to_nibbles(NK_OPT_HEX, 32)
    dkappa = hex_to_nibbles(DKAPPA_HEX, 32)
    nkappa = hex_to_nibbles(NKAPPA_HEX, 32)

    f0_i0 = extract_orbit_positions(0, 0)
    f0_i0_idxs = {idx for _, _, idx in f0_i0}
    assert nibbles_to_hex([dk[idx] for _, _, idx in f0_i0]) == DK_F0_HEX
    assert nibbles_to_hex([nk[idx] for _, _, idx in f0_i0]) == NK_F0_HEX
    assert all(dk[i] == 0 and nk[i] == 0 for i in range(32) if i not in f0_i0_idxs)

    f0_i2 = extract_orbit_positions(2, 0)
    f0_i2_idxs = {idx for _, _, idx in f0_i2}
    assert all(dkappa[i] == 0 and nkappa[i] == 0 for i in range(32) if i not in f0_i2_idxs)

    st1_a = cipher.ks_step_state([0] * 32, 0)
    st1_b = cipher.ks_step_state(dk, 0)
    st1_c = cipher.ks_step_state(nk, 0)
    st1_d = cipher.ks_step_state(xor_nibbles(dk, nk), 0)
    assert nibbles_to_hex(xor_nibbles(st1_a[:8], st1_b[:8])) == DRK0_HEX
    assert nibbles_to_hex(xor_nibbles(st1_c[:8], st1_d[:8])) == DRK0_HEX

    ddt2_outputs = [dy for dy in range(16) if cipher.ddt[2][dy]]
    eta_derived = sorted(dy ^ 0x8 for dy in ddt2_outputs)
    assert tuple(eta_derived) == ETA2_ALLOWED

    return {
        "status": "PASS",
        "delta_k_hex": DK_OPT_HEX,
        "nabla_k_hex": NK_OPT_HEX,
        "delta_k_f0_hex": DK_F0_HEX,
        "nabla_k_f0_hex": NK_F0_HEX,
        "delta_kappa_hex": DKAPPA_HEX,
        "nabla_kappa_hex": NKAPPA_HEX,
        "f0_positions_round_0": [[b, j] for b, j, _ in f0_i0],
        "f0_positions_round_2": [[b, j] for b, j, _ in f0_i2],
        "drk0_from_opt_diff": DRK0_HEX,
        "eta2_allowed_hex": [f"{v:X}" for v in eta_derived],
        "rk_json_diff_note": "Interior core round RK diffs (rounds 2..16) are not parsed or asserted here.",
    }


def load_optional_core_ks_info(rk_json_path: Optional[Path]) -> Dict:
    if rk_json_path is None or not rk_json_path.is_file():
        return {"status": "SKIPPED", "reason": "copt_new_8-2-8.json not provided"}
    data = json.loads(rk_json_path.read_text(encoding="utf-8"))
    return {
        "status": "LOADED",
        "path": str(rk_json_path),
        "top_keys": sorted(data.keys())[:20],
    }


def find_four_key_witnesses(
    cipher: SplightCipher, rng: random.Random, target_count: int = 8, max_trials: int = 400000
) -> Tuple[List[Dict], Dict]:
    """
    Search for concrete 4-key witnesses under DK_OPT/NK_OPT satisfying:
      - Phi_2(a)^Phi_2(b) = Phi_2(c)^Phi_2(d) = Delta kappa
      - Phi_2(a)^Phi_2(c) = Phi_2(b)^Phi_2(d) = Nabla kappa
      - dRK_0 = 00020000, dRK_1 = 00000020 on (a,b),(c,d)
      - nRK_17[2]=8, nRK_17[6]=0, nRK_20 = 00020000, nRK_21 = (0,0,eta_2,0,0,0,0,0)
        with eta_2 in {0,6,A,E} on (a,c),(b,d).
    """
    S = cipher.sbox
    dk = hex_to_nibbles(DK_OPT_HEX, 32)
    nk = hex_to_nibbles(NK_OPT_HEX, 32)
    dkappa = hex_to_nibbles(DKAPPA_HEX, 32)
    nkappa = hex_to_nibbles(NKAPPA_HEX, 32)
    drk0 = hex_to_nibbles(DRK0_HEX, 8)
    drk1 = hex_to_nibbles(DRK1_HEX, 8)
    nrk20 = hex_to_nibbles(NRK20_HEX, 8)

    def f0_step_one(st: Tuple[int, ...], r: int) -> Tuple[int, ...]:
        a0, a1, b0, b1, c0, c1, d0, d1 = st
        rm = r & 3
        if rm == 1:
            na0 = S[a0] ^ b0
            na1 = S[a1] ^ b1 ^ ((r >> 4) & 0xF)
        elif rm == 0:
            na0 = a1 ^ b0
            na1 = a0 ^ b1 ^ (r & 0xF)
        else:
            na0 = a0 ^ b0
            na1 = a1 ^ b1
        return (na0, na1, c0, c1, d0, d1, a0, a1)

    def extract_f0(s: Sequence[int], r: int) -> Tuple[int, ...]:
        res: List[int] = []
        for b in range(4):
            j0 = (0 - r - b) % 4
            res.append(s[b * 8 + j0])
            res.append(s[b * 8 + j0 + 4])
        return tuple(res)

    s1_0 = cipher.ks_step_state([0] * 32, 0)
    s1_b = cipher.ks_step_state(dk, 0)
    s1_c = cipher.ks_step_state(nk, 0)
    s1_d = cipher.ks_step_state(xor_nibbles(dk, nk), 0)
    df1_ab = tuple(x ^ y for x, y in zip(extract_f0(s1_0, 1), extract_f0(s1_b, 1)))
    df1_ac = tuple(x ^ y for x, y in zip(extract_f0(s1_0, 1), extract_f0(s1_c, 1)))
    df1_ad = tuple(x ^ y for x, y in zip(extract_f0(s1_0, 1), extract_f0(s1_d, 1)))

    x3_opts = tuple(cipher.ddt[2][8])
    x7_opts = tuple(cipher.ddt[6][5])
    eta_set = set(ETA2_ALLOWED)

    witnesses: List[Dict] = []
    eta_seen: Set[int] = set()
    diff_eta_found = False

    for _ in range(max_trials):
        a0 = rng.choice(x3_opts)
        a1 = rng.choice(x7_opts)
        rest = tuple(rng.randrange(16) for _ in range(6))
        sa = (a0, a1) + rest
        sb = tuple(x ^ y for x, y in zip(sa, df1_ab))
        sc = tuple(x ^ y for x, y in zip(sa, df1_ac))
        sd = tuple(x ^ y for x, y in zip(sa, df1_ad))

        ok = True
        eta_ac = -1
        eta_bd = -1
        for r in range(1, 22):
            sa = f0_step_one(sa, r)
            sb = f0_step_one(sb, r)
            sc = f0_step_one(sc, r)
            sd = f0_step_one(sd, r)
            if r == 17:
                if (sa[0] ^ sc[0]) != 8 or sa[1] != sc[1] or (sb[0] ^ sd[0]) != 8 or sb[1] != sd[1]:
                    ok = False
                    break
            elif r == 20:
                if (sa[0] ^ sc[0]) != 2 or sa[1] != sc[1] or (sb[0] ^ sd[0]) != 2 or sb[1] != sd[1]:
                    ok = False
                    break
            elif r == 21:
                eta_ac = sa[0] ^ sc[0]
                eta_bd = sb[0] ^ sd[0]
                if sa[1] != sc[1] or sb[1] != sd[1] or eta_ac not in eta_set or eta_bd not in eta_set:
                    ok = False
                    break
        if not ok:
            continue

        st1_full = [rng.randrange(16) for _ in range(32)]
        sa_init = (a0, a1) + rest
        idx_ptr = 0
        for b in range(4):
            j0 = (0 - 1 - b) % 4
            st1_full[b * 8 + j0] = sa_init[idx_ptr]
            st1_full[b * 8 + j0 + 4] = sa_init[idx_ptr + 1]
            idx_ptr += 2
        ka = cipher.ks_inv_step_state(st1_full, 0)
        kb = xor_nibbles(ka, dk)
        kc = xor_nibbles(ka, nk)
        kd = xor_nibbles(xor_nibbles(ka, dk), nk)

        sts_a, rks_a = cipher.key_schedule_states(ka, 22)
        sts_b, rks_b = cipher.key_schedule_states(kb, 22)
        sts_c, rks_c = cipher.key_schedule_states(kc, 22)
        sts_d, rks_d = cipher.key_schedule_states(kd, 22)

        assert xor_nibbles(sts_a[2], sts_b[2]) == dkappa
        assert xor_nibbles(sts_c[2], sts_d[2]) == dkappa
        assert xor_nibbles(sts_a[2], sts_c[2]) == nkappa
        assert xor_nibbles(sts_b[2], sts_d[2]) == nkappa

        assert xor_nibbles(rks_a[0], rks_b[0]) == drk0
        assert xor_nibbles(rks_c[0], rks_d[0]) == drk0
        assert xor_nibbles(rks_a[1], rks_b[1]) == drk1
        assert xor_nibbles(rks_c[1], rks_d[1]) == drk1
        assert xor_nibbles(rks_a[20], rks_c[20]) == nrk20
        assert xor_nibbles(rks_b[20], rks_d[20]) == nrk20

        drk21_ac = xor_nibbles(rks_a[21], rks_c[21])
        drk21_bd = xor_nibbles(rks_b[21], rks_d[21])
        assert drk21_ac == [0, 0, eta_ac, 0, 0, 0, 0, 0]
        assert drk21_bd == [0, 0, eta_bd, 0, 0, 0, 0, 0]

        eta_seen.add(eta_ac)
        eta_seen.add(eta_bd)
        if eta_ac != eta_bd:
            diff_eta_found = True

        if len(witnesses) < target_count or (eta_ac != eta_bd and not any(w["eta2_ac"] != w["eta2_bd"] for w in witnesses)):
            witnesses.append({
                "K_a": nibbles_to_hex(ka),
                "K_b": nibbles_to_hex(kb),
                "K_c": nibbles_to_hex(kc),
                "K_d": nibbles_to_hex(kd),
                "eta2_ac": f"{eta_ac:X}",
                "eta2_bd": f"{eta_bd:X}",
                "rks_a_ab_diffs": [nibbles_to_hex(xor_nibbles(rks_a[i], rks_b[i])) for i in (0, 1, 20, 21)],
                "rks_ac_diffs": [nibbles_to_hex(xor_nibbles(rks_a[i], rks_c[i])) for i in (0, 1, 20, 21)],
                "rks_bd_diffs": [nibbles_to_hex(xor_nibbles(rks_b[i], rks_d[i])) for i in (0, 1, 20, 21)],
                "_rks": (rks_a, rks_b, rks_c, rks_d),
            })
        if len(witnesses) >= target_count and len(eta_seen) == 4 and diff_eta_found:
            break

    assert len(witnesses) >= 2, f"Expected >=2 witnesses, got {len(witnesses)}"
    summary = {
        "status": "PASS",
        "witnesses_found": len(witnesses),
        "eta2_values_observed_hex": [f"{v:X}" for v in sorted(eta_seen)],
        "distinct_eta2_ac_vs_bd_observed": diff_eta_found,
        "scope_note": (
            "Witnesses satisfy full 128-bit Phi_2 -> (Delta kappa, Nabla kappa), dRK_0/1, "
            "nRK_17[2,6]=(8,0), nRK_20, and nRK_21=(0,0,eta_2,0..0) under DK_OPT/NK_OPT. "
            "Interior core round RK diffs (rounds 2..16) are not asserted against copt_new_8-2-8.json."
        ),
    }
    return witnesses, summary


def verify_masks_and_sbox_counts(cipher: SplightCipher) -> Dict:
    alpha = hex_to_nibbles(ALPHA_HEX, 16)
    delta = hex_to_nibbles(DELTA_HEX, 16)
    drk0 = hex_to_nibbles(DRK0_HEX, 8)
    drk1 = hex_to_nibbles(DRK1_HEX, 8)
    nrk20 = hex_to_nibbles(NRK20_HEX, 8)

    def l_act(act_in: Sequence[int]) -> List[int]:
        out = [0] * 8
        for base in (0, 4):
            x0, x1, x2, x3 = act_in[base:base + 4]
            out[base + 0] = int(bool(x0 or x2 or x3))
            out[base + 1] = int(bool(x0))
            out[base + 2] = int(bool(x1 or x2))
            out[base + 3] = int(bool(x0 or x2))
        return out

    def pat(vals: Sequence[Optional[int]]) -> str:
        return "".join("*" if v is None else f"{v:X}" for v in vals)

    # Backward 2 rounds from alpha: X_2 = (alpha_L, alpha_R) -> X_1 -> X_0
    alpha_l, alpha_r = alpha[:8], alpha[8:]
    dxl1 = alpha_r[:]
    l1_act = l_act([int(v != 0) for v in dxl1])
    ak1_act = [int(l1_act[j] or drk1[j] != 0) for j in range(8)]
    assert tuple(j for j, a in enumerate(ak1_act) if a) == I1
    shi_inv_al = rot_right(alpha_l, cipher.round_shift)
    dxr1: List[Optional[int]] = [None if ak1_act[j] else shi_inv_al[j] for j in range(8)]
    dxl0 = dxr1[:]
    dxl0_act = [int(v is None or v != 0) for v in dxl0]
    l0_act = l_act(dxl0_act)
    ak0_act = [int(l0_act[j] or drk0[j] != 0) for j in range(8)]
    assert tuple(j for j, a in enumerate(ak0_act) if a) == I0
    shi_inv_xr2 = rot_right(alpha_r, cipher.round_shift)
    dxr0: List[Optional[int]] = [None if ak0_act[j] else shi_inv_xr2[j] for j in range(8)]
    assert pat(dxl0) == "00*000*0"
    assert pat(dxr0) == "*0***0**"

    # Forward 2 rounds from delta: X_20 = (delta_L, delta_R) -> X_21 -> X_22
    delta_l, delta_r = delta[:8], delta[8:]
    l20_act = l_act([int(v != 0) for v in delta_l])
    ak20_act = [int(l20_act[j] or nrk20[j] != 0) for j in range(8)]
    assert tuple(j for j, a in enumerate(ak20_act) if a) == I20
    z20_xor_dr: List[Optional[int]] = [None if ak20_act[j] else delta_r[j] for j in range(8)]
    dxl21 = rot_left(z20_xor_dr, cipher.round_shift)
    dxr21: List[Optional[int]] = list(delta_l)
    dxl21_act = [int(v is None or v != 0) for v in dxl21]
    l21_act = l_act(dxl21_act)
    ak21_act = [int(l21_act[j] or (j == 2)) for j in range(8)]
    assert tuple(j for j, a in enumerate(ak21_act) if a) == I21
    dxr22 = dxl21[:]
    z21_xor_xr21: List[Optional[int]] = [
        None if (ak21_act[j] or dxr21[j] != 0) else 0
        for j in range(8)
    ]
    dxl22 = rot_left(z21_xor_xr21, cipher.round_shift)
    assert pat(dxl22) == "***0****"
    assert pat(dxr22) == "**0002*0"

    def inner_needed(targets: Sequence[int]) -> Set[int]:
        s: Set[int] = set()
        for j in targets:
            s.update(L_DEPS[j])
        return s

    r21_s = len(inner_needed(I21)) + len(I21)
    r20_s = len(inner_needed(I20)) + len(I20)
    r0_s = len(inner_needed(I0)) + len(I0)
    r1_s = len(inner_needed(I1)) + len(I1)
    assert (4 * r21_s, 4 * r20_s, 4 * r0_s, 4 * r1_s) == (60, 28, 56, 24)
    assert (r21_s + r20_s) == 22

    return {
        "status": "PASS",
        "dXl0_mask": pat(dxl0),
        "dXr0_mask": pat(dxr0),
        "nXl22_mask": pat(dxl22),
        "nXr22_mask": pat(dxr22),
        "r_b_bits": (sum(v is None for v in dxl0) + sum(v is None for v in dxr0)) * 4,
        "r_f_bits": (sum(v is None for v in dxl22) + sum(v is None for v in dxr22)) * 4,
        "pi_f_target_hex": TF_HEX,
        "I_0": list(I0),
        "I_1": list(I1),
        "I_20": list(I20),
        "I_21": list(I21),
        "nibbles_per_track": len(I0) + len(I1) + len(I20) + len(I21),
        "explicit_4track_bits": 4 * 4 * (len(I0) + len(I1) + len(I20) + len(I21)),
        "sbox_counts_4track_full": {"r21": 60, "r20": 28, "r0": 56, "r1": 24},
        "sbox_count_per_record_signature": 22,
        "xr21_nibbles_needed_by_r20": sorted(inner_needed(I20)),
    }


def pi_f_extract(state22: Sequence[int]) -> List[int]:
    xl22, xr22 = state22[:8], state22[8:]
    return [xl22[j] for j in PI_F_XL22] + [xr22[j] for j in PI_F_XR22]


def encode_signature(
    cipher: SplightCipher, state22: Sequence[int], rk20_i20: Sequence[int], rk21_i21: Sequence[int]
) -> int:
    """
    64-bit bijective signature sigma_u(C; gamma_u) = pi_f(C) || R_21[I_21] || R_20[I_20].
    state22 uses internal state order Xl_22 || Xr_22.
    """
    xl22, xr22 = state22[:8], state22[8:]
    xl21 = xr22
    h21 = cipher.h_layer(xr22)
    r21_map: Dict[int, int] = {}
    for idx, i in enumerate(I21):
        r21_map[i] = xl22[(i - 2) % 8] ^ cipher.sbox[h21[i] ^ rk21_i21[idx]]

    xr21_partial = [r21_map.get(j, 0) for j in range(8)]
    h20 = cipher.h_layer(xr21_partial)
    r20_vals: List[int] = []
    for idx, i in enumerate(I20):
        r20_vals.append(xl21[(i - 2) % 8] ^ cipher.sbox[h20[i] ^ rk20_i20[idx]])

    nibs = pi_f_extract(state22) + [r21_map[i] for i in I21] + r20_vals
    assert len(nibs) == 16
    return nibbles_to_int(nibs)


def decode_signature(
    cipher: SplightCipher, sig64: int, rk20_i20: Sequence[int], rk21_i21: Sequence[int]
) -> List[int]:
    """Explicit inverse of the 64-bit signature sigma_u -> Xl_22 || Xr_22."""
    nibs = int_to_nibbles(sig64, 16)
    pif = nibs[0:6]
    r21_list = nibs[6:13]
    r20_list = nibs[13:16]

    xl22: List[Optional[int]] = [None] * 8
    xr22: List[Optional[int]] = [None] * 8

    # 1) Read pi_f(C): Xl_22[3], Xr_22[2,3,4,5,7]
    xl22[3] = pif[0]
    for k, j in enumerate(PI_F_XR22):
        xr22[j] = pif[1 + k]

    # 2) Recover Z_20[0,2,3] from R_21[0,1,2,3] and invert Xl_21[6,0,1] = Xr_22[6,0,1]
    r21_map = {i: r21_list[idx] for idx, i in enumerate(I21)}
    xr21_partial = [r21_map.get(j, 0) for j in range(8)]
    h20 = cipher.h_layer(xr21_partial)
    for idx, i in enumerate(I20):
        z20_i = cipher.sbox[h20[i] ^ rk20_i20[idx]]
        xr22[(i - 2) % 8] = r20_list[idx] ^ z20_i

    assert all(v is not None for v in xr22)
    xr22_full = [int(v) for v in xr22]

    # 3) Compute Z_21[I_21] from full Xr_22 and invert all remaining Xl_22 components
    h21 = cipher.h_layer(xr22_full)
    for idx, i in enumerate(I21):
        z21_i = cipher.sbox[h21[i] ^ rk21_i21[idx]]
        xl22[(i - 2) % 8] = r21_list[idx] ^ z21_i

    assert all(v is not None for v in xl22)
    return [int(v) for v in xl22] + xr22_full


def beta_target_int() -> int:
    tf = hex_to_nibbles(TF_HEX, 6)
    delta_l = hex_to_nibbles(DELTA_HEX, 16)[:8]
    dl_i21 = [delta_l[i] for i in I21]
    return nibbles_to_int(tf + dl_i21 + [0, 0, 0])


def verify_signature_bijection_and_equivalence(
    cipher: SplightCipher, witness: Dict, rng: random.Random
) -> Dict:
    rks_a, _, rks_c, _ = witness["_rks"]
    rk20_a = [rks_a[20][i] for i in I20]
    rk21_a = [rks_a[21][i] for i in I21]
    rk20_c = [rks_c[20][i] for i in I20]
    rk21_c = [rks_c[21][i] for i in I21]
    beta = beta_target_int()
    delta = hex_to_nibbles(DELTA_HEX, 16)

    # 1) Bijection roundtrip
    for _ in range(5000):
        c_rand = [rng.randrange(16) for _ in range(16)]
        sig = encode_signature(cipher, c_rand, rk20_a, rk21_a)
        assert decode_signature(cipher, sig, rk20_a, rk21_a) == c_rand

        sig_rand = rng.getrandbits(64)
        c_dec = decode_signature(cipher, sig_rand, rk20_c, rk21_c)
        assert encode_signature(cipher, c_dec, rk20_c, rk21_c) == sig_rand

    # 2) Positive equivalence + round-21 omitted position 5 check
    for _ in range(1000):
        x20_a = [rng.randrange(16) for _ in range(16)]
        x20_c = xor_nibbles(x20_a, delta)
        c22_a = cipher.enc_range(x20_a, rks_a, 20, 2)
        c22_c = cipher.enc_range(x20_c, rks_c, 20, 2)
        sig_a = encode_signature(cipher, c22_a, rk20_a, rk21_a)
        sig_c = encode_signature(cipher, c22_c, rk20_c, rk21_c)
        assert (sig_a ^ sig_c) == beta

        x21_a = cipher.enc_range(x20_a, rks_a, 20, 1)
        x21_c = cipher.enc_range(x20_c, rks_c, 20, 1)
        assert x21_a[8 + 5] == x21_c[8 + 5]

    # 3) Negative tests matching 24-bit pi_f mask
    tf_nibs = hex_to_nibbles(TF_HEX, 6)
    neg_mask_checked = 0
    for _ in range(1000):
        c22_a = [rng.randrange(16) for _ in range(16)]
        c22_c = [rng.randrange(16) for _ in range(16)]
        pif_a = pi_f_extract(c22_a)
        pif_c = xor_nibbles(pif_a, tf_nibs)
        c22_c[PI_F_XL22[0]] = pif_c[0]
        for k, j in enumerate(PI_F_XR22):
            c22_c[8 + j] = pif_c[1 + k]
        sig_match = (encode_signature(cipher, c22_a, rk20_a, rk21_a)
                     ^ encode_signature(cipher, c22_c, rk20_c, rk21_c)) == beta
        dx20 = xor_nibbles(cipher.dec_range(c22_a, rks_a, 22, 2), cipher.dec_range(c22_c, rks_c, 22, 2))
        assert sig_match == (dx20 == delta)
        neg_mask_checked += 1

    # 4) Adversarial negative pairs passing pi_f and round 21, failing round 20
    adv_checked = 0
    adv_rejected = 0
    for _ in range(500):
        x21_a = [rng.randrange(16) for _ in range(16)]
        dxl21 = [rng.randrange(16) for _ in range(8)]
        dxl21[2] = dxl21[3] = dxl21[4] = dxl21[6] = 0
        dxl21[5] = 2
        x21_c = xor_nibbles(x21_a, dxl21 + delta[:8])
        c22_a = cipher.enc_range(x21_a, rks_a, 21, 1)
        c22_c = cipher.enc_range(x21_c, rks_c, 21, 1)
        sig_match = (encode_signature(cipher, c22_a, rk20_a, rk21_a)
                     ^ encode_signature(cipher, c22_c, rk20_c, rk21_c)) == beta
        dx20 = xor_nibbles(cipher.dec_range(c22_a, rks_a, 22, 2), cipher.dec_range(c22_c, rks_c, 22, 2))
        assert sig_match == (dx20 == delta)
        if not sig_match:
            adv_rejected += 1
        adv_checked += 1

    return {
        "status": "PASS",
        "beta_hex": f"{beta:016X}",
        "bijection_encode_decode_trials": 5000,
        "bijection_decode_encode_trials": 5000,
        "positive_delta_pairs_verified": 1000,
        "negative_pif_masked_pairs_verified": neg_mask_checked,
        "adversarial_r21_matched_pairs_verified": adv_checked,
        "adversarial_r21_matched_rejected_at_r20": adv_rejected,
    }


def extract_4track_proj(
    rks_4: Sequence[Sequence[Sequence[int]]]
) -> Tuple[Tuple[int, ...], Tuple[int, ...]]:
    gb: List[int] = []
    gf: List[int] = []
    for u in range(4):
        gb.extend(rks_4[u][0][j] for j in I0)
        gb.extend(rks_4[u][1][j] for j in I1)
        gf.extend(rks_4[u][20][j] for j in I20)
        gf.extend(rks_4[u][21][j] for j in I21)
    return tuple(gb), tuple(gf)


def base_accepts(
    cipher: SplightCipher,
    quartet_p: Sequence[Sequence[int]],
    quartet_c: Sequence[Sequence[int]],
    g: Tuple[Tuple[int, ...], Tuple[int, ...]],
) -> bool:
    gb, gf = g
    alpha = hex_to_nibbles(ALPHA_HEX, 16)
    tf_nibs = hex_to_nibbles(TF_HEX, 6)

    for u, v in ((0, 2), (1, 3)):
        if xor_nibbles(pi_f_extract(quartet_c[u]), pi_f_extract(quartet_c[v])) != tf_nibs:
            return False

    rk0 = [list(gb[u * 8:u * 8 + 6]) for u in range(4)]
    rk1 = [list(gb[u * 8 + 6:u * 8 + 8]) for u in range(4)]
    rk20 = [list(gf[u * 10:u * 10 + 3]) for u in range(4)]
    rk21 = [list(gf[u * 10 + 3:u * 10 + 10]) for u in range(4)]

    r21_vals: List[Dict[int, int]] = []
    for u in range(4):
        xl22, xr22 = quartet_c[u][:8], quartet_c[u][8:]
        h21 = cipher.h_layer(xr22)
        d = {i: xl22[(i - 2) % 8] ^ cipher.sbox[h21[i] ^ rk21[u][idx]] for idx, i in enumerate(I21)}
        r21_vals.append(d)
    for u, v in ((0, 2), (1, 3)):
        for i in I21:
            expected = 2 if i == 2 else 0
            if (r21_vals[u][i] ^ r21_vals[v][i]) != expected:
                return False

    r20_vals: List[Dict[int, int]] = []
    for u in range(4):
        xl21 = quartet_c[u][8:]
        xr21_p = [r21_vals[u].get(j, 0) for j in range(8)]
        h20 = cipher.h_layer(xr21_p)
        d = {i: xl21[(i - 2) % 8] ^ cipher.sbox[h20[i] ^ rk20[u][idx]] for idx, i in enumerate(I20)}
        r20_vals.append(d)
    for u, v in ((0, 2), (1, 3)):
        for i in I20:
            if (r20_vals[u][i] ^ r20_vals[v][i]) != 0:
                return False

    xl1_vals: List[Dict[int, int]] = []
    for u in range(4):
        xl0, xr0 = quartet_p[u][:8], quartet_p[u][8:]
        h0 = cipher.h_layer(xl0)
        d = {(i - 2) % 8: cipher.sbox[h0[i] ^ rk0[u][idx]] ^ xr0[i] for idx, i in enumerate(I0)}
        xl1_vals.append(d)
    for u, v in ((0, 1), (2, 3)):
        for i in I0:
            pos = (i - 2) % 8
            if (xl1_vals[u][pos] ^ xl1_vals[v][pos]) != alpha[8 + pos]:
                return False

    for u, v in ((0, 1), (2, 3)):
        xl1_u = [xl1_vals[u].get(j, 0) for j in range(8)]
        xl1_v = [xl1_vals[v].get(j, 0) for j in range(8)]
        h1_u = cipher.h_layer(xl1_u)
        h1_v = cipher.h_layer(xl1_v)
        for idx, i in enumerate(I1):
            xl2_u = cipher.sbox[h1_u[i] ^ rk1[u][idx]] ^ quartet_p[u][i]
            xl2_v = cipher.sbox[h1_v[i] ^ rk1[v][idx]] ^ quartet_p[v][i]
            if (xl2_u ^ xl2_v) != 0:
                return False
    return True


def verify_count_opt_eq_base(
    cipher: SplightCipher, witnesses: List[Dict], rng: random.Random
) -> Dict:
    alpha = hex_to_nibbles(ALPHA_HEX, 16)
    delta = hex_to_nibbles(DELTA_HEX, 16)
    tf_nibs = hex_to_nibbles(TF_HEX, 6)
    beta = beta_target_int()

    pool: List[Tuple[Tuple[int, ...], Tuple[int, ...]]] = []
    seen: Set[Tuple[Tuple[int, ...], Tuple[int, ...]]] = set()
    for w in witnesses[:4]:
        g = extract_4track_proj(w["_rks"])
        if g not in seen:
            pool.append(g)
            seen.add(g)
        gb_mod = list(g[0])
        gb_mod[0] ^= 0x1
        g_sib = (tuple(gb_mod), g[1])
        if g_sib not in seen:
            pool.append(g_sib)
            seen.add(g_sib)
        gf_mod = list(g[1])
        gf_mod[0] ^= 0x2
        g_cou = (g[0], tuple(gf_mod))
        if g_cou not in seen:
            pool.append(g_cou)
            seen.add(g_cou)

    dataset: List[Tuple[List[List[int]], List[List[int]]]] = []
    for w in witnesses[:4]:
        rks_4 = w["_rks"]
        for _ in range(3):
            x2_a = [rng.randrange(16) for _ in range(16)]
            x2_b = xor_nibbles(x2_a, alpha)
            x2_c = [rng.randrange(16) for _ in range(16)]
            x2_d = xor_nibbles(x2_c, alpha)
            x20_a = [rng.randrange(16) for _ in range(16)]
            x20_c = xor_nibbles(x20_a, delta)
            x20_b = [rng.randrange(16) for _ in range(16)]
            x20_d = xor_nibbles(x20_b, delta)
            qp = [cipher.dec_range(x, rks_4[u], 2, 2) for u, x in enumerate((x2_a, x2_b, x2_c, x2_d))]
            qc = [cipher.enc_range(x, rks_4[u], 20, 2) for u, x in enumerate((x20_a, x20_b, x20_c, x20_d))]
            dataset.append((qp, qc))

    for _ in range(40):
        qc = [[rng.randrange(16) for _ in range(16)] for _ in range(4)]
        for u, v in ((0, 2), (1, 3)):
            pif_u = pi_f_extract(qc[u])
            pif_v = xor_nibbles(pif_u, tf_nibs)
            qc[v][PI_F_XL22[0]] = pif_v[0]
            for k, j in enumerate(PI_F_XR22):
                qc[v][8 + j] = pif_v[1 + k]
        qp = [[rng.randrange(16) for _ in range(16)] for _ in range(4)]
        dataset.append((qp, qc))

    count_base: Dict[Tuple[Tuple[int, ...], Tuple[int, ...]], int] = {g: 0 for g in pool}
    for qp, qc in dataset:
        for g in pool:
            if base_accepts(cipher, qp, qc, g):
                count_base[g] += 1

    groups: Dict[Tuple[int, ...], List[Tuple[Tuple[int, ...], Tuple[int, ...]]]] = {}
    for g in pool:
        groups.setdefault(g[1], []).append(g)

    count_opt: Dict[Tuple[Tuple[int, ...], Tuple[int, ...]], int] = {g: 0 for g in pool}
    for gf, members in groups.items():
        rk20 = [list(gf[u * 10:u * 10 + 3]) for u in range(4)]
        rk21 = [list(gf[u * 10 + 3:u * 10 + 10]) for u in range(4)]
        for qp, qc in dataset:
            sigs = [encode_signature(cipher, qc[u], rk20[u], rk21[u]) for u in range(4)]
            key_ab = (sigs[0], sigs[1])
            key_cd = (sigs[2] ^ beta, sigs[3] ^ beta)
            if key_ab != key_cd:
                continue
            for g in members:
                gb = g[0]
                rk0 = [list(gb[u * 8:u * 8 + 6]) for u in range(4)]
                rk1 = [list(gb[u * 8 + 6:u * 8 + 8]) for u in range(4)]
                xl1_vals = []
                for u in range(4):
                    xl0, xr0 = qp[u][:8], qp[u][8:]
                    h0 = cipher.h_layer(xl0)
                    xl1_vals.append({(i - 2) % 8: cipher.sbox[h0[i] ^ rk0[u][idx]] ^ xr0[i] for idx, i in enumerate(I0)})
                ok = True
                for u, v in ((0, 1), (2, 3)):
                    for i in I0:
                        pos = (i - 2) % 8
                        if (xl1_vals[u][pos] ^ xl1_vals[v][pos]) != alpha[8 + pos]:
                            ok = False
                            break
                    if not ok:
                        break
                if not ok:
                    continue
                for u, v in ((0, 1), (2, 3)):
                    xl1_u = [xl1_vals[u].get(j, 0) for j in range(8)]
                    xl1_v = [xl1_vals[v].get(j, 0) for j in range(8)]
                    h1_u = cipher.h_layer(xl1_u)
                    h1_v = cipher.h_layer(xl1_v)
                    for idx, i in enumerate(I1):
                        if (cipher.sbox[h1_u[i] ^ rk1[u][idx]] ^ qp[u][i]) != (cipher.sbox[h1_v[i] ^ rk1[v][idx]] ^ qp[v][i]):
                            ok = False
                            break
                    if not ok:
                        break
                if ok:
                    count_opt[g] += 1

    assert count_opt == count_base
    nonzero_hits = sum(1 for v in count_opt.values() if v > 0)
    assert nonzero_hits >= 1
    return {
        "status": "PASS",
        "pool_size": len(pool),
        "gamma_f_groups": len(groups),
        "dataset_quartets": len(dataset),
        "exact_count_equality": True,
        "nonzero_candidates": nonzero_hits,
        "total_accepted_pairs": sum(count_opt.values()),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify RK 22r (2+18+2, COPT-new) signature & replay.")
    parser.add_argument("--enc-py", type=Path, default=None, help="Optional path to Splight enc.py")
    parser.add_argument("--rk-json", type=Path, default=None, help="Optional path to copt_new_8-2-8.json")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "results" / "rk22_signature_replay_verify.json",
        help="Output JSON report path",
    )
    parser.add_argument("--seed", type=int, default=20261222)
    args = parser.parse_args()

    cipher = SplightCipher(args.enc_py)
    rng = random.Random(args.seed)

    tv_ct = cipher.encrypt_block_test("0123456789ABCDEF", "0123456789ABCDEF0123456789ABCDEF")
    assert tv_ct == "1A6CC67730856F30", f"Test vector mismatch: {tv_ct}"

    rk_json_info = load_optional_core_ks_info(args.rk_json)
    orbit_check = verify_orbit_diff_alignment(cipher)
    witnesses, witness_summary = find_four_key_witnesses(cipher, rng)
    mask_check = verify_masks_and_sbox_counts(cipher)
    sig_check = verify_signature_bijection_and_equivalence(cipher, witnesses[0], rng)
    eq_check = verify_count_opt_eq_base(cipher, witnesses, rng)

    export_witnesses = [{k: v for k, v in w.items() if k != "_rks"} for w in witnesses]

    report = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "cipher": "Splight",
            "attack_rounds": "2+18+2=22",
            "setting": "RK (COPT-new path, optimal F_0 pair 02008202 / 48A2410C)",
            "cipher_source": cipher.source,
            "round_constant_convention": "c_i = i mod 32 (i=0..21)",
            "seed": args.seed,
        },
        "enc_test_vector": {"status": "PASS", "ciphertext": tv_ct},
        "rk_json_check": rk_json_info,
        "orbit_diff_alignment": orbit_check,
        "four_key_witness_summary": witness_summary,
        "sample_witnesses": export_witnesses[:4],
        "masks_and_sbox_counts": mask_check,
        "signature_bijection_and_equivalence": sig_check,
        "count_opt_eq_base_mini_test": eq_check,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[PASS] Saved verification report to: {args.out}")
    print(json.dumps({
        "cipher_source": report["metadata"]["cipher_source"],
        "witnesses_found": witness_summary["witnesses_found"],
        "eta2_values_observed": witness_summary["eta2_values_observed_hex"],
        "distinct_eta2_ac_bd": witness_summary["distinct_eta2_ac_vs_bd_observed"],
        "beta_hex": sig_check["beta_hex"],
        "bijection_ok": sig_check["status"],
        "adv_rejected_at_r20": sig_check["adversarial_r21_matched_rejected_at_r20"],
        "count_opt_eq_base": eq_check["exact_count_equality"],
        "total_accepted_pairs": eq_check["total_accepted_pairs"],
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
