"""D-02: replay cutpoint SAT on 16 archived valid Omega_m master keys.

The 16 SAT-witness keys were generated for C-02 local study, not drawn
uniformly from Omega_m. Thus counts of SAT/UNSAT across keys have NO
population-frequency or key-coverage semantics.
"""
from __future__ import annotations
import argparse
import json
import time
from pathlib import Path
import z3

from v03_model import check,_module,_params
from v03_d_search_paths import paths
from v03_d_join_from_middle import build_split,evaluate,replay_full
from v03_c_middle_probability import hexs

ROOT=Path(__file__).resolve().parents[1]
C02=ROOT/"artifacts/rk/v03_c_20261124/run-45347760208/c02.json"


def all_sample_keys():
    old=json.loads(C02.read_text(encoding="utf-8"))
    if old.get("status")!="PASS_CONDITIONAL_LOCAL_PROBABILITY":
        raise AssertionError("Frozen C02 input not valid")
    tests=[]
    seen=set()
    for item in old["exact_probability_table"]:
        theta=item["theta"]
        if len(item["base_keys"])<2:
            raise AssertionError("Frozen key samples not sufficient")
        for index,master in enumerate(item["base_keys"][:2]):
            if master in seen:
                raise AssertionError("Unexpected duplicate keys across theta")
            seen.add(master)
            tests.append((theta,index,master))
    if len(tests)!=16:
        raise AssertionError("Unexpected sample key count")
    return tests


def solve_for_key(master,theta,index,upper,lower,limit):
    checks,tr,masters=check(master)
    if not all(checks.values()):
        raise AssertionError("Sampled base key is not in Omega_m")
    keys=[x[1] for x in tr]
    if keys!=[_module["key_schedule"](k,_params) for k in masters]:
        raise AssertionError("Independent key schedule failed")
    if keys[0][10][1]!=int(theta,16):
        raise AssertionError("Theta mismatch")
    solver,X2,middle,_,_=build_split(keys,upper,lower,limit)
    started=time.perf_counter()
    status=solver.check()
    seconds=time.perf_counter()-started
    result={
        "theta":theta,"key_index_within_theta":index,
        "base_master_key":master,"status":str(status),
        "seconds":seconds,"timeout_ms":limit,
    }
    if status==z3.sat:
        m=solver.model()
        states=replay_full(keys,evaluate(m,X2),upper,lower)
        for r in (10,11,12):
            if evaluate(m,middle[r])!=states[r-2]:
                raise AssertionError(f"Middle concrete replay mismatch at X{r}")
        result["replay"]="PASS"
        result["X2"]=[hexs(t) for t in states[0]]
        result["X10"]=[hexs(t) for t in states[8]]
        result["X11"]=[hexs(t) for t in states[9]]
        result["X12"]=[hexs(t) for t in states[10]]
        result["X20"]=[hexs(t) for t in states[18]]
        result["all_four_path_states"]=[[hexs(t) for t in row] for row in states]
    elif status==z3.unknown:
        result["reason_unknown"]=solver.reason_unknown()
    return result


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--timeout-per-key-ms",type=int,default=15000)
    args=p.parse_args()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    upper,lower=paths()
    records=[]
    start=time.perf_counter()
    for theta,idx,key in all_sample_keys():
        result=solve_for_key(key,theta,idx,upper,lower,args.timeout_per_key_ms)
        records.append(result)
        print(json.dumps({x:result[x] for x in ("theta","key_index_within_theta","status","seconds")}),flush=True)
        args.out.with_suffix(".partial.json").write_text(json.dumps({"incomplete":True,"records":records},indent=2)+"\n",encoding="utf-8")
    counts={s:sum(r["status"]==s for r in records) for s in ("sat","unsat","unknown")}
    if counts["sat"]:
        outcome="EXISTS_FULL_JOINED_WITNESS_FOR_SAMPLED_KEY"
    elif counts["unknown"]:
        outcome="SAMPLED_KEYS_PARTLY_UNDETERMINED"
    else:
        outcome="ALL_16_SAMPLED_KEYS_UNSAT"
    obj={
        "task":"V-03-D02-multikey",
        "status":outcome,
        "sampling":"16 deterministically archived SAT witness master keys, exactly two per theta, not uniform key sampling",
        "key_domain":"Omega_m, fixed Delta K* and Nabla K*, actual 22-round schedule",
        "paths":"Original upper and lower external exact state-difference trails, revised zero upper RK_10/RK_11 middle quartet",
        "results":records,
        "counts":counts,
        "total_seconds":time.perf_counter()-start,
        "strict_scope":"Each UNSAT excludes only the corresponding fixed base master key. Even 16 UNSAT outcomes do not prove the entire Omega_m key domain is incompatible. Any SAT requires all 4×18 concrete round replays to be accepted.",
    }
    args.out.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    args.out.with_suffix(".partial.json").unlink(missing_ok=True)
    print(json.dumps({k:obj[k] for k in ("status","counts","total_seconds")},indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
