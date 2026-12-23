#!/usr/bin/env python3
"""
Exact verification of Record-Level Two-Step Partial-Decryption & Structure-ID Join
for Splight RK 22-round (2+18+2, COPT-new) Rectangle Key Recovery.

Verifies on REAL 22-round Splight encryption/decryption and REAL Omega_{K,22} 4-key witnesses:
  1. Exact element-for-element quartet-set equivalence across ALL THREE algorithms:
       (A) baseline_unguessed:         enumerate pairs S_ab, S_cd -> 48-bit mask join Q_0 -> r21/r20 decrypt check
       (B) explicit_pair_128bit_join:  enumerate pairs S_ab, S_cd -> 128-bit (sigma_a, sigma_b) pair-table hash join
       (C) record_level_two_step_join: NO pair enumeration!
             Step 1: record-level 64-bit hash match on (a,c): sigma_a == sigma_c ^ beta -> L_ac
             Step 2: record-level 64-bit hash match on (b,d): sigma_b == sigma_d ^ beta -> L_bd
             Step 3: structure-ID pair hash join (S(a), S(c)) == (S(b), S(d)) -> Q_rec(gamma)
     Confirming Q_base(gamma) == Q_pair(gamma) == Q_rec(gamma) for BOTH true and wrong gamma,
     including planted cross-structure quartets (S(a)=S(b) != S(c)=S(d)), same-structure quartets,
     and adversarial partial-match quartets; and confirming Count_rec(g) == Count_pair(g) == Count_base(g).
  2. Empirical scaling & exactness benchmark on a larger synthetic multi-structure dataset
     (y=64 structures, B=64 records/structure -> D=4096, |S_ab|=262,144 vs record table 4096)
     confirming 100% set equality and empirical size match to theoretical scaling formulas.
"""

from __future__ import annotations

import json
import random
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import verify_rk22_signature_and_replay as ref  # noqa: E402


def algo_a_baseline_unguessed(
    cipher: ref.SplightCipher,
    structures: list[tuple[list[list[int]], list[list[int]], list[list[int]], list[list[int]],
                           list[list[int]], list[list[int]], list[list[int]], list[list[int]]]],
    gf: tuple[int, ...],
) -> tuple[set[tuple[int, int, int, int, int, int]], int]:
    """
    Baseline without pre-guessing:
    Enumerate all pairs (a,b) in same structure and (c,d) in same structure,
    join on 48-bit ciphertext mask pi_f, then run exact r21/r20 ciphertext-side check for gf.
    Each quartet is uniquely identified by (sa_id, ia, ib, sc_id, ic, id_).
    """
    tf_nibs = ref.hex_to_nibbles(ref.TF_HEX, 6)
    rk20 = [list(gf[u * 10:u * 10 + 3]) for u in range(4)]
    rk21 = [list(gf[u * 10 + 3:u * 10 + 10]) for u in range(4)]

    # Build 48-bit mask table for all (a,b) pairs
    mask_ab = defaultdict(list)
    pair_cnt_ab = 0
    for s_id, (pa_l, pb_l, pc_l, pd_l, ca_l, cb_l, cc_l, cd_l) in enumerate(structures):
        pif_a = [tuple(ref.pi_f_extract(c)) for c in ca_l]
        pif_b = [tuple(ref.pi_f_extract(c)) for c in cb_l]
        for ia, ma in enumerate(pif_a):
            for ib, mb in enumerate(pif_b):
                mask_ab[(ma, mb)].append((s_id, ia, ib))
                pair_cnt_ab += 1

    # Probe with all (c,d) pairs -> Q_0 -> run r21/r20 check
    q_accepted: set[tuple[int, int, int, int, int, int]] = set()
    q0_cnt = 0
    for sc_id, (pa_l, pb_l, pc_l, pd_l, ca_l, cb_l, cc_l, cd_l) in enumerate(structures):
        pif_c_xor = [tuple(ref.xor_nibbles(ref.pi_f_extract(c), tf_nibs)) for c in cc_l]
        pif_d_xor = [tuple(ref.xor_nibbles(ref.pi_f_extract(c), tf_nibs)) for c in cd_l]
        for ic, mc in enumerate(pif_c_xor):
            for id_, md in enumerate(pif_d_xor):
                hits = mask_ab.get((mc, md))
                if not hits:
                    continue
                for sa_id, ia, ib in hits:
                    q0_cnt += 1
                    qc = [
                        structures[sa_id][4][ia],
                        structures[sa_id][5][ib],
                        cc_l[ic],
                        cd_l[id_],
                    ]
                    # Exact r21 and r20 check
                    r21_vals = []
                    for u in range(4):
                        xl22, xr22 = qc[u][:8], qc[u][8:]
                        h21 = cipher.h_layer(xr22)
                        r21_vals.append({i: xl22[(i - 2) % 8] ^ cipher.sbox[h21[i] ^ rk21[u][idx]] for idx, i in enumerate(ref.I21)})
                    ok = True
                    for u, v in ((0, 2), (1, 3)):
                        for i in ref.I21:
                            if (r21_vals[u][i] ^ r21_vals[v][i]) != (2 if i == 2 else 0):
                                ok = False
                                break
                        if not ok:
                            break
                    if not ok:
                        continue
                    r20_vals = []
                    for u in range(4):
                        xl21 = qc[u][8:]
                        xr21_p = [r21_vals[u].get(j, 0) for j in range(8)]
                        h20 = cipher.h_layer(xr21_p)
                        r20_vals.append({i: xl21[(i - 2) % 8] ^ cipher.sbox[h20[i] ^ rk20[u][idx]] for idx, i in enumerate(ref.I20)})
                    for u, v in ((0, 2), (1, 3)):
                        for i in ref.I20:
                            if (r20_vals[u][i] ^ r20_vals[v][i]) != 0:
                                ok = False
                                break
                        if not ok:
                            break
                    if ok:
                        q_accepted.add((sa_id, ia, ib, sc_id, ic, id_))
    return q_accepted, pair_cnt_ab


