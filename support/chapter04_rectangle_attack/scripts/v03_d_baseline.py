"""D-01: freeze a single attack-instance policy and audit old outer schedule constraints.

All SAT queries count/inspect actual tagged base master keys in Omega_m.
A returned SAT for an external difference mismatch is a counterexample to
universality, not a failure of the frozen instance or the boomerang attack.
"""
from __future__ import annotations
import argparse
import json
import time
from pathlib import Path
import z3
from v03_enumerate import build_constraints
from v03_model import DELTA_K, NABLA_K, check, hx, xor
from v03_evidence import key_from_model

ROOT=Path(__file__).resolve().parents[1]
LEGACY=ROOT/"artifacts/rk/v03_d_20261124/source_frozen/original_8-2-8.json"
ANCHOR="A043F9645102B05409859E33DA128E71"
UPPER_EDGES=((0,1),(2,3))
LOWER_EDGES=((0,2),(1,3))


def get_paths():
    source=json.loads(LEGACY.read_text(encoding="utf-8"))
    upper=source["diff_upper_trail"]
    lower=source["diff_lower_trail"]
    if int(upper["nrounds"])!=8 or int(lower["nrounds"])!=8:
        raise AssertionError("Unexpected legacy outer round count")
    return source,upper,lower


def exact_path_data(trail, offset):
    return {
      "round_offset":offset,
      "x_differences":[trail[f"x_{i}"].upper() for i in range(9)],
      "rk_differences":[trail[f"rk_{i}"].upper() for i in range(8)],
      "round_state_weight":[trail[f"rw_{i}"] for i in range(8)],
      "round_key_schedule_weight":[trail[f"kw_{i}"] for i in range(8)],
    }


def validate_real_witness(p):
    checks, traj,masters=check(ANCHOR)
    if not all(checks.values()):
        raise AssertionError("Frozen key witness no longer satisfies Omega_m")
    rkeys=[t[1] for t in traj]
    mismatches=[]
    for section, edges in (("upper",UPPER_EDGES),("lower",LOWER_EDGES)):
        record=p[section]
        for edge in edges:
            u,v=edge
            for j,exp in enumerate(record["rk_differences"]):
                actual=hx(xor(rkeys[u][record["round_offset"]+j],
                              rkeys[v][record["round_offset"]+j]))
                if actual!=exp:
                    mismatches.append([section,list(edge),j,exp,actual])
    if mismatches:
        raise AssertionError(f"Legacy external pair round key differs under Omega_m anchor: {mismatches}")
    return {"base_key":ANCHOR,"four_master_keys":masters,
            "actual_external_schedule_matches_both_upper_and_lower_edges":True}


