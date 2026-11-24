"""D-02: search a sparse replacement X9 upper data difference for Omega_m anchor.

Both upper edges must have the SAME nonzero X9 difference, whereas
the old characteristic fixed it to zero. Preserves X10 upper and X12
lower boomerang boundaries with genuine round keys (9,10,11). This
search only replaces the local E0/middle interface: a new 8-round E0
differential characteristic is NOT established by a 3-round SAT witness.
"""
from __future__ import annotations
import argparse
import json
import time
from pathlib import Path
import z3

from v03_d_search_paths import get_anchor,nibs
from v03_c_middle_probability import roundf,xors,hexs
from cutpoint_free_roundkeys import run_round


def symbolic_nibbles(prefix,n):
    return [z3.BitVec(f"{prefix}_{i}",4) for i in range(n)]

def value(model,vars):
    return [model.eval(x,model_completion=True).as_long() for x in vars]


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--timeout-ms-per-bound",type=int,default=30000)
    p.add_argument("--max-active-nibbles",type=int,default=6)
    args=p.parse_args()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    keys,masters=get_anchor()
    a=symbolic_nibbles("replaceX9_a",16)
    c=symbolic_nibbles("replaceX9_c",16)
    d=symbolic_nibbles("replaceX9_upperdiff",16)
    B=[a[i]^d[i] for i in range(16)]
    D=[c[i]^d[i] for i in range(16)]
    states={9:[a,B,c,D]}
    for r in (9,10,11):
        states[r+1]=[run_round(states[r][u],[z3.BitVecVal(x,4) for x in keys[u][r]]) for u in range(4)]
    dx10=nibs("2000000000000000")
    dx12=nibs("0000000000000004")
    solver=z3.SolverFor("QF_BV")
    solver.set(random_seed=20261124)
    for u,v in ((0,1),(2,3)):
        for j in range(16):
            solver.add(states[10][u][j]^states[10][v][j]==dx10[j])
    for u,v in ((0,2),(1,3)):
        for j in range(16):
            solver.add(states[12][u][j]^states[12][v][j]==dx12[j])
    solver.add(z3.PbGe([(d[i]!=0,1) for i in range(16)],1))
    queries=[]
    found=None
    for cap in range(1,args.max_active_nibbles+1):
        solver.push()
        solver.set(timeout=args.timeout_ms_per_bound)
        solver.add(z3.PbLe([(d[i]!=0,1) for i in range(16)],cap))
        start=time.perf_counter()
        status=solver.check()
        rec={"max_active_nibbles":cap,"status":str(status),"solve_seconds":time.perf_counter()-start}
        if status==z3.sat:
            model=solver.model()
            concrete={str(r):[value(model,z) for z in states[r]] for r in (9,10,11,12)}
            lower=nibs("0000000000000004")
            for r in (9,10,11):
                for u in range(4):
                    if roundf(concrete[str(r)][u],keys[u][r])!=concrete[str(r+1)][u]:
                        raise AssertionError("Real-key concrete 3-round replay failed")
            new_diff=value(model,d)
            for u,v in ((0,1),(2,3)):
                if xors(concrete["9"][u],concrete["9"][v])!=new_diff:
                    raise AssertionError("Candidate X9 upper diff mismatch")
                if xors(concrete["10"][u],concrete["10"][v])!=dx10:
                    raise AssertionError("X10 upper diff mismatch")
            for u,v in ((0,2),(1,3)):
                if xors(concrete["12"][u],concrete["12"][v])!=lower:
                    raise AssertionError("X12 lower diff mismatch")
            rec["diff_X9"]=hexs(new_diff)
            rec["active_positions"]=[i for i,x in enumerate(new_diff) if x]
            rec["replay"]="PASS"
            rec["data_quartet"]={r:[hexs(x) for x in rows] for r,rows in concrete.items()}
            found=rec
        elif status==z3.unknown:
            rec["reason_unknown"]=solver.reason_unknown()
        queries.append(rec)
        solver.pop()
        print(json.dumps({k:rec[k] for k in ("max_active_nibbles","status","solve_seconds")},indent=2),flush=True)
        if found is not None:
            break
    out={
       "task":"V-03-D02-alternative-E0-interface",
       "status":"SPARSE_THREE_ROUND_INTERFACE_WITNESS_FOUND" if found else "NO_WITNESS_WITHIN_BOUNDS_OR_INCOMPLETE",
       "fixed_master_key":"A043F9645102B05409859E33DA128E71",
       "actual_four_master_keys":masters,
       "old_X9_upper_diff":"0000000000000000",
       "desired_X10_upper_diff":"2000000000000000",
       "desired_X12_lower_diff":"0000000000000004",
       "search":"Enumerate increasing upper X9 differential active nibble bounds; both upper edges share same X9 delta; global rounds 9,10,11 exact actual four-key rounds.",
       "queries":queries,
       "first_found":found,
       "strict_warning":"A 3-round interface witness DOES NOT prove existence of a compatible 8-round E0 path from the original alpha. To obtain a full 18-round distinguisher, re-search E0 X2..X9 and jointly validate E1, then compute qualified probabilities."
    }
    args.out.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:out[k] if k!='first_found' else (None if found is None else {"diff_X9":found["diff_X9"],"active_positions":found["active_positions"]}) for k in ("status","first_found")},indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