def algo_b_explicit_pair_128bit_join(
    cipher: ref.SplightCipher,
    structures: list,
    gf: tuple[int, ...],
) -> tuple[set[tuple[int, int, int, int, int, int]], int]:
    """
    Old Section 4.2 explicit pair-table 128-bit signature join:
    Enumerate all pairs (a,b) and (c,d) per structure, join on (sigma_a, sigma_b) == (sigma_c^beta, sigma_d^beta).
    """
    beta = ref.beta_target_int()
    rk20 = [list(gf[u * 10:u * 10 + 3]) for u in range(4)]
    rk21 = [list(gf[u * 10 + 3:u * 10 + 10]) for u in range(4)]

    pair_table = defaultdict(list)
    pair_cnt_ab = 0
    for sa_id, (_, _, _, _, ca_l, cb_l, _, _) in enumerate(structures):
        sig_a = [ref.encode_signature(cipher, c, rk20[0], rk21[0]) for c in ca_l]
        sig_b = [ref.encode_signature(cipher, c, rk20[1], rk21[1]) for c in cb_l]
        for ia, sa in enumerate(sig_a):
            for ib, sb in enumerate(sig_b):
                pair_table[(sa, sb)].append((sa_id, ia, ib))
                pair_cnt_ab += 1

    q_accepted: set[tuple[int, int, int, int, int, int]] = set()
    for sc_id, (_, _, _, _, _, _, cc_l, cd_l) in enumerate(structures):
        sig_c = [ref.encode_signature(cipher, c, rk20[2], rk21[2]) ^ beta for c in cc_l]
        sig_d = [ref.encode_signature(cipher, c, rk20[3], rk21[3]) ^ beta for c in cd_l]
        for ic, sc in enumerate(sig_c):
            for id_, sd in enumerate(sig_d):
                hits = pair_table.get((sc, sd))
                if hits:
                    for sa_id, ia, ib in hits:
                        q_accepted.add((sa_id, ia, ib, sc_id, ic, id_))
    return q_accepted, pair_cnt_ab


