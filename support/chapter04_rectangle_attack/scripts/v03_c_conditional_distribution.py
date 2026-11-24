"""V-03-C03: diagnostic sampling of middle inputs conditioned on upper E0.

NOT a full RK boomerang probability. Measures one upper-outer E0 event at
X2->X10 separately, then locally checks the true two-round return event
under the actual four related round-key schedules.
"""
from __future__ import annotations
import argparse
import json
import random
import time
from pathlib import Path
from v03_c_middle_probability import (
    THETA, EXPECTED, DELTA_ENTRY, NABLA_EXIT, roundf, invround,
    xors, hexs, solve_theta, wilson,
)

ALPHA_CORE=[int(c,16) for c in "0000000000000200"]


def forward_segment(state,keyset,first=2,last=10):
    x=state
    for round_index in range(first,last):
        x=roundf(x,keyset[round_index])
    return x


def local_return(start_left,start_right,keys,upper_indices,lower_indices):
    i,j=upper_indices
    c,d=lower_indices
    y_i=roundf(roundf(start_left,keys[i][10]),keys[i][11])
    y_j=roundf(roundf(start_right,keys[j][10]),keys[j][11])
    z_c=xors(y_i,NABLA_EXIT)
    z_d=xors(y_j,NABLA_EXIT)
    x_c=invround(invround(z_c,keys[c][11]),keys[c][10])
    x_d=invround(invround(z_d,keys[d][11]),keys[d][10])
    return xors(x_c,x_d)==DELTA_ENTRY


def sample_one(theta, keys, n, seed, upper_indices, lower_indices):
    rand=random.Random(seed)
    hits=0
    middle_successes=0
    unconditional_nibble=[0]*16
    conditioned_nibble0=[0]*16
    conditioned_nibble1=[0]*16
    examples=[]
    i,j=upper_indices
    for _ in range(n):
        a=[rand.getrandbits(4) for _ in range(16)]
        b=xors(a,ALPHA_CORE)
        xa=forward_segment(a,keys[i])
        xb=forward_segment(b,keys[j])
        unconditional_nibble[xa[0]]+=1
        if xors(xa,xb)!=DELTA_ENTRY:
            continue
        hits+=1
        conditioned_nibble0[xa[0]]+=1
        conditioned_nibble1[xa[1]]+=1
        is_return=local_return(xa,xb,keys,upper_indices,lower_indices)
        middle_successes+=is_return
        if len(examples)<3:
            examples.append({
                "X2_upper_pair":[hexs(a),hexs(b)],
                "X10_upper_pair":[hexs(xa),hexs(xb)],
                "middle_return":bool(is_return),
            })
    return {
        "theta":f"{theta:X}",
        "upper_start_pair":list(upper_indices),
        "lower_partner_pair":list(lower_indices),
        "sampling":"uniform independent X2 base state, fixed upper alpha difference",
        "upper_outer_rounds":"full 2..9",
        "upper_boundary":"X10 upper difference 2000000000000000",
        "outer_samples":n,
        "outer_hits":hits,
        "outer_frequency":hits/n,
        "outer_wilson95":wilson(hits,n),
        "conditioned_middle_input_nibble0_hist":conditioned_nibble0,
        "conditioned_middle_input_nibble1_hist":conditioned_nibble1,
        "unconditional_middle_input_nibble0_hist":unconditional_nibble,
        "conditioned_local_return_hits":middle_successes,
        "conditioned_local_return_trials":hits,
        "conditioned_local_return_frequency":middle_successes/hits if hits else None,
        "conditioned_local_return_wilson95":wilson(middle_successes,hits) if hits else None,
        "unconditional_local_r_theta":EXPECTED[theta]/4096,
        "examples":examples,
        "note":"Conditioned only on one upper E0 pair. Does not impose the lower E1 event, both upper pairs simultaneously, or the full quartet.",
    }


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--samples-per-theta-edge",type=int,default=16384)
    args=p.parse_args()
    if args.samples_per_theta_edge<1:
        p.error("samples-per-theta-edge must be positive")
    args.out.parent.mkdir(parents=True,exist_ok=True)
    start=time.perf_counter()
    all_records=[]
    for theta in THETA:
        master, masters, keys=solve_theta(theta,number=1)[0]
        for edge, partners in [((0,1),(2,3)),((2,3),(0,1))]:
            out=sample_one(theta,keys,args.samples_per_theta_edge,
                20261124+17*theta+edge[0]*10009,edge,partners)
            out["base_master"]=master
            all_records.append(out)
            print(f"C03 theta={theta:X} edge={edge[0]},{edge[1]} "
                  f"outer={out['outer_hits']}/{out['outer_samples']} "
                  f"local={out['conditioned_local_return_hits']}/{out['conditioned_local_return_trials']}",flush=True)
    missing=[x for x in all_records if not x["outer_hits"]]
    result={
        "task":"V-03-C03",
        "status":"FINITE_SAMPLE_DIAGNOSTIC" if not missing else "FINITE_SAMPLE_INCONCLUSIVE_FOR_SOME_SLICES",
        "sampling_distribution":"Uniform core input X2 for each selected upper edge; fixed K from SAT witness of each theta",
        "conditioning":"Single upper external event E0 only, X2->X10",
        "theta_domain":"eight reachable values in Omega_K^(m)",
        "not_measured":"P(M|complete E0 and E1 and theta) for an actual 18-round quartet",
        "never_extrapolate":"Absence of sampled hits cannot imply UNSAT. Difference between finite-sample frequency and local formula cannot prove or disprove full probability independence.",
        "records":all_records,
        "elapsed_seconds":time.perf_counter()-start
    }
    args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return 0


if __name__=="__main__":
    raise SystemExit(main())
