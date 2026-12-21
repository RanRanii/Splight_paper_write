#!/usr/bin/env python3
"""Independent re-check of the D-03-A-COPT full SAT witness.

Uses only vendor/enc.py (no Z3) to replay:
  - four 18-round key schedules from the witness masters;
  - all recorded key-schedule / round-key / state / layer differences;
  - full 18-round encryption of each of the four data paths.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / "vendor"))
import enc  # noqa: E402

SRC = ROOT / "source_frozen" / "copt_new_8-2-8.json"
RES = ROOT / "results" / "result.json"
OUT = ROOT / "results" / "witness_independent_check.json"

U = ((0, 1), (2, 3))
L = ((0, 2), (1, 3))


def nv(s):
    return [int(c, 16) for c in s]


def hx(a):
    return "".join(f"{x:X}" for x in a)


def xor(a, b):
    return [x ^ y for x, y in zip(a, b)]


def main():
    src = json.loads(SRC.read_text(encoding="utf-8"))
    res = json.loads(RES.read_text(encoding="utf-8"))
    q = next(x for x in res["queries"] if x["name"] == "full_original_concrete_characteristic")
    assert q["status"] == "sat", q["status"]
    w = q["witness"]
    assert w["replay"] == "PASS", w["replay"]
    up, lo = src["diff_upper_trail"], src["diff_lower_trail"]
    P = enc.SplightParams(rounds=18, round_const_start=0)
    masters = w["masters"]
    assert len(masters) == 4

    # 1. master key relations
    dk = nv(up["master_key_diff"])
    nk = nv(lo["master_key_diff"])
    m0, m1, m2, m3 = [nv(m) for m in masters]
    assert xor(m0, m1) == dk
    assert xor(m2, m3) == dk
    assert xor(m0, m2) == nk
    assert xor(m1, m3) == nk

    # 2. four 18-round key schedules
    states, rks = [], []
    for m in masters:
        k = nv(m)
        ss = [k[:]]
        for r in range(18):
            k0, k1, k2, k3 = k[0:8], k[8:16], k[16:24], k[24:32]
            c = enc.round_constant_nibbles(P.round_const_start + r, P)
            nk0 = xor(xor(enc.key_core(k0, P), k1), c)
            k = nk0 + k2 + k3 + k0
            ss.append(k[:])
        ks = enc.key_schedule(m, P)
        assert ks == [s[:8] for s in ss[1:]]
        states.append(ss)
        rks.append(ks)

    # 3. recorded key-state / round-key differences
    def check_pair(u, v, diff, what):
        assert xor(u, v) == diff, what

    for edges, trail, last_ks, rk_off in ((U, up, 8, 0), (L, lo, 18, 10)):
        for a, b in edges:
            for i in range(last_ks + 1):
                check_pair(states[a][i], states[b][i], nv(trail[f"ks_global_{i}"]), f"ks {a}{b} {i}")
            for t in range(8):
                check_pair(rks[a][rk_off + t], rks[b][rk_off + t], nv(trail[f"rk_{t}"]), f"rk {a}{b} {t}")

    # 4. data states: forward replay and boundary/activity differences
    tr = {int(k): [nv(h) for h in v] for k, v in w["data_states"].items()}
    assert sorted(tr) == list(range(19))
    for r in range(18):
        for u in range(4):
            f_out = enc.round_function(tr[r][u][:8], rks[u][r], P)
            mixed = xor(f_out, tr[r][u][8:])
            nxt = mixed[2:] + mixed[:2] + tr[r][u][:8]
            assert nxt == tr[r + 1][u], f"round replay {u} {r}"
    for a, b in U:
        for r in range(9):
            check_pair(tr[r][a], tr[r][b], nv(up[f"x_{r}"]), f"upper X{r}")
    for a, b in L:
        for r in range(10, 19):
            check_pair(tr[r][a], tr[r][b], nv(lo[f"x_{r - 10}"]), f"lower X{r}")

    # 5. layer differences y / l / ak / z
    for edges, trail, offset in ((U, up, 0), (L, lo, 10)):
        for t in range(8):
            r = t + offset
            layer = []
            for u in range(4):
                y = enc.s_layer(tr[r][u][:8], P)
                l = enc.linear_layer(y, P)
                ak = xor(l, rks[u][r])
                z = enc.s_layer(ak, P)
                layer.append({"y": y, "l": l, "ak": ak, "z": z})
            for a, b in edges:
                for name in ("y", "l", "ak", "z"):
                    check_pair(layer[a][name], layer[b][name], nv(trail[f"{name}_{t}"]), f"{name} {r} {a}{b}")

    out = {
        "status": "PASS",
        "source": "results/result.json :: full_original_concrete_characteristic",
        "masters": masters,
        "upper_master_diff": up["master_key_diff"],
        "lower_master_diff": lo["master_key_diff"],
        "checks": ["master_xor", "key_schedules", "ks_global_diffs", "rk_diffs", "round_replay", "state_diffs", "layer_diffs"],
        "middle_rk_differences": w.get("middle_rk_differences"),
    }
    OUT.write_text(json.dumps(out, indent=2) + chr(10), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
