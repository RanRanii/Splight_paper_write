"""V-03-C02: exact local 2-round quartet probability under real scheduled RK keys.

Enumerates both actual 16-bit S-box groups and independently checks their
factorization; separately performs a seeded concrete two-round boomerang
experiment. None of these checks includes external 8-round data conditions.
"""
from __future__ import annotations
import argparse
import json
import math
import random
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path
import z3
from v03_enumerate import build_constraints
from v03_model import DELTA_K, NABLA_K, check, _params, _module

S = _params.sbox
THETA = (0, 1, 2, 3, 8, 9, 10, 11)
EXPECTED = {0:337, 1:290, 2:279, 3:261, 8:337, 9:290, 10:279, 11:261}
DELTA_ENTRY = [int(c,16) for c in "2000000000000000"]
NABLA_EXIT = [int(c,16) for c in "0000000000000004"]


def xors(a,b):
    return [x^y for x,y in zip(a,b)]


def hexs(xs):
    return "".join(f"{x:X}" for x in xs)


def fg(x,k):
    a,b,c,d = [S[t] for t in x]
    y = (a^c^d, a, b^c, a^c)
    return [S[y[i]^k[i]] for i in range(4)]


def roundf(x,key):
    left,right = x[:8],x[8:]
    f = fg(left[:4],key[:4]) + fg(left[4:8],key[4:8])
    mixed = xors(f,right)
    return mixed[2:]+mixed[:2]+left


def invround(x,key):
    new_left,new_right = x[:8],x[8:]
    f = fg(new_right[:4],key[:4])+fg(new_right[4:],key[4:])
    unmixed = new_left[-2:]+new_left[:-2]
    return new_right+xors(unmixed,f)


def group16(value):
    return [(value>>12)&15,(value>>8)&15,(value>>4)&15,value&15]


def count_n10(key):
    """Exact 16-bit count for group 0, upper input difference (2,0,0,0)."""
    hist = Counter()
    for value in range(65536):
        x=group16(value)
        upper=[x[0]^2,x[1],x[2],x[3]]
        f0=fg(x,key)
        f1=fg(upper,key)
        hist[(f0[0]^f1[0],f0[1]^f1[1])]+=1
    if sum(hist.values())!=65536:
        raise AssertionError("n10 is not normalized")
    return hist


def four_term(a,b,e):
    return sum((S[z]^S[z^a]^S[z^b]^S[z^a^b^e])==0 for z in range(16))


def n11_formula():
    """Independent algebraic n11(u,v), 16^2 input values per (u,v)."""
    N={(a,b,e):four_term(a,b,e) for a in range(16) for b in range(16) for e in range(16)}
    out={}
    for u in range(16):
        for v in range(16):
            total=0
            for t2 in range(16):
                rho2 = S[t2]^S[t2^u]
                for t3 in range(16):
                    rho = rho2 ^ S[t3]^S[t3^v]
                    sigma = S[t3]^S[t3^4]^2
                    epsilon = S[t3]^S[t3^v]^S[t3^4]^S[t3^v^4]
                    total+=N[(rho,sigma,epsilon)]
            out[(u,v)]=16*total
    return out


def n11_direct(u,v,key):
    """Four-round-function quartet output XOR over all 2^16 group inputs."""
    lower_key = [key[0]^2,*key[1:]]
    successes=0
    for value in range(65536):
        x=group16(value)
        xu=[x[0],x[1],x[2]^u,x[3]^v]
        xl=[x[0],x[1],x[2],x[3]^4]
        xul=[x[0],x[1],x[2]^u,x[3]^v^4]
        a,b,c,d=fg(x,key),fg(xu,key),fg(xl,lower_key),fg(xul,lower_key)
        successes+=all((a[j]^b[j]^c[j]^d[j])==0 for j in range(4))
    return successes


def key_witnesses(theta):
    solver, base, _, _, _=build_constraints(True,True)
    solver.set(timeout=20000)
    from v03_enumerate import key_update
    # In the returned solver, theta was originally a symbolic round-key variable.
    # Rebuild access from the already returned key schedule instead.
    del key_update
    return solver, base


def solve_theta(theta, number=2):
    solver, base, _, keys, _ = build_constraints(True, True)
    solver.set(timeout=30000)
    solver.add(keys[0][10][1] == theta)
    out=[]
    for _ in range(number):
        status=solver.check()
        if status != z3.sat:
            if status == z3.unknown:
                raise RuntimeError(f"theta {theta:X}: unknown: {solver.reason_unknown()}")
            if not out:
                raise RuntimeError(f"theta {theta:X} unexpectedly UNSAT")
            break
        model=solver.model()
        master="".join(f"{model.eval(v,model_completion=True).as_long():X}" for v in base)
        checks, trajectories, masters=check(master)
        if not all(checks.values()):
            raise AssertionError(f"theta {theta:X}: witness failed domain predicates")
        actual=[t[1] for t in trajectories]
        if actual[0][10][1] != theta:
            raise AssertionError("theta witness has wrong concrete round key")
        if actual != [_module["key_schedule"](k,_params) for k in masters]:
            raise AssertionError("Independent key-schedule replay mismatch")
        out.append((master,masters,actual))
        solver.add(z3.Or(*[v != model.eval(v,model_completion=True) for v in base]))
    return out