def algo_c_record_level_two_step_join(
    cipher: ref.SplightCipher,
    structures: list,
    gf: tuple[int, ...],
) -> tuple[set[tuple[int, int, int, int, int, int]], dict]:
    """
    NEW Record-Level Two-Step Partial-Decryption & Structure-ID Join (NO pair enumeration!):
      Step 1: Hash all D records of a by 64-bit sigma_a; probe with D records of c via sigma_c ^ beta -> L_ac.
      Step 2: Hash all D records of b by 64-bit sigma_b; probe with D records of d via sigma_d ^ beta -> L_bd.
      Step 3: Join L_ac and L_bd on structure-ID pair (S(a), S(c)) == (S(b), S(d)) -> Q_rec(gamma).
    """
    beta = ref.beta_target_int()
    rk20 = [list(gf[u * 10:u * 10 + 3]) for u in range(4)]
    rk21 = [list(gf[u * 10 + 3:u * 10 + 10]) for u in range(4)]

    # Step 1: record-level match on lower edge (a, c)
    h_a = defaultdict(list)
    n_rec_a = 0
    for sa_id, (_, _, _, _, ca_l, _, _, _) in enumerate(structures):
        for ia, c in enumerate(ca_l):
            h_a[ref.encode_signature(cipher, c, rk20[0], rk21[0])].append((sa_id, ia))
            n_rec_a += 1

    l_ac_by_spair = defaultdict(list)
    len_l_ac = 0
    for sc_id, (_, _, _, _, _, _, cc_l, _) in enumerate(structures):
        for ic, c in enumerate(cc_l):
            hits = h_a.get(ref.encode_signature(cipher, c, rk20[2], rk21[2]) ^ beta)
            if hits:
                for sa_id, ia in hits:
                    l_ac_by_spair[(sa_id, sc_id)].append((ia, ic))
                    len_l_ac += 1

    # Step 2 + Step 3 (streaming): record-level match on lower edge (b, d), immediately join on (S(b), S(d))
    h_b = defaultdict(list)
    n_rec_b = 0
    for sb_id, (_, _, _, _, _, cb_l, _, _) in enumerate(structures):
        for ib, c in enumerate(cb_l):
            h_b[ref.encode_signature(cipher, c, rk20[1], rk21[1])].append((sb_id, ib))
            n_rec_b += 1

    q_accepted: set[tuple[int, int, int, int, int, int]] = set()
    len_l_bd = 0
    for sd_id, (_, _, _, _, _, _, _, cd_l) in enumerate(structures):
        for id_, c in enumerate(cd_l):
            hits = h_b.get(ref.encode_signature(cipher, c, rk20[3], rk21[3]) ^ beta)
            if hits:
                for sb_id, ib in hits:
                    len_l_bd += 1
                    ac_hits = l_ac_by_spair.get((sb_id, sd_id))
                    if ac_hits:
                        for ia, ic in ac_hits:
                            q_accepted.add((sb_id, ia, ib, sd_id, ic, id_))

    stats = {
        "record_table_entries_a": n_rec_a,
        "record_table_entries_b": n_rec_b,
        "L_ac_matches": len_l_ac,
        "L_bd_matches": len_l_bd,
    }
    return q_accepted, stats


