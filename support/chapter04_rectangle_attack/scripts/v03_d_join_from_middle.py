"""D-02 refinement: split Feistel quartet SAT at the revised X10 middle.

Backward E0 (X10 to X2) and forward E1 (X12 to X20) share one
four-key X10..X12 boomerang event. Eliminate partner-path variables via
the specified differential at every external round. The result is a
constraint-preserving re-encoding, not a looser independent-edge test.
"""
from __future__ import annotations
import argparse
import json
import time
from pathlib import Path
import z3
from v03_d_search_paths import get_anchor, paths, nibs
from v03_c_middle_probability import roundf, invround, hexs, xors
from v03_c_fourpath_verify import symbolic_round, sbox

def xor_with(a,delta):
    return [a[j]^z3.BitVecVal(delta[j],4) for j in range(16)]

def sym_inverse(state,round_key):
    left=state[:8]
    right=state[8:]
    values=[sbox(x) for x in right]
    inter=[]
    for off in (0,4):
        a,b,c,d=values[off:off+4]
        inter.extend([a^c^d,a,b^c,a^c])
    f=[sbox(inter[j]^z3.BitVecVal(round_key[j],4)) for j in range(8)]
    unrot=left[-2:]+left[:-2]
    return right+[unrot[j]^f[j] for j in range(8)]

def fresh(prefix):
    return [z3.BitVec(f"{prefix}_{j}",4) for j in range(16)]

def assign(solver,existing,expressions):
    for a,b in zip(existing,expressions):
        solver.add(a==b)

def build_split(keys,upper,lower,timeout_ms):
    du=[nibs(s) for s in upper]
    dl=[nibs(s) for s in lower]
    solver=z3.SolverFor("QF_BV")
    solver.set(timeout=timeout_ms,random_seed=20261124)
    # Both upper differences at X10 are exactly du[8].
    Xa=fresh("cut_a_X10")
    Xc=fresh("cut_c_X10")
    Xb=xor_with(Xa,du[8])
    Xd=xor_with(Xc,du[8])
    upper_boundary=[Xa,Xb,Xc,Xd]

    # Search E0 backward: constrain both (a,b),(c,d) every X2..X10.
    upper_inputs={}
    a,c=Xa,Xc
    for t in reversed(range(8)):
        r=t+2
        b=xor_with(a,du[t+1])
        d=xor_with(c,du[t+1])
        ia=sym_inverse(a,keys[0][r])
        ib=sym_inverse(b,keys[1][r])
        ic=sym_inverse(c,keys[2][r])
        id=sym_inverse(d,keys[3][r])
        next_a=fresh(f"rev_a_X{r}")
        next_c=fresh(f"rev_c_X{r}")
        assign(solver,next_a,ia)
        assign(solver,next_c,ic)
        for j in range(16):
            solver.add(next_a[j]^ib[j]==du[t][j])
            solver.add(next_c[j]^id[j]==du[t][j])
        a,c=next_a,next_c
        upper_inputs[r]=[a,xor_with(a,du[t]),c,xor_with(c,du[t])]

    # Middle X10->X12 is one genuinely shared four-path real-cipher event.
    middle_states={10:upper_boundary}
    mid=upper_boundary
    for r in (10,11):
        next_state=[]
        for u in range(4):
            new=fresh(f"mid_{u}_X{r+1}")
            assign(solver,new,symbolic_round(mid[u],keys[u][r]))
            next_state.append(new)
        mid=next_state
        middle_states[r+1]=mid
    X12=mid
    for u,v in ((0,2),(1,3)):
        for j in range(16):
            solver.add(X12[u][j]^X12[v][j]==dl[0][j])

    # E1 forward: reduce a/c, b/d to their two independent base flows.
    a,b=X12[0],X12[1]
    lower_outputs={}
    for t in range(8):
        r=t+12
        c=xor_with(a,dl[t])
        d=xor_with(b,dl[t])
        fa=symbolic_round(a,keys[0][r])
        fc=symbolic_round(c,keys[2][r])
        fb=symbolic_round(b,keys[1][r])
        fd=symbolic_round(d,keys[3][r])
        next_a=fresh(f"fwd_a_X{r+1}")
        next_b=fresh(f"fwd_b_X{r+1}")
        assign(solver,next_a,fa)
        assign(solver,next_b,fb)
        for j in range(16):
            solver.add(next_a[j]^fc[j]==dl[t+1][j])
            solver.add(next_b[j]^fd[j]==dl[t+1][j])
        a,b=next_a,next_b
        lower_outputs[r+1]=[a,b,xor_with(a,dl[t+1]),xor_with(b,dl[t+1])]
    X2=upper_inputs[2]
    return solver,X2,middle_states,upper_inputs,lower_outputs

