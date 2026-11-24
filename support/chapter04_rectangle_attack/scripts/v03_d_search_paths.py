"""D-02: search compatible real-data outer trails and revised 2r RK middle.

All input/output differences are frozen from accepted cipher-specific trails.
Separate outer-path SAT is not a full boomerang proof. Full quartet queries
are bounded and may remain UNKNOWN. SAT witnesses are always concretely replayed.
"""
from __future__ import annotations
import argparse
import json
import time
from pathlib import Path
import z3

from v03_model import check, hx, xor, _module, _params
from v03_c_fourpath_verify import symbolic_round
from v03_c_middle_probability import roundf, xors, hexs, THETA

ROOT=Path(__file__).resolve().parents[1]
ANCHOR="A043F9645102B05409859E33DA128E71"
SOURCE=ROOT/"artifacts/rk/v03_d_20261124/source_frozen/original_8-2-8.json"
C02=ROOT/"artifacts/rk/v03_c_20261124/run-45347760208/c02.json"
UPPER_EDGES=(("upper_ab",0,1),("upper_cd",2,3))
LOWER_EDGES=(("lower_ac",0,2),("lower_bd",1,3))


def nibs(a):
    return [int(c,16) for c in a]


def paths():
    legacy=json.loads(SOURCE.read_text(encoding="utf-8"))
    upper=[legacy["diff_upper_trail"][f"x_{i}"].upper() for i in range(9)]
    lower=[legacy["diff_lower_trail"][f"x_{i}"].upper() for i in range(9)]
    return upper,lower


def get_anchor():
    checks,tr,masters=check(ANCHOR)
    if not all(checks.values()):
        raise AssertionError("Anchor key outside strengthened domain")
    keys=[t[1] for t in tr]
    if keys!=[_module["key_schedule"](k,_params) for k in masters]:
        raise AssertionError("Concrete schedules do not independently match")
    return keys,masters


def extract(zmodel,positions):
    return [[zmodel.eval(v,model_completion=True).as_long() for v in row] for row in positions]


def run_outer_edge(keys,name,u,v,first,differences,timeout_ms):
    solver=z3.SolverFor("QF_BV")
    solver.set(random_seed=20261124,timeout=timeout_ms)
    state=[z3.BitVec(f"p_{name}_0_{j}",4) for j in range(16)]
    steps=[state]
    delta=[nibs(q) for q in differences]
    for t in range(8):
        other=[state[j]^z3.BitVecVal(delta[t][j],4) for j in range(16)]
        a_next=symbolic_round(state,keys[u][first+t])
        b_next=symbolic_round(other,keys[v][first+t])
        next_vars=[z3.BitVec(f"p_{name}_{t+1}_{j}",4) for j in range(16)]
        for j in range(16):
            solver.add(next_vars[j]==a_next[j])
            solver.add(next_vars[j]^b_next[j]==delta[t+1][j])
        state=next_vars
        steps.append(state)
    begin=time.perf_counter()
    status=solver.check()
    record={
        "edge":name,"master_indices":[u,v],"start_full_round":first,
        "fixed_state_difference_trail":differences,
        "status":str(status),"seconds":time.perf_counter()-begin,
        "timeout_ms":timeout_ms,
        "scope":"All nine consecutive 64-bit differential states for the selected 8-round external edge under one fixed real four-key schedule."
    }
    if status==z3.unknown:
        record["reason_unknown"]=solver.reason_unknown()
    if status==z3.sat:
        base_states=[extract(solver.model(),[row])[0] for row in steps]
        partner_states=[xors(base_states[i],delta[i]) for i in range(9)]
        for i in range(8):
            if roundf(base_states[i],keys[u][first+i])!=base_states[i+1]:
                raise AssertionError(f"{name} base replay mismatch round {first+i}")
            if roundf(partner_states[i],keys[v][first+i])!=partner_states[i+1]:
                raise AssertionError(f"{name} partner replay mismatch round {first+i}")
        record["replay"]="PASS"
        record["base_states"]=[hexs(row) for row in base_states]
        record["partner_states"]=[hexs(row) for row in partner_states]
    return record


