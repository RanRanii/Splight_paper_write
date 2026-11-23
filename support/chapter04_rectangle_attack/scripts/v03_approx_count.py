"""Projected ApproxMC counting for V-03-A and V-03-B."""
from __future__ import annotations
import argparse, hashlib, json, math, secrets, sys, time
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
import pyapproxmc
import z3
from v03_enumerate import build_constraints, project_joint, project_f
from v03_model import DELTA_K, NABLA_K, IMPL, check, hx, _module, _params

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_ENC_SHA256 = "5308c1fecff2646e096f7a273af11324513f065d9c48d5d74d14b4e6d9f79fa0"
REFERENCE_V03_ENC_SHA256 = "feeeaf368c0634b606221f00360d9bae7fba6e2ea6a16abbe68115bfe39d8867"
THETA_SUPPORT = (0, 1, 2, 3, 8, 9, 10, 11)
R_NUM = {0:337, 8:337, 1:290, 9:290, 2:279, 10:279, 3:261, 11:261}
R_DEN = 4096

@dataclass
class CNF:
    clauses: list
    ids: dict
    projection: list
    theta: list
    nvars: int

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def atomic_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)

def fstr(x):
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"

def log2f(x):
    return None if x <= 0 else math.log2(x.numerator) - math.log2(x.denominator)

def flatten_and(e):
    if z3.is_and(e):
        for c in e.children():
            yield from flatten_and(c)
    else:
        yield e

def make_cnf(assertions, projection_aliases, theta_aliases):
    g = z3.Goal()
    g.add(*assertions)
    res = z3.Then("simplify", "bit-blast", "tseitin-cnf")(g)
    if len(res) != 1:
        raise RuntimeError(f"CNF conversion produced {len(res)} subgoals, expected one")
    ids, clauses = {}, []

    def var(atom):
        if not z3.is_const(atom) or atom.sort().kind() != z3.Z3_BOOL_SORT:
            raise TypeError(f"Unexpected non-Boolean CNF atom: {atom}")
        name = str(atom.decl().name())
        if name not in ids:
            ids[name] = len(ids) + 1
        return ids[name]

    for formula in res[0]:
        for ce in flatten_and(formula):
            if z3.is_true(ce):
                continue
            if z3.is_false(ce):
                clauses.append([])
                continue
            lits = ce.children() if z3.is_or(ce) else [ce]
            clause, taut = [], False
            for lit in lits:
                if z3.is_true(lit):
                    taut = True
                    break
                if z3.is_false(lit):
                    continue
                atom, sign = (lit.arg(0), -1) if z3.is_not(lit) else (lit, 1)
                v = sign * var(atom)
                if -v in clause:
                    taut = True
                    break
                clause.append(v)
            if not taut:
                clauses.append(clause)

    def aliases(xs, label):
        out = []
        for x in xs:
            name = str(x.decl().name())
            if name not in ids:
                raise RuntimeError(f"{label} alias lost during CNF conversion: {name}")
            out.append(ids[name])
        return out

    p, t = aliases(projection_aliases, "projection"), aliases(theta_aliases, "theta")
    if not p or len(set(p)) != len(p):
        raise RuntimeError("Projection aliases are empty or duplicated")
    if t and (len(t) != 4 or len(set(t)) != 4):
        raise RuntimeError("Theta aliases must be four distinct Boolean variables")
    return CNF(clauses, ids, p, t, len(ids))

def write_dimacs(path, cnf):
    with path.open("w", encoding="ascii", newline="\n") as f:
        f.write(f"p cnf {cnf.nvars} {len(cnf.clauses)}\n")
        for c in cnf.clauses:
            f.write((" ".join(map(str, c)) + " " if c else "") + "0\n")

