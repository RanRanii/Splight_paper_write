"""D-02: exhaustive candidate common X9 upper difference in Omega_m.

Given delta RK9 = 00200000 and upper delta X10 = 2000.., Feistel
inversion forces delta X9 left=0 and delta X9 right nibble[2] equal
2 XOR D_2 S(z). For S3 this is exactly {0,4,A,C}. Impose the SAME
X9 upper difference for both a/b and c/d, and solve the actual global
22-round key schedule together with the revised X10->X12 middle.

SAT -> one true four-master-key 3-round interface candidate.
UNSAT -> no such common differential X9 in the complete Omega_m domain.
Neither answer alone determines a complete 18-round boomerang probability.
"""
from __future__ import annotations
import argparse
import json
import time
from pathlib import Path
import z3

from v03_enumerate import build_constraints
from v03_model import check,_module,_params
from v03_c_middle_probability import roundf,xors,hexs,S
from cutpoint_free_roundkeys import run_round


def symbolic_nibbles(prefix,n):
    return [z3.BitVec(f"{prefix}_{j}",4) for j in range(n)]


def model_list(m,items):
    return [m.eval(i,model_completion=True).as_long() for i in items]


def calc_allowed():
    return sorted(set(2^(S[t]^S[t^2]) for t in range(16)))


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--timeout-ms",type=int,default=120000)
    args=p.parse_args()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    allowed=calc_allowed()
    if allowed!=[0,4,10,12]:
        raise AssertionError(f"Unexpected S3 derivative support: {allowed}")
    solver,base,_,keys,_=build_constraints(True,return_states=True)
    solver.set(timeout=args.timeout_ms,random_seed=20261124)
    A=symbolic_nibbles("allK_X9_a",16)
    C=symbolic_nibbles("allK_X9_c",16)
    d=z3.BitVec("allK_X9_right_nibble2_diff",4)
    solver.add(z3.Or(*[d==v for v in allowed]))
    D=[z3.BitVecVal(0,4) for _ in range(16)]
    D[10]=d
    X9=[A,[A[i]^D[i] for i in range(16)],C,[C[i]^D[i] for i in range(16)]]
    X10=[run_round(X9[u],keys[u][9]) for u in range(4)]
    X11=[run_round(X10[u],keys[u][10]) for u in range(4)]
    X12=[run_round(X11[u],keys[u][11]) for u in range(4)]
    delta10=[int(c,16) for c in "2000000000000000"]
    nabla12=[int(c,16) for c in "0000000000000004"]
    for u,v in ((0,1),(2,3)):
        for j in range(16):
            solver.add(X10[u][j]^X10[v][j]==delta10[j])
    for u,v in ((0,2),(1,3)):
        for j in range(16):
            solver.add(X12[u][j]^X12[v][j]==nabla12[j])
    t0=time.perf_counter()
    status=solver.check()
    elapsed=time.perf_counter()-t0
    result={
        "task":"V-03-D02-symbolic-X9-alternatives",
        "status":str(status),
        "seconds":elapsed,
        "timeout_ms":args.timeout_ms,
        "allowed_common_upper_X9_nibble10": [f"{v:X}" for v in allowed],
        "allowed_common_upper_X9_hex": ["0"*10+f"{v:X}"+"0"*5 for v in allowed],
        "derivation":"X10 right difference is zero -> X9 left difference zero. Only second-layer RK9 nibble[2] differs by 2; X9 right nibble[2] = 2 xor D_2 S(z), giving {0,4,A,C} for S3. Full global nibble index 10.",
        "frozen_key_domain":"All fixed-difference Omega_K^(m) master keys under four real 22-round Splight schedules.",
        "conditions":"Both upper edges have the same candidate X9 difference; X10 upper is 2000000000000000; X12 lower is 0000000000000004; actual rounds 9,10,11.",
        "scope":"All X9 common-upper difference choices compatible with RK9 upper difference and X10 target, but not a complete E0 or E1 trail proof."
    }
    if status==z3.sat:
        model=solver.model()
        mk="".join(f"{model.eval(x,model_completion=True).as_long():X}" for x in base)
        checks,trajectories,masters=check(mk)
        if not all(checks.values()):
            raise AssertionError("Symbolic key violates Omega_m concrete predicate")
        rkeys=[t[1] for t in trajectories]
        if rkeys!=[_module["key_schedule"](t,_params) for t in masters]:
            raise AssertionError("Independent actual four key schedules failed")
        quartet={
            str(r):[model_list(model,vars) for vars in traces]
            for r,traces in ((9,X9),(10,X10),(11,X11),(12,X12))
        }
        candidate=model.eval(d,model_completion=True).as_long()
        expected=[0]*16
        expected[10]=candidate
        for u,v in ((0,1),(2,3)):
            if xors(quartet["9"][u],quartet["9"][v])!=expected:
                raise AssertionError("X9 candidate not shared by both upper edges")
            if xors(quartet["10"][u],quartet["10"][v])!=delta10:
                raise AssertionError("X10 upper mismatch")
        for u,v in ((0,2),(1,3)):
            if xors(quartet["12"][u],quartet["12"][v])!=nabla12:
                raise AssertionError("X12 lower mismatch")
        for r in (9,10,11):
            for u in range(4):
                if roundf(quartet[str(r)][u],rkeys[u][r])!=quartet[str(r+1)][u]:
                    raise AssertionError("Concrete four-path full schedule replay mismatch")
        result["base_master_key"]=mk
        result["four_master_keys"]=masters
        result["theta"]=f"{rkeys[0][10][1]:X}"
        result["candidate_X9_delta"]="0"*10+f"{candidate:X}"+"0"*5
        result["concrete_replay"]="PASS"
        result["states"]={r:[hexs(x) for x in rows] for r,rows in quartet.items()}
    elif status==z3.unknown:
        result["reason_unknown"]=solver.reason_unknown()
        result["inference"]="No SAT or UNSAT conclusion possible"
    elif status==z3.unsat:
        result["inference"]="For every true Omega_m master K, NO common X9 upper differential matching any of the four exhaustive possible values can satisfy the revised X10/X12 boomerang connection. The selected middle boundary, E0 characteristic requirement, or key-domain conditions must change to obtain a common-upper-trail 18-round distinguisher."
    args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:result.get(k) for k in ("status","seconds","candidate_X9_delta","base_master_key","inference")},indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