def evaluate(model,vars):
    return [[model.eval(v,model_completion=True).as_long() for v in row] for row in vars]

def replay_full(keys,inputs,upper,lower):
    du=[nibs(x) for x in upper]
    dl=[nibs(x) for x in lower]
    traj=[inputs]
    for r in range(2,20):
        traj.append([roundf(traj[-1][u],keys[u][r]) for u in range(4)])
    for t in range(19):
        states=traj[t]
        if t<=8:
            for u,v in ((0,1),(2,3)):
                if xors(states[u],states[v])!=du[t]:
                    raise AssertionError(f"Upper E0 difference wrong at full round {t+2} edge {u,v}")
        if t>=10:
            for u,v in ((0,2),(1,3)):
                if xors(states[u],states[v])!=dl[t-10]:
                    raise AssertionError(f"Lower E1 difference wrong at full round {t+2} edge {u,v}")
    return traj

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--timeout-ms",type=int,default=120000)
    args=p.parse_args()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    keys,masters=get_anchor()
    upper,lower=paths()
    build_start=time.perf_counter()
    solver,X2,middle,reverse,forward=build_split(keys,upper,lower,args.timeout_ms)
    build_seconds=time.perf_counter()-build_start
    start=time.perf_counter()
    status=solver.check()
    seconds=time.perf_counter()-start
    result={
      "task":"V-03-D02-split",
      "status":str(status),
      "fixed_base_master":"A043F9645102B05409859E33DA128E71",
      "four_real_master_keys":masters,
      "build_seconds":build_seconds,
      "solve_seconds":seconds,
      "timeout_ms":args.timeout_ms,
      "method":"X10 cutpoint, invert E0 X10->X2 on 2 paired base flows, preserve all upper differences; forward true 2-round middle on 4 key paths; forward E1 X12->X20 on 2 paired base flows, preserve all lower differences.",
      "scope":"One fixed master-key quartet in Omega_m, both legacy external eight-round exact state differences, revised middle key schedule; excludes incompatible original nonzero middle upper RK activity.",
    }
    if status==z3.sat:
        model=solver.model()
        concrete_X2=evaluate(model,X2)
        actual=replay_full(keys,concrete_X2,upper,lower)
        for r in (10,11,12):
            planned=evaluate(model,middle[r])
            if planned!=actual[r-2]:
                raise AssertionError(f"Middle split solver model mismatch X{r}")
        result["replay"]="PASS"
        result["full_quartet_states_X2_to_X20"]=[[hexs(x) for x in track] for track in actual]
        result["four_18r_inputs"]=[hexs(x) for x in actual[0]]
        result["four_18r_outputs"]=[hexs(x) for x in actual[-1]]
    elif status==z3.unknown:
        result["reason_unknown"]=solver.reason_unknown()
        result["inference"]="UNDETERMINED. NOT a negative proof."
    elif status==z3.unsat:
        result["inference"]="This fixed K and the specified two external eight-round trails have no full joined data quartet; other K or new outer trails not excluded."
    else:
        raise AssertionError("Unexpected Z3 status")
    args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:result[k] for k in ("task","status","build_seconds","solve_seconds","timeout_ms")},
        ensure_ascii=False,indent=2),flush=True)
    return 0

if __name__=="__main__":
    raise SystemExit(main())