def verify_theta_support(solver, theta_expr, profile):
    """Re-check all 16 theta values exactly in the current profile model."""
    support = {}
    sat_values = set()
    for value in range(16):
        solver.push()
        solver.add(theta_expr == z3.BitVecVal(value, 4))
        status = solver.check()
        solver.pop()
        if status == z3.sat:
            support[f"{value:X}"] = "sat"
            sat_values.add(value)
        elif status == z3.unsat:
            support[f"{value:X}"] = "unsat"
        else:
            raise RuntimeError(
                f"{profile}: theta={value:X} returned UNKNOWN; "
                "cannot treat the support as complete"
            )
    expected = set(THETA_SUPPORT) if profile == "with_middle" else set(range(16))
    if sat_values != expected:
        raise RuntimeError(
            f"{profile}: exact theta support changed; "
            f"expected {sorted(expected)}, obtained {sorted(sat_values)}"
        )
    return {
        "profile": profile,
        "status": "PASS_EXACT_16_VALUE_SUPPORT",
        "sat": [f"{x:X}" for x in sorted(sat_values)],
        "unsat": [f"{x:X}" for x in range(16) if x not in sat_values],
        "unknown": [],
        "scope": "existential support only; not a distribution or count",
    }

def build_profile(middle, outdir):
    name = "with_middle" if middle else "baseline"
    d = outdir / name
    d.mkdir(parents=True, exist_ok=False)
    solver, base, _, keys, _ = build_constraints(middle, True)
    # Match the archived V-03 support-query timeout; UNKNOWN is a hard stop.
    solver.set(timeout=15000)
    p_alias = []
    for j, nib in enumerate(base):
        for b in range(4):
            a = z3.Bool(f"v03_proj_k_{j:02d}_{b}")
            solver.add(a == (z3.Extract(b, b, nib) == z3.BitVecVal(1, 1)))
            p_alias.append(a)
    t_alias = []
    for b in range(4):
        a = z3.Bool(f"v03_proj_theta_{b}")
        solver.add(a == (z3.Extract(b, b, keys[0][10][1]) == z3.BitVecVal(1, 1)))
        t_alias.append(a)
    theta_support = verify_theta_support(solver, keys[0][10][1], name)
    atomic_json(d / "theta_support.json", theta_support)
    smt = d / "constraints_with_projection_aliases.smt2"
    smt.write_text(solver.to_smt2(), encoding="utf-8")
    cnf = make_cnf(list(solver.assertions()), p_alias, t_alias)
    if len(cnf.projection) != 128 or len(set(cnf.projection)) != 128:
        raise RuntimeError(
            f"{name}: projected base-key set must contain exactly 128 distinct variables; "
            f"got {len(cnf.projection)}"
        )
    write_dimacs(d / "formula.cnf", cnf)
    mapping = {
        "projection_semantics":"128 bits of tagged base master key K",
        "theta_semantics":"theta = RK_10^(a)[1], bit aliases listed least-significant first",
        "theta_support_exact":theta_support,
        "projection_variables":[{"nibble":j,"bit_lsb":b,"cnf_var":cnf.projection[4*j+b]} for j in range(32) for b in range(4)],
        "theta_variables":[{"bit_lsb":b,"cnf_var":cnf.theta[b]} for b in range(4)],
        "cnf_variables":cnf.nvars, "cnf_clauses":len(cnf.clauses),
        "cnf_sha256":sha(d/"formula.cnf"), "smt2_sha256":sha(smt)
    }
    atomic_json(d/"variable_map.json", mapping)
    atomic_json(d/"manifest.json", {
        "profile":name, "delta_K":DELTA_K, "nabla_K":NABLA_K,
        "counted_object":"distinct tagged base master keys K",
        "projected_variables":"exactly 128 base-key bits; all schedule/Tseitin variables existentially projected away",
        "theta_support_exact":theta_support,
        **mapping
    })
    return cnf, mapping

def parse_count(raw):
    if isinstance(raw, (tuple, list)) and len(raw) == 2:
        cells, hashes = int(raw[0]), int(raw[1])
        return Fraction(cells * (2**hashes), 1) if hashes >= 0 else Fraction(cells, 2**(-hashes))
    if isinstance(raw, int):
        return Fraction(raw, 1)
    if hasattr(raw, "numerator") and hasattr(raw, "denominator"):
        return Fraction(int(raw.numerator), int(raw.denominator))
    raise TypeError(f"Unknown ApproxMC return: {type(raw)} {raw!r}")

