"""D-02 diagnosis: find earliest incompatible prefix of the original lower trail.

For a fixed valid four-key quartet, preserve the entire upper E0 trail on
both edges and the new real-key X10..X12 middle. Impose the old lower E1
trail for 0,1,...,8 rounds. This yields monotone constraint sets.
A SAT prefix produces a concrete 18-round trace but NOT necessarily the
desired final delta; an UNSAT prefix is a definite incompatibility of
that fixed key and the constrained prefix only.
"""
from __future__ import annotations
import argparse
import json
import time
from pathlib import Path
import z3

from v03_d_search_paths import get_anchor,paths,nibs
from v03_d_join_from_middle import sym_inverse,xor_with,fresh,assign,evaluate,replay_full
from v03_c_fourpath_verify import symbolic_round
from v03_c_middle_probability import roundf,xors,hexs


def model_with_lower_prefix(keys,upper,lower,prefix_len,timeout):
    if not 0<=prefix_len<=8:
        raise ValueError("prefix outside 0..8")
    du=[nibs(s) for s in upper]
    dl=[nibs(s) for s in lower]
    s=z3.SolverFor("QF_BV")
    s.set(timeout=timeout,random_seed=20261124)
    A=fresh(f"prefix{prefix_len}_a_X10")
    C=fresh(f"prefix{prefix_len}_c_X10")
    X10=[A,xor_with(A,du[8]),C,xor_with(C,du[8])]
    a,c=A,C
    for t in reversed(range(8)):
        round_index=2+t
        b=xor_with(a,du[t+1])
        d=xor_with(c,du[t+1])
        ia=sym_inverse(a,keys[0][round_index])
        ib=sym_inverse(b,keys[1][round_index])
        ic=sym_inverse(c,keys[2][round_index])
        id=sym_inverse(d,keys[3][round_index])
        na=fresh(f"prefix{prefix_len}_a_X{round_index}")
        nc=fresh(f"prefix{prefix_len}_c_X{round_index}")
        assign(s,na,ia)
        assign(s,nc,ic)
        for j in range(16):
            s.add(na[j]^ib[j]==du[t][j])
            s.add(nc[j]^id[j]==du[t][j])
        a,c=na,nc
    X2=[a,xor_with(a,du[0]),c,xor_with(c,du[0])]
    state=X10
    for r in (10,11):
        next_state=[]
        for u in range(4):
            v=fresh(f"prefix{prefix_len}_{u}_X{r+1}")
            assign(s,v,symbolic_round(state[u],keys[u][r]))
            next_state.append(v)
        state=next_state
    X12=state
    for u,v in ((0,2),(1,3)):
        for j in range(16):
            s.add(X12[u][j]^X12[v][j]==dl[0][j])
    # Only the first prefix_len lower E1 rounds have imposed differences.
    # Longer suffixes are not silently tied to any original differential.
    a,b=X12[0],X12[1]
    for t in range(prefix_len):
        r=t+12
        c=xor_with(a,dl[t])
        d=xor_with(b,dl[t])
        fa=symbolic_round(a,keys[0][r])
        fc=symbolic_round(c,keys[2][r])
        fb=symbolic_round(b,keys[1][r])
        fd=symbolic_round(d,keys[3][r])
        na=fresh(f"prefix{prefix_len}_lower_a_X{r+1}")
        nb=fresh(f"prefix{prefix_len}_lower_b_X{r+1}")
        assign(s,na,fa)
        assign(s,nb,fb)
        for j in range(16):
            s.add(na[j]^fc[j]==dl[t+1][j])
            s.add(nb[j]^fd[j]==dl[t+1][j])
        a,b=na,nb
    return s,X2


