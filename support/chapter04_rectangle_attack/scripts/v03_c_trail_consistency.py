"""V-03-C01: audit exact legacy trail constraints against strengthened RK domain."""
from __future__ import annotations
import argparse
import json
import re
import time
from pathlib import Path
import z3
from v03_enumerate import build_constraints
from v03_model import check, xor, hx, CORE_D, CORE_N, DELTA_K, NABLA_K

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "vendor" / "rk_bd_compact_data_legacy.tex"
EXPECTED = {
    ("U", 8): "01000000",
    ("U", 9): "10000000",
    ("L", 8): "00000000",
    ("L", 9): "00001000",
}
ANCHOR = "A043F9645102B05409859E33DA128E71"


def legacy_records(source):
    pattern = re.compile(
        r"\\rkbdRecord\{([UL])(\d+)\}\{\d+\}\{rk\}\{[^}]*\}\{([^}]+)\}\{([^}]+)\}"
    )
    records = {}
    for trail, round_id, upper, lower in pattern.findall(source):
        key = (trail, int(round_id))
        records[key] = upper if trail == "U" else lower
    return records


def actual_diffs(rkeys):
    data = {}
    for edge, (u, v) in {
        "upper_ab": (0, 1), "upper_cd": (2, 3),
        "lower_ac": (0, 2), "lower_bd": (1, 3)
    }.items():
        data[edge] = [hx(xor(rkeys[u][i], rkeys[v][i])) for i in range(22)]
    return data


def active_positions(pattern):
    return [j for j, char in enumerate(pattern) if char not in "0-"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--timeout-ms", type=int, default=20000)
    args = p.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)

    original = legacy_records(SOURCE.read_text(encoding="utf-8"))
    missing = [str(k) for k, mask in EXPECTED.items() if original.get(k) != mask]
    if missing:
        raise AssertionError(f"Legacy source no longer matches frozen recorded middle activity: {missing}")

    checks, trajectories, masters = check(ANCHOR)
    if not all(checks.values()):
        raise AssertionError("Known strengthened-key witness no longer satisfies all constraints")
    rkeys = [trajectory[1] for trajectory in trajectories]
    observed = actual_diffs(rkeys)

    # Old upper 8-round external trajectory is a concrete nibble differential.
    upper_outer = []
    for local in range(8):
        pattern = original.get(("U", local))
        actual = observed["upper_ab"][local + 2]
        if pattern is None or "-" in pattern:
            raise AssertionError(f"Missing original upper external round {local}")
        upper_outer.append({
            "legacy_local": local, "full_round": local + 2,
            "record": pattern, "actual_upper_ab": actual,
            "actual_upper_cd": observed["upper_cd"][local + 2],
            "matches_both_edges": pattern == actual == observed["upper_cd"][local + 2],
        })

    lower_outer = []
    for local in range(10, 18):
        pattern = original.get(("L", local))
        actual = observed["lower_ac"][local + 2]
        if pattern is None or "-" in pattern:
            raise AssertionError(f"Missing original lower external round {local}")
        lower_outer.append({
            "legacy_local": local, "full_round": local + 2,
            "record": pattern, "actual_lower_ac": actual,
            "actual_lower_bd": observed["lower_bd"][local + 2],
            "matches_both_edges": pattern == actual == observed["lower_bd"][local + 2],
        })

    middle = []
    for local in (8, 9):
        full = local + 2
        for trail, pair_edges in (("U", ("upper_ab", "upper_cd")), ("L", ("lower_ac", "lower_bd"))):
            mask = original[(trail, local)]
            for edge in pair_edges:
                real = observed[edge][full]
                middle.append({
                    "legacy_panel": f"{trail}{local}",
                    "full_round": full,
                    "edge": edge,
                    "legacy_activity_pattern": mask,
                    "legacy_active_positions": active_positions(mask),
                    "new_actual_round_key_difference": real,
                    "new_active_positions": active_positions(real),
                    "activity_compatible": active_positions(mask) == active_positions(real),
                    "legacy_middle_activity_is_not_a_numeric_key_difference": True,
                })

    solver, base, masters_sym, keys, _ = build_constraints(True, True)
    solver.set(timeout=args.timeout_ms)
    proof = []
    for local, position in ((8, 1), (9, 0)):
        full = local + 2
        for u, v, edge in ((0, 1, "upper_ab"), (2, 3, "upper_cd")):
            solver.push()
            solver.add(keys[u][full][position] ^ keys[v][full][position] != 0)
            tic = time.perf_counter()
            status = str(solver.check())
            duration = time.perf_counter() - tic
            solver.pop()
            proof.append({
                "edge": edge, "legacy_local": local, "full_round": full,
                "legacy_required_nonzero_position": position,
                "strengthened_model_plus_legacy_activity": status,
                "seconds": duration,
            })
    if any(rec["strengthened_model_plus_legacy_activity"] == "unknown" for rec in proof):
        outcome = "UNDETERMINED"
    elif all(rec["strengthened_model_plus_legacy_activity"] == "unsat" for rec in proof):
        outcome = "UNSAT_LEGACY_MIDDLE_CONFLICT"
    else:
        outcome = "INCONSISTENT_MODEL_OR_AUDIT"

    if outcome != "UNSAT_LEGACY_MIDDLE_CONFLICT":
        raise AssertionError(f"Expected C01 contradiction, obtained {outcome}")

    result = {
        "task": "V-03-C01",
        "status": "PASS_DEFINITE_LEGACY_MIDDLE_INCOMPATIBILITY",
        "old_characteristic_with_strengthened_domain": "UNSAT",
        "old_characteristic_data_probability_on_strengthened_domain": "zero as an exact old trail event; other/new trail events unassessed",
        "source_path": "Splight_figure_generate/Splight_FIG_tex/test_splight/splight_bd/rk_bd_compact_data.tex",
        "source_file_is_legacy_data": True,
        "source_original_record": "Splight_BD/RK-BD_8-2-8_636/.json/8-2-8.json",
        "legacy_source_master_key_diff_labels": {"upper": CORE_D, "lower": CORE_N},
        "true_full_master_key_diffs": {"delta": DELTA_K, "nabla": NABLA_K},
        "warning_master_key_diffs": "Legacy labels refer to the original core-entry state; do not use them as fixed full-attack master-key differences.",
        "known_strengthened_witness": ANCHOR,
        "known_four_master_keys": masters,
        "upper_outer_round_key_diffs": upper_outer,
        "upper_outer_all_match": all(x["matches_both_edges"] for x in upper_outer),
        "lower_outer_round_key_diffs": lower_outer,
        "lower_outer_all_match": all(x["matches_both_edges"] for x in lower_outer),
        "middle_round_activity": middle,
        "unsat_checks": proof,
        "round_number_shift": 2,
        "scope": "Key-schedule activity contradiction only; does not rule out a different full-data boomerang trail satisfying the revised middle schedule.",
    }
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "task": result["task"], "status": result["status"],
        "upper_outer_match": result["upper_outer_all_match"],
        "lower_outer_match": result["lower_outer_all_match"],
        "middle_activity_compatible": all(x["activity_compatible"] for x in middle),
        "proof_checks": [x["strengthened_model_plus_legacy_activity"] for x in proof]
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