def run_real_22r_equivalence_test(cipher: ref.SplightCipher) -> dict:
    """
    Build real 22-round Splight multi-structure dataset under a real Omega_{K,22} 4-key witness,
    planting:
      - 6 cross-structure exact boundary quartets (S(a)=S(b) != S(c)=S(d))
      - 3 same-structure exact boundary quartets (S(a)=S(b) == S(c)=S(d))
      - 4 partial-match adversarial pairs (only (a,c) matches delta, (b,d) doesn't, or mismatched structure IDs)
      - plus background random plaintexts/ciphertexts filling y=8 structures of B=24 records each (D=192/track).
    Check Q_base(gamma) == Q_pair(gamma) == Q_rec(gamma) and Count_base(g) == Count_pair(g) == Count_rec(g).
    """
    rng = random.Random(20261223)
    # Find a real Omega_{K,22} 4-key witness using ref's witness finder
    witnesses, _ = ref.find_four_key_witnesses(cipher, rng, target_count=2)
    w = witnesses[0]
    rks_4 = w["_rks"]
    g_true = ref.extract_4track_proj(rks_4)
    gb_true, gf_true = g_true

    # Build a wrong gf (flip 1 nibble) and a sibling gb to test candidate pool counting
    gf_wrong = list(gf_true)
    gf_wrong[0] ^= 0x3
    gf_wrong = tuple(gf_wrong)
    gb_wrong = list(gb_true)
    gb_wrong[0] ^= 0x5
    gb_wrong = tuple(gb_wrong)

    alpha = ref.hex_to_nibbles(ref.ALPHA_HEX, 16)
    delta = ref.hex_to_nibbles(ref.DELTA_HEX, 16)

    y_structs = 8
    b_size = 24
    # Initialize structures with random plaintexts/ciphertexts (encrypted over full 22 rounds)
    structures = []
    for s_id in range(y_structs):
        # Fix the 32-bit zero-diff plaintext positions per structure
        base_p = [rng.randrange(16) for _ in range(16)]
        # Free nibbles in plaintext mask: Xl_0 in {2,6}, Xr_0 in {0,2,3,4,6,7}
        free_pos = (2, 6, 8, 10, 11, 12, 14, 15)
        pa_l, pb_l, pc_l, pd_l = [], [], [], []
        ca_l, cb_l, cc_l, cd_l = [], [], [], []
        for _ in range(b_size):
            p = base_p[:]
            for pos in free_pos:
                p[pos] = rng.randrange(16)
            pa_l.append(p[:]); ca_l.append(cipher.enc_range(p, rks_4[0], 0, 22))
            pb_l.append(p[:]); cb_l.append(cipher.enc_range(p, rks_4[1], 0, 22))
            pc_l.append(p[:]); cc_l.append(cipher.enc_range(p, rks_4[2], 0, 22))
            pd_l.append(p[:]); cd_l.append(cipher.enc_range(p, rks_4[3], 0, 22))
        structures.append((pa_l, pb_l, pc_l, pd_l, ca_l, cb_l, cc_l, cd_l))

    # Helper to plant a boundary-exact quartet at (sa_id, sc_id)
    planted_cross = 0
    planted_same = 0
    for idx_q, (sa_id, sc_id) in enumerate([(0, 3), (1, 5), (2, 7), (4, 0), (6, 2), (7, 1), (0, 0), (3, 3), (5, 5)]):
        # Generate exact plaintext extension pair (P_a, P_b) in structure sa_id and (P_c, P_d) in sc_id
        x2_a = [rng.randrange(16) for _ in range(16)]
        x2_b = ref.xor_nibbles(x2_a, alpha)
        x2_c = [rng.randrange(16) for _ in range(16)]
        x2_d = ref.xor_nibbles(x2_c, alpha)
        pa = cipher.dec_range(x2_a, rks_4[0], 2, 2)
        pb = cipher.dec_range(x2_b, rks_4[1], 2, 2)
        pc = cipher.dec_range(x2_c, rks_4[2], 2, 2)
        pd = cipher.dec_range(x2_d, rks_4[3], 2, 2)
        # Generate exact ciphertext extension boundary pair (C_a, C_c) and (C_b, C_d)
        x20_a = [rng.randrange(16) for _ in range(16)]
        x20_c = ref.xor_nibbles(x20_a, delta)
        x20_b = [rng.randrange(16) for _ in range(16)]
        x20_d = ref.xor_nibbles(x20_b, delta)
        ca = cipher.enc_range(x20_a, rks_4[0], 20, 2)
        cc = cipher.enc_range(x20_c, rks_4[2], 20, 2)
        cb = cipher.enc_range(x20_b, rks_4[1], 20, 2)
        cd = cipher.enc_range(x20_d, rks_4[3], 20, 2)

        slot = idx_q % 4
        structures[sa_id][0][slot] = pa; structures[sa_id][4][slot] = ca
        structures[sa_id][1][slot + 4] = pb; structures[sa_id][5][slot + 4] = cb
        structures[sc_id][2][slot + 8] = pc; structures[sc_id][6][slot + 8] = cc
        structures[sc_id][3][slot + 12] = pd; structures[sc_id][7][slot + 12] = cd
        if sa_id != sc_id:
            planted_cross += 1
        else:
            planted_same += 1

    # Plant adversarial mismatched-structure lower-edge collisions:
    # (a in struct 1, c in struct 2) matches delta AND (b in struct 4, d in struct 6) matches delta -> MUST NOT form quartet!
    for adv_i in range(4):
        x20_a = [rng.randrange(16) for _ in range(16)]
        x20_c = ref.xor_nibbles(x20_a, delta)
        x20_b = [rng.randrange(16) for _ in range(16)]
        x20_d = ref.xor_nibbles(x20_b, delta)
        structures[1][4][16 + adv_i] = cipher.enc_range(x20_a, rks_4[0], 20, 2)
        structures[2][6][16 + adv_i] = cipher.enc_range(x20_c, rks_4[2], 20, 2)
        structures[4][5][16 + adv_i] = cipher.enc_range(x20_b, rks_4[1], 20, 2)
        structures[6][7][16 + adv_i] = cipher.enc_range(x20_d, rks_4[3], 20, 2)

    results_by_gf = {}
    for label, gf in [("true_gamma_f", gf_true), ("wrong_gamma_f", gf_wrong)]:
        q_a, pair_cnt = algo_a_baseline_unguessed(cipher, structures, gf)
        q_b, pair_cnt_b = algo_b_explicit_pair_128bit_join(cipher, structures, gf)
        q_c, c_stats = algo_c_record_level_two_step_join(cipher, structures, gf)
        assert pair_cnt == pair_cnt_b
        assert q_a == q_b == q_c, f"MISMATCH for {label}: |A|={len(q_a)}, |B|={len(q_b)}, |C|={len(q_c)}"
        cross_found = sum(1 for (sa, _, _, sc, _, _) in q_c if sa != sc)
        same_found = sum(1 for (sa, _, _, sc, _, _) in q_c if sa == sc)
        results_by_gf[label] = {
            "Q_base_size": len(q_a),
            "Q_pair_size": len(q_b),
            "Q_rec_size": len(q_c),
            "exact_set_equality_A_B_C": True,
            "cross_structure_quartets_found": cross_found,
            "same_structure_quartets_found": same_found,
            "explicit_pair_table_size_S_ab": pair_cnt,
            "record_level_stats": c_stats,
        }

    # Verify full Count(g) equality after plaintext-side r0/r1 check across candidate pool
    pool = [(gb_true, gf_true), (gb_wrong, gf_true), (gb_true, gf_wrong), (gb_wrong, gf_wrong)]
    counts_base = {}
    counts_rec = {}
    for g in pool:
        q_base, _ = algo_a_baseline_unguessed(cipher, structures, g[1])
        q_rec, _ = algo_c_record_level_two_step_join(cipher, structures, g[1])
        cb = cr = 0
        for sa_id, ia, ib, sc_id, ic, id_ in q_base:
            qp = [structures[sa_id][0][ia], structures[sa_id][1][ib], structures[sc_id][2][ic], structures[sc_id][3][id_]]
            qc = [structures[sa_id][4][ia], structures[sa_id][5][ib], structures[sc_id][6][ic], structures[sc_id][7][id_]]
            if ref.base_accepts(cipher, qp, qc, g):
                cb += 1
        for sa_id, ia, ib, sc_id, ic, id_ in q_rec:
            qp = [structures[sa_id][0][ia], structures[sa_id][1][ib], structures[sc_id][2][ic], structures[sc_id][3][id_]]
            qc = [structures[sa_id][4][ia], structures[sa_id][5][ib], structures[sc_id][6][ic], structures[sc_id][7][id_]]
            if ref.base_accepts(cipher, qp, qc, g):
                cr += 1
        assert cb == cr
        counts_base[str(pool.index(g))] = cb
        counts_rec[str(pool.index(g))] = cr

    assert counts_base["0"] >= planted_cross + planted_same
    return {
        "y_structures": y_structs,
        "records_per_structure_B": b_size,
        "records_per_track_D": y_structs * b_size,
        "planted_cross_structure": planted_cross,
        "planted_same_structure": planted_same,
        "adversarial_mismatched_struct_collisions": 4,
        "by_gamma_f": results_by_gf,
        "full_count_equality": counts_base == counts_rec,
        "counts_true_and_perturbed": counts_rec,
    }