def verify_local_middle():
    data=json.loads(C02.read_text(encoding="utf-8"))
    if data.get("status")!="PASS_CONDITIONAL_LOCAL_PROBABILITY":
        raise AssertionError("Frozen local C02 result incomplete")
    out=[]
    for record in data["exact_probability_table"]:
        theta=int(record["theta"],16)
        anchor=record["base_keys"][0]
        checks,trajectories,masters=check(anchor)
        if not all(checks.values()):
            raise AssertionError("Middle witness base key not in Omega_m")
        ks=[t[1] for t in trajectories]
        if ks[0][10][1]!=theta:
            raise AssertionError("Theta changed")
        mc=record["mc"]
        quartet=mc["first_success_quartet"]
        if not quartet:
            raise AssertionError("Every C02 theta should provide a concrete success")
        X10=[nibs(t) for t in quartet["input_ab"]+quartet["input_cd"]]
        X11=[roundf(X10[i],ks[i][10]) for i in range(4)]
        X12=[roundf(X11[i],ks[i][11]) for i in range(4)]
        for i in range(2):
            if hexs(X12[i])!=quartet["exit_ab"][i]:
                raise AssertionError("Archived upper two-round exit mismatch")
            if hexs(X12[i+2])!=quartet["exit_cd"][i]:
                raise AssertionError("Archived lower two-round exit mismatch")
        entry=nibs("2000000000000000")
        exit=nibs("0000000000000004")
        if xors(X10[0],X10[1])!=entry or xors(X10[2],X10[3])!=entry:
            raise AssertionError("Local upper input differences incompatible")
        if xors(X12[0],X12[2])!=exit or xors(X12[1],X12[3])!=exit:
            raise AssertionError("Local lower output differences incompatible")
        out.append({
            "theta":record["theta"],"base_key":anchor,"four_master_keys":masters,
            "full_round_key_diffs_upper":[hexs(xors(ks[0][r],ks[1][r])) for r in (10,11)],
            "full_round_key_diffs_lower":[hexs(xors(ks[0][r],ks[2][r])) for r in (10,11)],
            "X10":[hexs(x) for x in X10],
            "X11":[hexs(x) for x in X11],
            "X12":[hexs(x) for x in X12],
            "X11_upper_diffs":[hexs(xors(X11[0],X11[1])),hexs(xors(X11[2],X11[3]))],
            "X11_lower_diffs":[hexs(xors(X11[0],X11[2])),hexs(xors(X11[1],X11[3]))],
            "replay":"PASS"
        })
    return out