def one_prefix(keys,upper,lower,prefix_len,timeout):
    s,X2=model_with_lower_prefix(keys,upper,lower,prefix_len,timeout)
    start=time.perf_counter()
    status=s.check()
    result={
        "lower_prefix_rounds":prefix_len,
        "status":str(status),
        "seconds":time.perf_counter()-start,
        "timeout_ms":timeout,
        "upper_external":"Both upper paths full 8 rounds exact",
        "middle":"Both upper X10 and both lower X12 differences under actual related-key 2-round cipher",
        "lower_external":f"Both lower paths exactly {prefix_len} original rounds starting at X12",
    }
    if status==z3.unknown:
        result["reason_unknown"]=s.reason_unknown()
    if status==z3.sat:
        model=s.model()
        state=evaluate(model,X2)
        trajectories=[state]
        for r in range(2,20):
            state=[roundf(state[u],keys[u][r]) for u in range(4)]
            trajectories.append(state)
        du=[nibs(x) for x in upper]
        dl=[nibs(x) for x in lower]
        for t in range(9):
            for u,v in ((0,1),(2,3)):
                if xors(trajectories[t][u],trajectories[t][v])!=du[t]:
                    raise AssertionError(f"Upper replay failure t={t}")
        for t in range(prefix_len+1):
            for u,v in ((0,2),(1,3)):
                if xors(trajectories[t+10][u],trajectories[t+10][v])!=dl[t]:
                    raise AssertionError(f"Lower prefix replay failure t={t}")
        result["replay"]="PASS"
        result["X2"]=[hexs(x) for x in trajectories[0]]
        result["X10"]=[hexs(x) for x in trajectories[8]]
        result["X11"]=[hexs(x) for x in trajectories[9]]
        result["X12"]=[hexs(x) for x in trajectories[10]]
        result["X20"]=[hexs(x) for x in trajectories[18]]
        result["actual_lower_ac_diffs_X12_to_X20"]=[
            hexs(xors(trajectories[t][0],trajectories[t][2])) for t in range(10,19)]
        result["actual_lower_bd_diffs_X12_to_X20"]=[
            hexs(xors(trajectories[t][1],trajectories[t][3])) for t in range(10,19)]
        result["correct_target_delta_at_X20_both"] = all(
            xors(trajectories[18][u],trajectories[18][v])==dl[8] for u,v in ((0,2),(1,3)))
    return result


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--timeout-per-prefix-ms",type=int,default=20000)
    args=p.parse_args()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    keys,_=get_anchor()
    upper,lower=paths()
    results=[]
    for count in range(9):
        rec=one_prefix(keys,upper,lower,count,args.timeout_per_prefix_ms)
        results.append(rec)
        print(json.dumps({k:rec[k] for k in ("lower_prefix_rounds","status","seconds")}),flush=True)
        args.out.with_suffix(".partial.json").write_text(json.dumps({"records":results,"incomplete":True},indent=2)+"\n",encoding="utf-8")
        if rec["status"]=="unsat":
            break
    first_unsat=next((x["lower_prefix_rounds"] for x in results if x["status"]=="unsat"),None)
    latest_sat=max((x["lower_prefix_rounds"] for x in results if x["status"]=="sat"),default=None)
    output={
        "task":"V-03-D02-lower-prefix",
        "scope":"One fixed valid base master key, both original complete upper E0 paths and the revised real-key middle, plus increasing prefixes of the original lower E1 path.",
        "results":results,
        "first_unsat_lower_prefix":first_unsat,
        "largest_sat_lower_prefix":latest_sat,
        "status":"PREFIX_INCOMPATIBILITY_LOCATED" if first_unsat is not None else "NO_PROVEN_PREFIX_INCOMPATIBILITY",
        "strict_warning":"UNSAT excludes only the indicated fixed key and differential prefix; SAT prefixes do not satisfy the unconstrained original lower suffix or necessarily the final X20 delta. Unknown does not imply feasible or infeasible.",
    }
    args.out.write_text(json.dumps(output,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    args.out.with_suffix(".partial.json").unlink(missing_ok=True)
    print(json.dumps({k:output[k] for k in ("status","first_unsat_lower_prefix","largest_sat_lower_prefix")},indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