def count_once(cnf, label, seed, epsilon, delta, units=None):
    c = pyapproxmc.Counter(seed=seed, epsilon=epsilon, delta=delta)
    start = time.perf_counter()
    try:
        for clause in cnf.clauses:
            c.add_clause(clause)
        for u in units or []:
            c.add_clause([u])
        raw = c.count(cnf.projection)
    finally:
        if hasattr(c, "delete"):
            c.delete()
    elapsed = time.perf_counter() - start
    estimate = parse_count(raw)
    if estimate <= 0:
        raise RuntimeError(f"{label}: non-positive count returned for a satisfiable theta slice")
    factor = Fraction(1) + Fraction(str(epsilon))
    lo, hi = estimate/factor, estimate*factor
    return {
        "label":label, "seed":seed, "epsilon":epsilon, "delta":delta,
        "raw_return":list(raw) if isinstance(raw,(tuple,list)) else raw,
        "estimate":fstr(estimate), "estimate_log2":log2f(estimate),
        "pac_interval":[fstr(lo),fstr(hi)],
        "pac_interval_log2":[log2f(lo),log2f(hi)],
        "elapsed_seconds":elapsed, "projection_size":len(cnf.projection),
        "cnf_variables":cnf.nvars, "cnf_clauses":len(cnf.clauses),
        "_est":estimate, "_lo":lo, "_hi":hi
    }

def self_test(epsilon, delta, outdir):
    """Cross-check projected and full CNF counts on a known small formula."""
    xs = [z3.Bool(f"v03_self_x_{i}") for i in range(8)]
    parity = [z3.Bool(f"v03_self_parity_{i}") for i in range(4)]
    free_a, free_b = z3.Bools("v03_self_free_a v03_self_free_b")
    solver = z3.Solver()
    for i in range(4):
        solver.add(parity[i] == z3.Xor(xs[2*i], xs[2*i+1]))
    # Two non-projected variables are related but remain jointly free.
    # Thus every projected x-assignment has two CNF extensions.
    solver.add(free_a == free_b)
    cnf = make_cnf(list(solver.assertions()), xs, [])

    cnf_vars = [z3.Bool(f"v03_self_cnf_{i}") for i in range(1, cnf.nvars + 1)]
    cnf_solver = z3.Solver()
    for clause in cnf.clauses:
        literals = [
            cnf_vars[abs(lit)-1] if lit > 0 else z3.Not(cnf_vars[abs(lit)-1])
            for lit in clause
        ]
        cnf_solver.add(z3.Or(*literals) if literals else z3.BoolVal(False))

    exact_projected = 0
    for assignment in range(1 << len(cnf.projection)):
        cnf_solver.push()
        for bit, var in enumerate(cnf.projection):
            cnf_solver.add(cnf_vars[var-1] == z3.BoolVal(bool((assignment >> bit) & 1)))
        if cnf_solver.check() == z3.sat:
            exact_projected += 1
        cnf_solver.pop()

    # Count every satisfying assignment of the small CNF, blocking full models.
    all_solver = z3.Solver()
    for clause in cnf.clauses:
        literals = [
            cnf_vars[abs(lit)-1] if lit > 0 else z3.Not(cnf_vars[abs(lit)-1])
            for lit in clause
        ]
        all_solver.add(z3.Or(*literals) if literals else z3.BoolVal(False))
    exact_all = 0
    while all_solver.check() == z3.sat:
        model = all_solver.model()
        exact_all += 1
        block = [
            var != model.eval(var, model_completion=True)
            for var in cnf_vars
        ]
        all_solver.add(z3.Or(*block))

    c = pyapproxmc.Counter(seed=20261123, epsilon=epsilon, delta=delta)
    try:
        for clause in cnf.clauses:
            c.add_clause(clause)
        # The production path always passes the explicit 128-bit projection.
        raw_projected = c.count(cnf.projection)
    finally:
        if hasattr(c, "delete"):
            c.delete()
    estimate_projected = parse_count(raw_projected)
    factor = Fraction(1) + Fraction(str(epsilon))
    projected_ok = (
        Fraction(exact_projected, 1) / factor
        <= estimate_projected
        <= Fraction(exact_projected, 1) * factor
    )
    projection_semantics_ok = exact_all > exact_projected
    debug = {
        "exact_projected_count_by_z3": exact_projected,
        "exact_all_cnf_models_by_z3": exact_all,
        "approxmc_explicit_projection_raw": list(raw_projected) if isinstance(raw_projected, (tuple, list)) else raw_projected,
        "approxmc_explicit_projection_estimate": fstr(estimate_projected),
        "projection_ids": cnf.projection,
        "cnf_variables": cnf.nvars,
        "cnf_clauses": len(cnf.clauses),
        "projection_size": len(cnf.projection),
        "projected_interval_check": projected_ok,
        "projection_discards_free_auxiliary_multiplicity": projection_semantics_ok,
        "note": "Only the explicit projection API is used and validated here; production counting also always supplies the explicit 128-bit master-key projection.",
    }
    atomic_json(outdir / "self_test_debug.json", debug)
    if exact_projected != 256:
        raise AssertionError(f"Expected exactly 256 projected assignments, got {exact_projected}")
    if not projection_semantics_ok:
        raise AssertionError(f"Self-test did not create non-projected auxiliary multiplicity: {debug}")
    if not projected_ok:
        raise AssertionError(f"ApproxMC explicit-projection self-test failed: {debug}")
    return {"status":"PASS", **debug}

