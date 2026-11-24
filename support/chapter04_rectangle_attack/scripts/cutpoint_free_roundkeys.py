"""D-02 structural 3-round test with arbitrary actual round keys.

Compare the last upper E0 round (full round 9) and the revised two-round
middle (full rounds 10,11) under only their FROZEN round-key DIFFERENCES.

IMPORTANT: Key values at rounds 9,10,11 are otherwise free, so UNSAT
proves a universal algebraic contradiction for any genuine key schedule
with these differences. SAT proves only an algebraically feasible
synthetic round-key triple, NOT realizability by Splight key schedule.
"""
from __future__ import annotations
import argparse
import json
import time
from pathlib import Path
import z3

from v03_c_fourpath_verify import sbox
from v03_c_middle_probability import roundf,xors,hexs


def arr(name,n):
    return [z3.BitVec(f"{name}_{i}",4) for i in range(n)]


def v(hexstr):
    return [int(c,16) for c in hexstr]


def delta_key(key,d):
    return [key[i]^z3.BitVecVal(d[i],4) for i in range(8)]


def run_round(state,key):
    left,right=state[:8],state[8:]
    layer=[sbox(t) for t in left]
    mixed=[]
    for offset in (0,4):
        a,b,c,d=layer[offset:offset+4]
        mixed.extend([a^c^d,a,b^c,a^c])
    fout=[sbox(mixed[i]^key[i]) for i in range(8)]
    x=[fout[i]^right[i] for i in range(8)]
    return x[2:]+x[:2]+left


def rel(q,x,y,delta):
    for j in range(16):
        q.add(x[j]^y[j]==z3.BitVecVal(delta[j],4))


def decode(model,items):
    return [[model.eval(x,model_completion=True).as_long() for x in arr] for arr in items]


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--timeout-ms",type=int,default=60000)
    args=p.parse_args()
    args.out.parent.mkdir(parents=True,exist_ok=True)

    z=z3.SolverFor("QF_BV")
    z.set(timeout=args.timeout_ms,random_seed=20261124)

    # The only key-schedule information imposed here is the exact middle
    # and final upper-E0 round-key XOR differences.
    ka9=arr("free_rk9_a",8)
    kc9=arr("free_rk9_c",8)
    ka10=arr("free_rk10_all",8)
    ka11=arr("free_rk11_a",8)
    d9=v("00200000")
    nd11=v("00002000")

    round_keys={
      9:[ka9,delta_key(ka9,d9),kc9,delta_key(kc9,d9)],
      10:[ka10,ka10,ka10,ka10],
      11:[ka11,ka11,delta_key(ka11,nd11),delta_key(ka11,nd11)]
    }

    a=arr("free_X9_a",16)
    c=arr("free_X9_c",16)
    X9=[a,a,c,c] # both upper path differences are exactly zero at X9
    X10=[run_round(X9[t],round_keys[9][t]) for t in range(4)]
    X11=[run_round(X10[t],round_keys[10][t]) for t in range(4)]
    X12=[run_round(X11[t],round_keys[11][t]) for t in range(4)]
    dx10=v("2000000000000000")
    nd12=v("0000000000000004")
    for u,vv in ((0,1),(2,3)):
        rel(z,X10[u],X10[vv],dx10)
    for u,vv in ((0,2),(1,3)):
        rel(z,X12[u],X12[vv],nd12)

    started=time.perf_counter()
    status=z.check()
    secs=time.perf_counter()-started
    obj={
      "task":"V-03-D02-free-roundkeys",
      "status":str(status),
      "solve_seconds":secs,
      "timeout_ms":args.timeout_ms,
      "rounds":[9,10,11],
      "original_upper_last_round_difference_X9":"0000000000000000",
      "original_upper_boundary_difference_X10":"2000000000000000",
      "revised_lower_middle_output_difference_X12":"0000000000000004",
      "round_key_differences":{
        "upper9":"00200000",
        "upper10":"00000000",
        "lower10":"00000000",
        "upper11":"00000000",
        "lower11":"00002000",
      },
      "model_strength":"Key-schedule RELAXATION: free actual 8-nibble round keys each round, restricted only by these XOR relationships. Any real master-key schedule satisfying frozen differences is a subcase.",
      "interpretation":"UNSAT proves a structural contradiction independent of actual key values. SAT only proves feasible artificial round-key values, not a valid Splight global master-key instance."
    }
    if status==z3.sat:
        model=z.model()
        key_values={str(r):decode(model,round_keys[r]) for r in (9,10,11)}
        states={str(r):decode(model,paths) for r,paths in ((9,X9),(10,X10),(11,X11),(12,X12))}
        for r in (9,10,11):
            for t in range(4):
                if roundf(states[str(r)][t],key_values[str(r)][t])!=states[str(r+1)][t]:
                    raise AssertionError("Synthetically selected 3-round key replay mismatch")
        for u,vv in ((0,1),(2,3)):
            if xors(states["10"][u],states["10"][vv])!=dx10:
                raise AssertionError("upper diff mismatch")
        for u,vv in ((0,2),(1,3)):
            if xors(states["12"][u],states["12"][vv])!=nd12:
                raise AssertionError("lower diff mismatch")
        obj["replay"]="PASS"
        obj["roundkeys_synthetic"]={r:[hexs(k) for k in key_values[r]] for r in key_values}
        obj["states_synthetic"]={r:[hexs(x) for x in states[r]] for r in states}
    elif status==z3.unknown:
        obj["reason_unknown"]=z.reason_unknown()
    obj["strict_scope"]="An UNSAT would cover ANY 3-round key triple respecting the exact stated key differences; a SAT would NOT establish existence of global 22-round master-key schedules."
    args.out.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:obj[k] for k in ("status","solve_seconds","interpretation")},indent=2))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
