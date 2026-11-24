"""D-02: three-round local quartet under THE ACTUAL Omega_m key-schedule SMT.

Constrain X9 upper difference = 0 on both upper edges; actual full
rounds 9,10,11 forward; require X10 upper difference = 0x2000..,
X12 lower difference = ...0004. All four genuine related master
keys and the full 22-round key-schedule difference restrictions are in
one QF_BV solver. SAT must be concretely replayed; UNSAT excludes this
local event for every K in Omega_m, not necessarily another path/event.
"""
from __future__ import annotations
import argparse
import json
import time
from pathlib import Path
import z3

from v03_enumerate import build_constraints
from v03_c_middle_probability import roundf,xors,hexs
from v03_d_search_paths import nibs
from cutpoint_free_roundkeys import run_round
from v03_model import check, _module,_params

def sym_nibs(name,n=16):
    return [z3.BitVec(f"{name}_{i}",4) for i in range(n)]

def exact_xor(solver,a,b,diff):
    delta=nibs(diff)
    for i in range(16):
        solver.add(a[i]^b[i]==delta[i])

def evaluate(model,arr):
    return [model.eval(v,model_completion=True).as_long() for v in arr]

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--timeout-ms",type=int,default=120000)
    args=p.parse_args()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    begin=time.perf_counter()
    solver,base,masters_symbolic,round_keys,states=build_constraints(True,return_states=True)
    solver.set(timeout=args.timeout_ms,random_seed=20261124)

    A=sym_nibs("domain_X9_a")
    C=sym_nibs("domain_X9_c")
    X9=[A,A,C,C]
    X10=[run_round(X9[t],round_keys[t][9]) for t in range(4)]
    X11=[run_round(X10[t],round_keys[t][10]) for t in range(4)]
    X12=[run_round(X11[t],round_keys[t][11]) for t in range(4)]
    for u,v in ((0,1),(2,3)):
        exact_xor(solver,X10[u],X10[v],"2000000000000000")
    for u,v in ((0,2),(1,3)):
        exact_xor(solver,X12[u],X12[v],"0000000000000004")

    build_seconds=time.perf_counter()-begin
    start=time.perf_counter()
    status=solver.check()
    time_used=time.perf_counter()-start
    out={
        "task":"V-03-D02-symbolic-strong-domain",
        "status":str(status),
        "build_seconds":build_seconds,
        "solve_seconds":time_used,
        "timeout_ms":args.timeout_ms,
        "master_key_domain":"Omega_K^(m): exact fixed master-key XOR differences and all frozen core/outer/middle KS constraints",
        "rounds":[9,10,11],
        "X9_upper":"0000000000000000",
        "X10_upper":"2000000000000000",
        "X12_lower":"0000000000000004",
        "proof_scope":"For all actual strengthened-domain master keys, if UNSAT. SAT demonstrates one genuine four-master-key three-round local path but not the prior eight-round E0 characteristic."
    }
    if status==z3.sat:
        model=solver.model()
        K="".join(f"{model.eval(v,model_completion=True).as_long():X}" for v in base)
        checks,tr,masters=check(K)
        if not all(checks.values()):
            raise AssertionError("Symbolic master key did not satisfy concrete Omega_m")
        real_keys=[t[1] for t in tr]
        if real_keys!=[_module["key_schedule"](mk,_params) for mk in masters]:
            raise AssertionError("Independent concrete key schedules do not match")
        for u in range(4):
            for r in (9,10,11):
                symrk=[model.eval(t,model_completion=True).as_long() for t in round_keys[u][r]]
                if symrk!=real_keys[u][r]:
                    raise AssertionError("Symbolic round key mismatch")
        traces={
            "X9":[evaluate(model,v) for v in X9],
            "X10":[evaluate(model,v) for v in X10],
            "X11":[evaluate(model,v) for v in X11],
            "X12":[evaluate(model,v) for v in X12],
        }
        for r in (9,10,11):
            for u in range(4):
                if roundf(traces[f"X{r}"][u],real_keys[u][r])!=traces[f"X{r+1}"][u]:
                    raise AssertionError(f"Concrete three-round replay failed at round {r} key {u}")
        for u,v in ((0,1),(2,3)):
            if xors(traces["X10"][u],traces["X10"][v])!=nibs("2000000000000000"):
                raise AssertionError("X10 upper condition failed")
        for u,v in ((0,2),(1,3)):
            if xors(traces["X12"][u],traces["X12"][v])!=nibs("0000000000000004"):
                raise AssertionError("X12 lower condition failed")
        out["base_master_key"]=K
        out["four_master_keys"]=masters
        out["theta_at_RK10"]=f"{real_keys[0][10][1]:X}"
        out["concrete_replay"]="PASS"
        out["real_round_keys"]={str(r):[hexs(real_keys[u][r]) for u in range(4)] for r in (9,10,11)}
        out["data_quartet"]={name:[hexs(state) for state in values] for name,values in traces.items()}
    elif status==z3.unknown:
        out["reason_unknown"]=solver.reason_unknown()
        out["inference"]="Cannot decide existence or impossibility"
    elif status==z3.unsat:
        out["inference"]="No actual K in Omega_m can realize this exact one-round E0 suffix plus revised middle event. This does not exclude a changed E0 trail."
    args.out.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:out.get(k) for k in ("status","build_seconds","solve_seconds","reason_unknown","base_master_key")},indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