def source_equivalence_audit():
    """Replay every archived corrected-V03 witness with the vendored source.

    The historical enc.py bytes are not in the repository, so this is an
    explicit behavioral regression, not a claim of byte-for-byte identity.
    """
    archive = ROOT / "artifacts" / "rk" / "v03_corrected_20261123"
    cases = [
        ("baseline", archive / "count_baseline" / "witnesses.jsonl", False),
        ("with_middle", archive / "count_with_middle" / "witnesses.jsonl", True),
    ]
    records_seen = 0
    unique_base_keys = set()
    sbox_inputs = {3: set(), 7: set()}
    per_case = {}

    for name, path, middle_required in cases:
        if not path.is_file():
            raise FileNotFoundError(f"Missing archived V-03 witness file: {path}")
        case_count = 0
        with path.open("r", encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                record = json.loads(line)
                master = record["base_key"]
                checks, trajectories, masters = check(master)
                if masters != record["masters_abcd"]:
                    raise AssertionError(f"{name}:{line_number}: derived four master keys differ")
                base_ok = all(v for k, v in checks.items() if not k.startswith("middle_"))
                middle_ok = all(v for k, v in checks.items() if k.startswith("middle_"))
                if checks != record["checks"]:
                    raise AssertionError(f"{name}:{line_number}: predicate results differ")
                if record["in_base"] != base_ok or record["in_middle"] != middle_ok:
                    raise AssertionError(f"{name}:{line_number}: domain flags differ")
                if not base_ok or (middle_required and not middle_ok):
                    raise AssertionError(f"{name}:{line_number}: archived witness fails its domain")

                model_round_keys = [t[1] for t in trajectories]
                external_round_keys = [_module["key_schedule"](k, _params) for k in masters]
                if model_round_keys != external_round_keys:
                    raise AssertionError(f"{name}:{line_number}: current external key_schedule mismatch")
                serialized = [[hx(row) for row in track] for track in model_round_keys]
                if serialized != record["round_keys_abcd"]:
                    raise AssertionError(f"{name}:{line_number}: archived round-key trace mismatch")
                if record.get("external_replay") != "PASS":
                    raise AssertionError(f"{name}:{line_number}: archived external replay flag missing")
                if record["joint_projection"] != project_joint(model_round_keys):
                    raise AssertionError(f"{name}:{line_number}: joint projection mismatch")
                if record["ciphertext_projection"] != project_f(model_round_keys):
                    raise AssertionError(f"{name}:{line_number}: ciphertext projection mismatch")
                if record["theta"] != f"{model_round_keys[0][10][1]:X}":
                    raise AssertionError(f"{name}:{line_number}: theta mismatch")

                for states, _ in trajectories:
                    for round_index in range(22):
                        first_branch = states[round_index][0]
                        sbox_inputs[3].add(first_branch[3])
                        sbox_inputs[7].add(first_branch[7])

                unique_base_keys.add(master)
                records_seen += 1
                case_count += 1
        per_case[name] = {"records_replayed": case_count, "status": "PASS"}

    if records_seen != 2048:
        raise AssertionError(f"Expected 2048 archived witnesses, found {records_seen}")
    coverage = {str(pos): sorted(values) for pos, values in sbox_inputs.items()}
    if any(values != set(range(16)) for values in sbox_inputs.values()):
        raise AssertionError(f"Archived witnesses did not cover all S-box inputs: {coverage}")

    return {
        "status": "PASS_WITNESS_BEHAVIORAL_REPLAY",
        "historical_source_hash": REFERENCE_V03_ENC_SHA256,
        "current_source_hash": sha(IMPL),
        "byte_for_byte_source_identity": sha(IMPL) == REFERENCE_V03_ENC_SHA256,
        "historical_source_bytes_available": False,
        "records_replayed": records_seen,
        "unique_base_keys": len(unique_base_keys),
        "derived_key_schedule_traces_replayed": 4 * records_seen,
        "all_22_rounds_checked_per_track": True,
        "sbox_input_coverage": coverage,
        "coverage_interpretation": "Both key-schedule S-box input positions cover all 16 nibble values across archived witnesses. This is behavioral regression evidence, not recovery of the historical source file.",
        "cases": per_case,
    }

def theta_units(theta_vars, theta):
    """Return unit literals fixing a four-bit theta alias in LSB-first order."""
    if not (0 <= theta < 16) or len(theta_vars) != 4:
        raise ValueError("theta must be a 4-bit value and theta_vars must have length 4")
    return [
        var if ((theta >> bit) & 1) else -var
        for bit, var in enumerate(theta_vars)
    ]

def public_record(record):
    """Remove internal Fraction objects before JSON serialization."""
    return {key: value for key, value in record.items() if not key.startswith("_")}

def derive(records, epsilon, delta):
    b, m = records["baseline_total"], records["middle_total"]
    if m["_lo"] > b["_hi"]:
        raise RuntimeError("PAC intervals contradict the proven middle-domain subset relation")
    known_upper = Fraction(9 * 2**121)
    if m["_lo"] > known_upper:
        raise RuntimeError("PAC lower bound exceeds the known marginal-support upper bound")
    tr = {t:records[f"middle_theta_{t:X}"] for t in THETA_SUPPORT}
    lo = {t:tr[t]["_lo"] for t in THETA_SUPPORT}
    hi = {t:tr[t]["_hi"] for t in THETA_SUPPORT}
    est = {t:tr[t]["_est"] for t in THETA_SUPPORT}
    sum_lo, sum_hi = sum(lo.values(),Fraction(0)), sum(hi.values(),Fraction(0))
    sum_est = sum(est.values(),Fraction(0))
    if not (sum_lo <= m["_hi"] and m["_lo"] <= sum_hi):
        raise RuntimeError("Theta-slice PAC intervals do not overlap the middle-domain total")
    pi = {t:est[t]/sum_est for t in THETA_SUPPORT}
    pi_bounds = {}
    for t in THETA_SUPPORT:
        other_hi = sum(hi[s] for s in THETA_SUPPORT if s != t)
        other_lo = sum(lo[s] for s in THETA_SUPPORT if s != t)
        pi_bounds[t] = (lo[t]/(lo[t]+other_hi), hi[t]/(hi[t]+other_lo))
    rv = {t:Fraction(R_NUM[t],R_DEN) for t in THETA_SUPPORT}
    r_point = sum((pi[t]*rv[t] for t in THETA_SUPPORT),Fraction(0))
    corners = []
    for mask in range(1 << len(THETA_SUPPORT)):
        weights = {t:(hi[t] if (mask>>i)&1 else lo[t]) for i,t in enumerate(THETA_SUPPORT)}
        total = sum(weights.values(),Fraction(0))
        corners.append(sum((weights[t]*rv[t] for t in THETA_SUPPORT),Fraction(0))/total)
    rlo,rhi = min(corners),max(corners)
    ratio = m["_est"]/b["_est"]
    ratio_bounds = (m["_lo"]/b["_hi"],m["_hi"]/b["_lo"])
    n_runs = 2+len(THETA_SUPPORT)
    family_fail = min(1.0,n_runs*delta)
    return {
        "domain_counts":{
            "baseline":{"estimate":fstr(b["_est"]),"log2":log2f(b["_est"]),"pac_interval":[fstr(b["_lo"]),fstr(b["_hi"])],"pac_log2":[log2f(b["_lo"]),log2f(b["_hi"])]},
            "with_middle":{"estimate":fstr(m["_est"]),"log2":log2f(m["_est"]),"pac_interval":[fstr(m["_lo"]),fstr(m["_hi"])],"pac_log2":[log2f(m["_lo"]),log2f(m["_hi"])]},
            "middle_over_baseline":{"point":float(ratio),"interval":[float(ratio_bounds[0]),float(ratio_bounds[1])],"interval_exact":[fstr(ratio_bounds[0]),fstr(ratio_bounds[1])]}
        },
        "theta_weights_middle":{
            f"{t:X}":{"count_estimate":fstr(est[t]),"pi_estimate":float(pi[t]),"pi_interval":[float(pi_bounds[t][0]),float(pi_bounds[t][1])],"pi_interval_exact":[fstr(pi_bounds[t][0]),fstr(pi_bounds[t][1])]}
            for t in THETA_SUPPORT
        },
        "theta_sum_check":{"status":"PASS","sum_estimates":fstr(sum_est),"sum_interval":[fstr(sum_lo),fstr(sum_hi)],"middle_total_interval":[fstr(m["_lo"]),fstr(m["_hi"])]},
        "rbar_middle":{
            "point":fstr(r_point),"decimal":float(r_point),"log2":log2f(r_point),
            "pac_interval":[fstr(rlo),fstr(rhi)],"pac_interval_decimal":[float(rlo),float(rhi)],
            "conditional_product_2_minus_52":{"point":fstr(r_point/2**52),"interval":[fstr(rlo/2**52),fstr(rhi/2**52)],"warning":"Conditional on the external 2^-52 factor and probability-combination assumptions; not a global attack probability."}
        },
        "pac_guarantee":{
            "method":"ApproxMC projected model counting","epsilon":epsilon,"delta_per_run":delta,
            "number_of_runs":n_runs,"union_bound_failure_probability":family_fail,
            "familywise_success_probability_lower_bound":1-family_fail
        }
    }

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--outdir",type=Path,default=ROOT/"artifacts/rk/v03_ab_approx_20261123")
    p.add_argument("--epsilon",type=float,default=0.2)
    p.add_argument("--delta",type=float,default=0.005)
    a=p.parse_args(argv)
    if not (0<a.epsilon<=1 and 0<a.delta<1):
        p.error("Require 0 < epsilon <= 1 and 0 < delta < 1")
    if a.outdir.exists() and any(a.outdir.iterdir()):
        raise FileExistsError(f"Use a new output directory: {a.outdir}")
    a.outdir.mkdir(parents=True,exist_ok=True)
    enc_hash=sha(IMPL)
    if enc_hash != EXPECTED_ENC_SHA256:
        raise RuntimeError(f"Vendored enc.py SHA-256 mismatch: expected {EXPECTED_ENC_SHA256}, got {enc_hash}")
    source_audit=source_equivalence_audit()
    atomic_json(a.outdir/"source_equivalence_audit.json",source_audit)
    test=self_test(a.epsilon,a.delta,a.outdir)
    atomic_json(a.outdir/"self_test.json",test)
    manifest={
        "study_date":"2026-11-23","recorded_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),
        "python":sys.version,"z3":z3.get_version_string(),
        "pyapproxmc":getattr(pyapproxmc,"__version__","unknown"),
        "implementation_sha256":enc_hash,"implementation_path":str(IMPL),
        "historical_v03_implementation_sha256":REFERENCE_V03_ENC_SHA256,
        "historical_source_hash_match":enc_hash == REFERENCE_V03_ENC_SHA256,
        "source_equivalence_audit":source_audit,
        "source_repo":"RanRanii/Splight_figure_generate",
        "source_commit":"96bb1dc35b2399042cf381b810700cd6e49aa94c",
        "source_path":"Splight_implement_py/enc.py",
        "delta_K":DELTA_K,"nabla_K":NABLA_K,"epsilon":a.epsilon,"delta_per_run":a.delta,
        "theta_support_query_timeout_ms":15000,
        "projected_object":"128 bits of tagged base master key K",
        "theta_support":[f"{t:X}" for t in THETA_SUPPORT],
        "local_probability_table":{f"{t:X}":f"{R_NUM[t]}/{R_DEN}" for t in THETA_SUPPORT},
        "self_test":test
    }
    atomic_json(a.outdir/"run_manifest.json",manifest)
    progress={"status":"RUNNING","completed":{}}
    atomic_json(a.outdir/"progress.json",progress)
    cnf_b,map_b=build_profile(False,a.outdir)
    cnf_m,map_m=build_profile(True,a.outdir)
    atomic_json(a.outdir/"profile_manifests.json",{"baseline":map_b,"with_middle":map_m})
    used=set()
    def seed():
        while True:
            x=secrets.randbelow(2**31-1)+1
            if x not in used:
                used.add(x); return x
    records={}
    def run(label,cnf,units=None):
        r=count_once(cnf,label,seed(),a.epsilon,a.delta,units)
        records[label]=r
        progress["completed"][label]=public_record(r)
        atomic_json(a.outdir/"progress.json",progress)
        print(f"{label}: log2={r['estimate_log2']:.6f}, seconds={r['elapsed_seconds']:.1f}",flush=True)
    run("baseline_total",cnf_b)
    run("middle_total",cnf_m)
    for t in THETA_SUPPORT:
        run(f"middle_theta_{t:X}",cnf_m,theta_units(cnf_m.theta,t))
    summary=derive(records,a.epsilon,a.delta)
    result={
        "status":"COMPLETE_APPROXIMATE",
        "scope":"V-03-A and V-03-B only; no complete data-path or four-path probability proof",
        "manifest":manifest,"summary":summary,
        "counts":{k:public_record(v) for k,v in records.items()}
    }
    atomic_json(a.outdir/"result.json",result)
    report=[
        "# V-03-A / V-03-B：Projected Approximate Model Counting","",
        f"- Status: {result['status']}",
        f"- ApproxMC epsilon={a.epsilon}, delta per run={a.delta}",
        f"- Family-wise success-probability lower bound={summary['pac_guarantee']['familywise_success_probability_lower_bound']:.4f}",
        f"- Implementation SHA-256={enc_hash}","",
        "## V-03-A：domain sizes","",
        "| Domain | Approximate count | log2 estimate | PAC interval |",
        "|---|---:|---:|---:|"
    ]
    for key,label in (("baseline_total","Omega_K^(0)"),("middle_total","Omega_K^(m)")):
        r=records[key]
        report.append(f"| {label} | {r['estimate']} | {r['estimate_log2']:.6f} | [{r['pac_interval'][0]}, {r['pac_interval'][1]}] |")
    report += ["","## V-03-B：theta weights in the strengthened domain","","| theta | Approximate key count | pi_m estimate | pi_m PAC interval | r_RK(theta) |","|---:|---:|---:|---:|---:|"]
    for t in THETA_SUPPORT:
        r=records[f"middle_theta_{t:X}"]
        d=summary["theta_weights_middle"][f"{t:X}"]
        report.append(f"| {t:X} | {r['estimate']} | {d['pi_estimate']:.8f} | [{d['pi_interval'][0]:.8f}, {d['pi_interval'][1]:.8f}] | {R_NUM[t]}/{R_DEN} |")
    rb=summary["rbar_middle"]
    report += ["",f"Weighted local probability estimate: {rb['point']} = {rb['decimal']:.12g}.",
               f"PAC interval: [{rb['pac_interval'][0]}, {rb['pac_interval'][1]}].","",
               "## Interpretation limits","",
               "- These are PAC approximate projected counts, not exact #SAT counts.",
               "- The theta weights assume uniform sampling over the strengthened key domain.",
               "- The historical enc.py bytes were not recovered. The vendored source has a different file hash but passed behavioral replay against all 2,048 archived corrected-V03 witnesses, including all 16 S-box inputs at both key-schedule S-box positions; this is not byte-for-byte source identity.",
               "- The local two-round probability table is reused; external-event-conditioned data uniformity and the complete four-path probability combination remain unproved.",
               "- No paper chapter is modified by this run.",""]
    (a.outdir/"report.md").write_text("\n".join(report),encoding="utf-8")
    progress["status"]=result["status"]
    atomic_json(a.outdir/"progress.json",progress)
    print(json.dumps({"status":result["status"],"domain_log2":{"baseline":summary["domain_counts"]["baseline"]["log2"],"middle":summary["domain_counts"]["with_middle"]["log2"]},"rbar_middle":rb,"familywise_success_probability_lower_bound":summary["pac_guarantee"]["familywise_success_probability_lower_bound"]},indent=2),flush=True)
    return 0

if __name__=="__main__":
    raise SystemExit(main())