def universal_schedule_check(path,edges,timeout_ms):
    solver,base,_,keys,_=build_constraints(True,return_states=True)
    solver.set(timeout=timeout_ms)
    mismatch=[]
    for u,v in edges:
        for j,expected in enumerate(path["rk_differences"]):
            i=path["round_offset"]+j
            nibs=[int(ch,16) for ch in expected]
            mismatch.extend(
                (keys[u][i][k]^keys[v][i][k])!=nibs[k]
                for k in range(8)
            )
    solver.add(z3.Or(*mismatch))
    began=time.perf_counter()
    status=solver.check()
    out={
      "query":"exist K in Omega_m whose projected outer round key difference differs from frozen legacy",
      "status":str(status),
      "interpretation":(
        "UNIVERSAL_EQUALITY_PROVED" if status==z3.unsat
        else "COUNTEREXAMPLE_FOUND" if status==z3.sat
        else "UNDETERMINED"),
      "seconds":time.perf_counter()-began,
    }
    if status==z3.sat:
        m=solver.model()
        key=key_from_model(m,base)
        checks,traj,ms=check(key)
        if not all(checks.values()):
            raise AssertionError("Found counterexample was not in Omega_m")
        out["base_key_counterexample"]=key
        actual=[t[1] for t in traj]
        diffs=[]
        for u,v in edges:
            for j,exp in enumerate(path["rk_differences"]):
                i=path["round_offset"]+j
                a=hx(xor(actual[u][i],actual[v][i]))
                if a!=exp:
                    diffs.append({"edge":[u,v],"round":i,"expected":exp,"observed":a})
        if not diffs:
            raise AssertionError("SAT counterexample is not reproducible")
        out["concrete_replay_differences"]=diffs
    if status==z3.unknown:
        out["reason_unknown"]=solver.reason_unknown()
    return out


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--timeout-ms",type=int,default=30000)
    args=p.parse_args()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    source,upper,lower=get_paths()
    P={"upper":exact_path_data(upper,2),"lower":exact_path_data(lower,12)}
    for key in ("upper","lower"):
        details=P[key]
        def weight(v):
            return sum(-float(x) for x in v)
        details["state_weight"]=weight(details["round_state_weight"])
        details["key_schedule_weight"]=weight(details["round_key_schedule_weight"])
        details["legacy_total_weight"]=float((upper if key=="upper" else lower)["total_weight"])
        if abs(details["legacy_total_weight"]-(details["state_weight"]+details["key_schedule_weight"]))>1e-6:
            raise AssertionError("Expected path decomposition mismatch")
    replay=validate_real_witness(P)
    universal={
        "upper":universal_schedule_check(P["upper"],UPPER_EDGES,args.timeout_ms),
        "lower":universal_schedule_check(P["lower"],LOWER_EDGES,args.timeout_ms),
    }
    result={
        "task":"V-03-D01",
        "status":"BASELINE_A_SELECTED_OLD_MIDDLE_TRAIL_EXCLUDED",
        "study_policy":"Plan A: freeze fixed 22-round master differences and Omega_m; original E0 and E1 data characteristics are candidate outer trails, but original U8 and U9 key activity is discarded and cannot define the same middle.",
        "full_key_differences":{"delta":DELTA_K,"nabla":NABLA_K},
        "original_core_key_differences":{
          "upper":upper["master_key_diff"],
          "lower":lower["master_key_diff"],
          "warning":"These describe original local core entry KS0; not full 22-round master-key differences."},
        "legacy_middle_conflict":"Previously four concrete UNSAT checks (C01) for upper local U8[1] and U9[0], mapped to full rounds 10,11; not repeated as a new path proof.",
        "real_witness":replay,
        "outer_trails":P,
        "outer_schedule_universality":universal,
        "separate_probability_spaces":{
          "state_only_upper_weight":P["upper"]["state_weight"],
          "state_only_lower_weight":P["lower"]["state_weight"],
          "lower_key_schedule_weight":P["lower"]["key_schedule_weight"],
          "state_only_independent_external_heuristic_exponent":2*(P["upper"]["state_weight"]+P["lower"]["state_weight"]),
          "legacy_total_weight_combination_exponent":2*(P["upper"]["legacy_total_weight"]+P["lower"]["legacy_total_weight"]),
          "strict_warning":"Within a fixed master-key domain, nonlinear key schedule DDT weights are not independent data transition probabilities. Do not multiply key-schedule weight twice without a joint probability model. State-only DDT product is still heuristic for continuous ciphers."
        },
        "source":"Frozen Splight_test distinguishers/RK-BD-18r_8-2-8_636 .json/8-2-8.json",
        "not_proved":"Global outer E0/E1 data-path probabilities, four-path compatibility, independence, or a valid full 18-round boomerang probability."
    }
    args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({
      "status":result["status"],
      "outer_weights":{k:[P[k]["state_weight"],P[k]["key_schedule_weight"]] for k in P},
      "universality":{k:v["interpretation"] for k,v in universal.items()},
      "query_seconds":{k:v["seconds"] for k,v in universal.items()}
    },indent=2))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