def full_joint(keys,upper,lower,timeout_ms):
    """All 4 real paths over 18 rounds with both outer differential trails.
    This is a uniform input-tagged quartet SAT search, not a probability count.
    """
    solver=z3.SolverFor("QF_BV")
    solver.set(timeout=timeout_ms,random_seed=20261124)
    alpha=nibs(upper[0])
    A=[z3.BitVec(f"d02_A_0_{j}",4) for j in range(16)]
    C=[z3.BitVec(f"d02_C_0_{j}",4) for j in range(16)]
    B=[A[j]^alpha[j] for j in range(16)]
    D=[C[j]^alpha[j] for j in range(16)]
    states=[[A,B,C,D]]
    du=[nibs(x) for x in upper]
    dl=[nibs(x) for x in lower]
    for t in range(19):
        current=states[-1]
        if t<=8:
            for u,v in ((0,1),(2,3)):
                for j in range(16):
                    solver.add(current[u][j]^current[v][j]==du[t][j])
        if t>=10:
            for u,v in ((0,2),(1,3)):
                for j in range(16):
                    solver.add(current[u][j]^current[v][j]==dl[t-10][j])
        if t==18:
            break
        next_state=[]
        for u in range(4):
            new=[z3.BitVec(f"d02_{u}_{t+1}_{j}",4) for j in range(16)]
            expression=symbolic_round(current[u],keys[u][2+t])
            for j in range(16):
                solver.add(new[j]==expression[j])
            next_state.append(new)
        states.append(next_state)
    begin=time.perf_counter()
    status=solver.check()
    result={
        "status":str(status),"seconds":time.perf_counter()-begin,
        "timeout_ms":timeout_ms,
        "rounds":"Full 2..19 (18 rounds)",
        "constraints":"Both upper a/b and c/d x2..x10 trails AND both lower a/c and b/d x12..x20 trails, real four-key schedule; key middle with revised zero upper RK_10/RK_11",
        "interpretation":"SAT yields a concrete full-data quartet for this fixed K and these exact outer differential states, UNKNOWN yields no conclusion, UNSAT is only for this fixed K and frozen outer paths."
    }
    if status==z3.unknown:
        result["reason_unknown"]=solver.reason_unknown()
    if status==z3.sat:
        model=solver.model()
        actual=[[extract(model,[states[t][u]])[0] for u in range(4)] for t in range(19)]
        for t in range(18):
            for u in range(4):
                if roundf(actual[t][u],keys[u][t+2])!=actual[t+1][u]:
                    raise AssertionError(f"18r concrete quartet replay mismatch at t={t} u={u}")
        for t in range(19):
            if t<=8:
                for u,v in ((0,1),(2,3)):
                    if xors(actual[t][u],actual[t][v])!=du[t]:
                        raise AssertionError(f"18r upper trail replay mismatch t={t}")
            if t>=10:
                for u,v in ((0,2),(1,3)):
                    if xors(actual[t][u],actual[t][v])!=dl[t-10]:
                        raise AssertionError(f"18r lower trail replay mismatch t={t}")
        result["replay"]="PASS"
        result["four_path_states_X2_to_X20"]=[[hexs(s) for s in rows] for rows in actual]
        result["middle_X10_X11_X12"]={
            "X10":[hexs(x) for x in actual[8]],
            "X11":[hexs(x) for x in actual[9]],
            "X12":[hexs(x) for x in actual[10]]
        }
    return result


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--edge-timeout-ms",type=int,default=20000)
    p.add_argument("--joint-timeout-ms",type=int,default=60000)
    args=p.parse_args()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    keys,masters=get_anchor()
    upper,lower=paths()
    edges=[]
    for name,u,v in UPPER_EDGES:
        r=run_outer_edge(keys,name,u,v,2,upper,args.edge_timeout_ms)
        edges.append(r)
        print(json.dumps({"edge":name,"status":r["status"],"seconds":r["seconds"]}),flush=True)
    for name,u,v in LOWER_EDGES:
        r=run_outer_edge(keys,name,u,v,12,lower,args.edge_timeout_ms)
        edges.append(r)
        print(json.dumps({"edge":name,"status":r["status"],"seconds":r["seconds"]}),flush=True)
    middle=verify_local_middle()
    full=full_joint(keys,upper,lower,args.joint_timeout_ms)
    result={
        "task":"V-03-D02",
        "status":"SEARCH_CONCLUDED_WITH_" + full["status"].upper(),
        "base_key":ANCHOR,"four_master_keys":masters,
        "external_edge_paths":edges,
        "external_all_four_SAT":all(x["status"]=="sat" for x in edges),
        "revised_middle_eight_theta_quartets":middle,
        "middle_all_local_replays_PASS":all(x["replay"]=="PASS" for x in middle),
        "full_joint_18r":full,
        "disclaimer":"Four standalone 8-round path SAT solutions plus a separate local 2-round quartet cannot be pasted together to prove a global quartet. Only full_joint SAT with concrete replay proves one global witness; neither result is a full probability estimate.",
        "original_legacy_middle":"Incompatible nonzero upper RK activity excluded by prior C01 UNSAT.",
    }
    args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({
        "task":"V-03-D02","status":result["status"],
        "edge_statuses":{x["edge"]:x["status"] for x in edges},
        "local_quartets":len(middle),
        "joint_status":full["status"],"joint_seconds":full["seconds"]
    },indent=2))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
