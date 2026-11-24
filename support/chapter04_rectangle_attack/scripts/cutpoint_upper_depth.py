"""D-02: locate the shortest E0 suffix incompatible with revised middle.

Fix one real Omega_m four-key schedule and the original upper X10 difference.
Add previous E0 rounds backwards from X10, while preserving the exact
X10->X12 boomerang switch. No E1 external rounds are constrained.
"""
from __future__ import annotations
import argparse
import json
import time
from pathlib import Path
import z3

from v03_d_search_paths import get_anchor,paths,nibs
from v03_d_join_from_middle import sym_inverse,xor_with,fresh,assign,evaluate
from v03_c_fourpath_verify import symbolic_round
from v03_c_middle_probability import roundf,xors,hexs


def build_depth(keys,upper,lower,depth,timeout_ms):
    if depth not in range(9):
        raise ValueError("depth range 0..8")
    du=[nibs(x) for x in upper]
    dl=[nibs(x) for x in lower]
    solver=z3.SolverFor("QF_BV")
    solver.set(timeout=timeout_ms,random_seed=20261124)
    A=fresh(f"udepth{depth}_a_X10")
    C=fresh(f"udepth{depth}_c_X10")
    X10=[A,xor_with(A,du[8]),C,xor_with(C,du[8])]
    a,c=A,C
    # depth 0 leaves all E0 outer rounds unconstrained.
    for t in range(7,7-depth,-1):
        full=t+2
        b=xor_with(a,du[t+1])
        d=xor_with(c,du[t+1])
        ia=sym_inverse(a,keys[0][full])
        ib=sym_inverse(b,keys[1][full])
        ic=sym_inverse(c,keys[2][full])
        id=sym_inverse(d,keys[3][full])
        na=fresh(f"udepth{depth}_a_X{full}")
        nc=fresh(f"udepth{depth}_c_X{full}")
        assign(solver,na,ia)
        assign(solver,nc,ic)
        for j in range(16):
            solver.add(na[j]^ib[j]==du[t][j])
            solver.add(nc[j]^id[j]==du[t][j])
        a,c=na,nc
    first_round=10-depth
    Xstart=[a,xor_with(a,du[8-depth]),c,xor_with(c,du[8-depth])]
    mid=X10
    mids={10:mid}
    for r in (10,11):
        next_state=[]
        for u in range(4):
            new=fresh(f"udepth{depth}_{u}_X{r+1}")
            assign(solver,new,symbolic_round(mid[u],keys[u][r]))
            next_state.append(new)
        mid=next_state
        mids[r+1]=mid
    for u,v in ((0,2),(1,3)):
        for j in range(16):
            solver.add(mid[u][j]^mid[v][j]==dl[0][j])
    return solver,Xstart,mids,first_round


def run_depth(keys,upper,lower,depth,timeout_ms):
    solver,Xstart,mids,start_round=build_depth(keys,upper,lower,depth,timeout_ms)
    t0=time.perf_counter()
    status=solver.check()
    record={
        "upper_backward_rounds":depth,
        "upper_start_full_round":start_round,
        "scope":f"Both E0 upper paths constrained X{start_round}..X10, revised true two-round middle to X12; E1 outer rounds unconstrained.",
        "status":str(status),
        "seconds":time.perf_counter()-t0,
        "timeout_ms":timeout_ms
    }
    if status==z3.unknown:
        record["reason_unknown"]=solver.reason_unknown()
    if status==z3.sat:
        model=solver.model()
        state=evaluate(model,Xstart)
        states={start_round:state}
        for r in range(start_round,12):
            state=[roundf(state[u],keys[u][r]) for u in range(4)]
            states[r+1]=state
        du=[nibs(x) for x in upper]
        dl0=nibs(lower[0])
        for r in range(start_round,11):
            idx=r-2
            if r<=10 and idx<9:
                for u,v in ((0,1),(2,3)):
                    if xors(states[r][u],states[r][v])!=du[idx]:
                        raise AssertionError(f"Upper backward round local replay mismatch X{r}")
        for u,v in ((0,2),(1,3)):
            if xors(states[12][u],states[12][v])!=dl0:
                raise AssertionError("Middle lower X12 mismatch")
        for r in (10,11,12):
            if states[r]!=evaluate(model,mids[r]):
                raise AssertionError(f"Symbolic-to-concrete middle X{r} mismatch")
        record["replay"]="PASS"
        record["Xstart"]=[hexs(q) for q in states[start_round]]
        record["X10"]=[hexs(q) for q in states[10]]
        record["X11"]=[hexs(q) for q in states[11]]
        record["X12"]=[hexs(q) for q in states[12]]
    return record


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--timeout-ms",type=int,default=20000)
    args=parser.parse_args()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    keys,masters=get_anchor()
    upper,lower=paths()
    rows=[]
    for depth in range(9):
        rec=run_depth(keys,upper,lower,depth,args.timeout_ms)
        rows.append(rec)
        print(json.dumps({k:rec[k] for k in ("upper_backward_rounds","status","seconds")}),flush=True)
        args.out.with_suffix(".partial.json").write_text(json.dumps({"records":rows,"incomplete":True},indent=2)+"\n",encoding="utf-8")
        if rec["status"]=="unsat":
            break
    first_unsat=next((r["upper_backward_rounds"] for r in rows if r["status"]=="unsat"),None)
    last_sat=max((r["upper_backward_rounds"] for r in rows if r["status"]=="sat"),default=None)
    report={
        "task":"V-03-D02-upper-suffix",
        "status":"EARLIEST_UPPER_SUFFIX_CONTRADICTION_FOUND" if first_unsat is not None else "EARLIEST_CONTRADICTION_NOT_PROVED",
        "base_master_key":"A043F9645102B05409859E33DA128E71",
        "upper_original_differences":upper,
        "middle_event":"X10 upper Δ=2000000000000000, full rounds 10,11 true four-key schedule, lower X12 ∇=0000000000000004",
        "tested":rows,
        "first_unsat_upper_suffix_depth":first_unsat,
        "last_sat_upper_suffix_depth":last_sat,
        "interpretation":"If first UNSAT depth d>0, adding backward E0 round full (10-d) with its original exact state difference makes the modified middle quartet impossible for this fixed master key. E1 is entirely unconstrained, so changing E1 cannot repair the contradiction.",
        "scope_limitation":"Single true base master key; do not infer all Omega_m keys or general statistical probability from one UNSAT.",
    }
    args.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    args.out.with_suffix(".partial.json").unlink(missing_ok=True)
    print(json.dumps({k:report[k] for k in ("status","first_unsat_upper_suffix_depth","last_sat_upper_suffix_depth")},indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