def wilson(k,n,z=1.959963984540054):
    if n <= 0:
        raise ValueError("sample count must be positive")
    p=k/n
    d=1+z*z/n
    c=(p+z*z/(2*n))/d
    half=z*math.sqrt((p*(1-p)+z*z/(4*n))/n)/d
    return [max(0,c-half),min(1,c+half)]


def concrete_boomerang(keys,seed,samples):
    """Encrypt a/b; XOR lower delta; decrypt c/d; test upper input return."""
    rng=random.Random(seed)
    success=0
    first=None
    for _ in range(samples):
        a=[rng.getrandbits(4) for _ in range(16)]
        b=xors(a,DELTA_ENTRY)
        ct_a=roundf(roundf(a,keys[0][10]),keys[0][11])
        ct_b=roundf(roundf(b,keys[1][10]),keys[1][11])
        ct_c=xors(ct_a,NABLA_EXIT)
        ct_d=xors(ct_b,NABLA_EXIT)
        pt_c=invround(invround(ct_c,keys[2][11]),keys[2][10])
        pt_d=invround(invround(ct_d,keys[3][11]),keys[3][10])
        ok=xors(pt_c,pt_d)==DELTA_ENTRY
        success+=ok
        if ok and first is None:
            first={
                "input_ab":[hexs(a),hexs(b)],
                "exit_ab":[hexs(ct_a),hexs(ct_b)],
                "exit_cd":[hexs(ct_c),hexs(ct_d)],
                "input_cd":[hexs(pt_c),hexs(pt_d)],
            }
    return {"successes":success,"samples":samples,"frequency":success/samples,
            "wilson95":wilson(success,samples),"first_success_quartet":first}


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--samples",type=int,default=8192)
    args=p.parse_args()
    if args.samples<1:
        p.error("samples must be >=1")
    args.out.parent.mkdir(parents=True,exist_ok=True)
    start=time.perf_counter()
    n11=n11_formula()
    spot_values=((0,0),(2,0),(2,4),(1,2))
    records=[]
    for theta in THETA:
        witnesses=solve_theta(theta)
        n10s=[count_n10(keys[0][10][:4]) for _,_,keys in witnesses]
        if len(n10s)>1 and any(n10s[0]!=v for v in n10s[1:]):
            raise AssertionError(f"n10 depends on extra base-key nibbles, theta={theta:X}")
        n10=n10s[0]
        numerator=sum(n10.get((u,v),0)*n11[(u,v)] for u in range(16) for v in range(16))
        probability=Fraction(numerator,2**32)
        expected=Fraction(EXPECTED[theta],4096)
        if probability != expected:
            raise AssertionError(f"theta {theta:X}: local exact count {probability} != {expected}")
        master,masters,keys=witnesses[0]
        if theta == 0:
            # Independently validate the n11 formula against all 16-bit
            # plaintexts for nontrivial u,v and the ACTUAL global RK_11.
            spots=[]
            for u,v in spot_values:
                got=n11_direct(u,v,keys[0][11][4:8])
                exp=n11[(u,v)]
                if got != exp:
                    raise AssertionError(f"n11 direct mismatch ({u},{v}) {got}!={exp}")
                spots.append({"u":u,"v":v,"full_group_count":got,"formula_count":exp})
        else:
            spots=[]
        mc=concrete_boomerang(keys,20261124+theta,args.samples)
        if not (mc["wilson95"][0] <= float(probability) <= mc["wilson95"][1]):
            # A 95% interval can miss by chance; retain the observation rather
            # than making a valid random fluctuation an experiment failure.
            mc["theory_inside_wilson95"]=False
        else:
            mc["theory_inside_wilson95"]=True
        records.append({
            "theta":f"{theta:X}",
            "base_keys":[w[0] for w in witnesses],
            "independent_key_schedule_check":"PASS",
            "actual_round_keys_10_11":[hexs(rk) for rk in keys[0][10:12]],
            "local_group_count_n10_total":sum(n10.values()),
            "local_group_count_n11_expected_normalization":65536,
            "n11_independent_direct_spots":spots,
            "exact_local_numerator_on_2_pow_32":str(numerator),
            "exact_local_probability":f"{EXPECTED[theta]}/4096",
            "exact_local_fraction":str(probability),
            "mc":mc
        })
    # Equal-weight 8-theta average is an estimate from V-03-A/B, not proved
    # by these exact per-theta local tests.
    weighted=Fraction(sum(EXPECTED[t] for t in THETA),8*4096)
    result={
        "task":"V-03-C02",
        "status":"PASS_CONDITIONAL_LOCAL_PROBABILITY",
        "conditional_model":"Uniform 64-bit local input per fixed valid four-master-key schedule; not conditioned on external E0/E1 events.",
        "full_local_round_numbers":[10,11],
        "global_round_constants":"actual full-round keys from Splight 22-round key schedule",
        "exact_probability_table":records,
        "arithmetic_equal_weight_average":str(weighted),
        "weights_statement":"Equal 1/8 weights are approximate key-domain counting estimates from V-03-A/B, not exact uniformity proof.",
        "source_implementation":"vendored enc.py plus independent direct group counter",
        "runtime_seconds":time.perf_counter()-start
    }
    args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":result["status"],
      "local_probabilities":[(r["theta"],r["exact_local_fraction"]) for r in records],
      "all_wilson_contain_theory":all(r["mc"]["theory_inside_wilson95"] for r in records),
      "runtime_seconds":result["runtime_seconds"]},indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