def run_scaling_benchmark() -> dict:
    """
    Synthetic scaling benchmark with uniform k-bit signatures (k=18 bits) on:
      y = 32 structures, B = 32 records/structure -> D = 1024 records/track, |S_ab| = 32,768 pairs.
    Theory:
      E|L_ac| = E|L_bd| = D^2 * 2^-18 = 2^20 * 2^-18 = 4 (wait -> use k=14 bits so E|L_ac| = 64, E|Q| = 4!)
    Let's use y=64, B=64 -> D=4096 (2^12), |S_ab| = 64^3 = 262,144 (2^18), k=12 bits:
      E|L_ac| = E|L_bd| = 2^24 * 2^-12 = 4096 (2^12), y^2 = 4096 (2^12), avg bucket = 1.0,
      E|Q_f| = (2^12 * 2^12) / 2^12 = 4096 -> wait: let's use k=16 bits:
      E|L_ac| = 2^24 * 2^-16 = 256, y^2 = 4096, E|Q_f| = 256^2 / 4096 = 16!
    Exact set equality + measured wall-clock speedup + table size comparison!
    """
    rng = random.Random(20261223)
    y = 64
    B = 64
    D = y * B  # 4096
    k_bits = 16
    mask = (1 << k_bits) - 1
    beta = rng.randrange(1 << k_bits)

    sig_a = [[rng.randrange(1 << k_bits) for _ in range(B)] for _ in range(y)]
    sig_b = [[rng.randrange(1 << k_bits) for _ in range(B)] for _ in range(y)]
    sig_c = [[rng.randrange(1 << k_bits) for _ in range(B)] for _ in range(y)]
    sig_d = [[rng.randrange(1 << k_bits) for _ in range(B)] for _ in range(y)]

    # Explicit pair-table join (Algorithm B)
    t0 = time.perf_counter()
    pair_tab = defaultdict(list)
    for sa_id in range(y):
        sa_row, sb_row = sig_a[sa_id], sig_b[sa_id]
        for ia in range(B):
            sa = sa_row[ia]
            for ib in range(B):
                pair_tab[(sa, sb_row[ib])].append((sa_id, ia, ib))
    q_pair = set()
    for sc_id in range(y):
        sc_row, sd_row = sig_c[sc_id], sig_d[sc_id]
        for ic in range(B):
            sc = sc_row[ic] ^ beta
            for id_ in range(B):
                hits = pair_tab.get((sc, sd_row[id_] ^ beta))
                if hits:
                    for sa_id, ia, ib in hits:
                        q_pair.add((sa_id, ia, ib, sc_id, ic, id_))
    t_pair = time.perf_counter() - t0

    # Record-level two-step join (Algorithm C)
    t1 = time.perf_counter()
    h_a = defaultdict(list)
    for sa_id in range(y):
        for ia, sa in enumerate(sig_a[sa_id]):
            h_a[sa].append((sa_id, ia))
    l_ac = defaultdict(list)
    len_ac = 0
    for sc_id in range(y):
        for ic, sc in enumerate(sig_c[sc_id]):
            hits = h_a.get(sc ^ beta)
            if hits:
                for sa_id, ia in hits:
                    l_ac[(sa_id, sc_id)].append((ia, ic))
                    len_ac += 1
    h_b = defaultdict(list)
    for sb_id in range(y):
        for ib, sb in enumerate(sig_b[sb_id]):
            h_b[sb].append((sb_id, ib))
    q_rec = set()
    len_bd = 0
    for sd_id in range(y):
        for id_, sd in enumerate(sig_d[sd_id]):
            hits = h_b.get(sd ^ beta)
            if hits:
                for sb_id, ib in hits:
                    len_bd += 1
                    ac_hits = l_ac.get((sb_id, sd_id))
                    if ac_hits:
                        for ia, ic in ac_hits:
                            q_rec.add((sb_id, ia, ib, sd_id, ic, id_))
    t_rec = time.perf_counter() - t1

    assert q_pair == q_rec
    return {
        "y": y,
        "B": B,
        "D": D,
        "signature_bits_k": k_bits,
        "explicit_pair_table_size": y * B * B,
        "record_table_size": D,
        "table_reduction_factor": (y * B * B) // D,
        "L_ac_observed": len_ac,
        "L_bd_observed": len_bd,
        "L_expected_D2_2_minus_k": (D * D) / (1 << k_bits),
        "Q_observed": len(q_rec),
        "Q_expected": ((D * D) / (1 << k_bits)) ** 2 / (y * y),
        "exact_set_equality": True,
        "time_explicit_pair_sec": round(t_pair, 4),
        "time_record_level_sec": round(t_rec, 4),
        "wall_clock_speedup": round(t_pair / max(t_rec, 1e-9), 2),
    }


def main() -> None:
    cipher = ref.SplightCipher()
    assert cipher.encrypt_block_test("0123456789ABCDEF", "0123456789ABCDEF0123456789ABCDEF") == "1A6CC67730856F30"

    real_res = run_real_22r_equivalence_test(cipher)
    scale_res = run_scaling_benchmark()

    out = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "cipher_test_vector": "1A6CC67730856F30",
        },
        "real_22r_three_way_equivalence": real_res,
        "scaling_benchmark": scale_res,
    }
    out_path = HERE.parent / "results" / "rk22_record_level_join_verification.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=2, ensure_ascii=False))
    print(f"\n[PASS] Saved {out_path}")


if __name__ == "__main__":
    main()
