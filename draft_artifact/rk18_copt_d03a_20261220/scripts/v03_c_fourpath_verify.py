"""V-03-C04: four-key real-round quartet SAT on a fixed valid master.

The 18-round query enforces ONLY the externally specified alpha and delta
on a fixed K in Omega_m; it does NOT enforce the legacy incompatible 8-2-8
internal characteristic. Hence SAT never certifies the old distinguisher.
"""
from __future__ import annotations
import argparse
import json
import time
from pathlib import Path
import z3
from v03_model import check, hx, _params, _module
from v03_c_middle_probability import roundf, xors

ANCHOR="A043F9645102B05409859E33DA128E71"
SBOX=list(_params.sbox)


def hxv(s):
    return [int(c,16) for c in s]


def sbox(z):
    out=z3.BitVecVal(SBOX[15],4)
    for inp in range(14,-1,-1):
        out=z3.If(z==inp,z3.BitVecVal(SBOX[inp],4),out)
    return out


def symbolic_round(state,round_key):
    left,right=state[:8],state[8:]
    ys=[sbox(x) for x in left]
    interm=[]
    for off in (0,4):
        a,b,c,d=ys[off:off+4]
        interm.extend([a^c^d,a,b^c,a^c])
    f=[sbox(interm[i]^z3.BitVecVal(round_key[i],4)) for i in range(8)]
    mixed=[f[i]^right[i] for i in range(8)]
    return mixed[2:]+mixed[:2]+left


def symbolic_encrypt(state,keys,start,num_rounds):
    out=state
    for i in range(start,start+num_rounds):
        out=symbolic_round(out,keys[i])
    return out


def replay(state,keys,start,num_rounds):
    out=state
    for i in range(start,start+num_rounds):
        out=roundf(out,keys[i])
    return out


def solve_case(outer_keys,start,num_rounds,alpha_hex,delta_hex,timeout_ms):
    alpha=hxv(alpha_hex)
    delta=hxv(delta_hex)
    solver=z3.SolverFor("QF_BV")
    solver.set(timeout=timeout_ms,random_seed=20261124)
    A=[z3.BitVec(f"quartet_a_{start}_{j}",4) for j in range(16)]
    C=[z3.BitVec(f"quartet_c_{start}_{j}",4) for j in range(16)]
    B=[A[j]^alpha[j] for j in range(16)]
    D=[C[j]^alpha[j] for j in range(16)]
    ins=[A,B,C,D]
    outs=[symbolic_encrypt(ins[t],outer_keys[t],start,num_rounds) for t in range(4)]
    for j in range(16):
        solver.add(outs[0][j]^outs[2][j] == delta[j])
        solver.add(outs[1][j]^outs[3][j] == delta[j])
    started=time.perf_counter()
    status=solver.check()
    elapsed=time.perf_counter()-started
    rec={
        "start_round":start,"num_rounds":num_rounds,
        "input_upper_difference":alpha_hex,
        "output_lower_difference":delta_hex,
        "status":str(status),
        "solver_seconds":elapsed,"timeout_ms":timeout_ms,
        "scope":"Fixed true 22-round key schedule; boundary quartet only, no legacy characteristic intermediate constraints.",
    }
    if status==z3.sat:
        model=solver.model()
        concrete_in=[[model.eval(x,model_completion=True).as_long() for x in track] for track in ins]
        concrete_out=[replay(concrete_in[t],outer_keys[t],start,num_rounds) for t in range(4)]
        if xors(concrete_in[0],concrete_in[1])!=alpha or xors(concrete_in[2],concrete_in[3])!=alpha:
            raise AssertionError("Quartet input replay failed")
        if xors(concrete_out[0],concrete_out[2])!=delta or xors(concrete_out[1],concrete_out[3])!=delta:
            raise AssertionError("Quartet output replay failed")
        rec["replay"]="PASS"
        rec["inputs_abcd"]=[hx(x) for x in concrete_in]
        rec["outputs_abcd"]=[hx(x) for x in concrete_out]
    elif status==z3.unknown:
        rec["reason_unknown"]=solver.reason_unknown()
        rec["inference"]="UNDETERMINED, cannot infer impossible or possible"
    elif status==z3.unsat:
        rec["inference"]="UNSAT for exactly this one fixed base key and boundary event; not the entire key domain"
    else:
        raise RuntimeError(f"Unexpected status {status}")
    return rec


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--sanity-timeout-ms",type=int,default=15000)
    p.add_argument("--full-timeout-ms",type=int,default=60000)
    args=p.parse_args()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    checks,trajectories,masters=check(ANCHOR)
    if not all(checks.values()):
        raise AssertionError("Fixed key is not in Omega_m")
    keys=[x[1] for x in trajectories]
    external=[_module["key_schedule"](master,_params) for master in masters]
    if keys!=external:
        raise AssertionError("Independent four-master key-schedule replay failed")
    sanity=solve_case(keys,10,2,"2000000000000000","0000000000000004",args.sanity_timeout_ms)
    if sanity["status"]!="sat" or sanity.get("replay")!="PASS":
        raise AssertionError(f"Local 2-round SAT sanity failed: {sanity}")
    full=solve_case(keys,2,18,"0000000000000200","00A0000000000000",args.full_timeout_ms)
    result={
        "task":"V-03-C04","status":"LOCAL_SAT_GLOBAL_"+full["status"].upper(),
        "base_master_key":ANCHOR,
        "four_master_keys":masters,
        "four_master_keys_schedule_replay":"PASS",
        "local_two_round_fourpath":sanity,
        "full_18_round_boundary_quartet":full,
        "original_legacy_trail":"INCOMPATIBLE_WITH_OMEGA_M, independently demonstrated by C01 key-schedule UNSAT",
        "full_query_does_not_enforce":"Legacy middle key activity or full internal DDT characteristic; a positive boundary quartet cannot establish 8-2-8 characteristic probability",
        "inference_policy":"UNKNOWN or timeout -> UNDETERMINED; SAT -> specific concrete witness; UNSAT -> fixed-key query only",
    }
    args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":result["status"],"sanity":sanity["status"],"full":full["status"],"full_seconds":full["solver_seconds"]},indent=2))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
