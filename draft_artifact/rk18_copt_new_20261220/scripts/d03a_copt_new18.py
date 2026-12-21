"""D-03-A: original standalone 18-round Splight, no 22-round extension.

Three separate objects: (i) original truncated middle key masks, (ii)
original concrete outer trails with their recorded key-state characteristics,
(iii) endpoint boomerang, without an assumed internal characteristic.
All keys are true 18-round schedules from four XOR-related 128-bit masters.
"""
from __future__ import annotations
import argparse,json,time
from pathlib import Path
import z3
from v03_enumerate import key_update
from v03_c_fourpath_verify import sbox
from v03_model import _module
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/"source_frozen/copt_new_8-2-8.json"
P=_module["SplightParams"](rounds=18,round_const_start=0)
U=((0,1),(2,3))
L=((0,2),(1,3))
def hx(a): return "".join(f"{x:X}" for x in a)
def nv(s): return [int(c,16) for c in s]
def xor(a,b): return [x^y for x,y in zip(a,b)]
def fresh(name,n=16): return [z3.BitVec(f"{name}_{i}",4) for i in range(n)]
def eq(s,a,b): s.add(*[x==y for x,y in zip(a,b)])
def deq(s,a,b,d): s.add(*[x^y==v for x,y,v in zip(a,b,nv(d))])
def flat(x): return sum(x,[])
def concrete_round(x,k):
    left=x[:8]
    f=_module["round_function"](left,k,P)
    mixed=xor(f,x[8:])
    return mixed[2:]+mixed[:2]+left
def sf(left,k):
    vals=[sbox(x) for x in left]
    out=[]
    for off in (0,4):
        a,b,c,d=vals[off:off+4]
        out.extend([a^c^d,a,b^c,a^c])
    return [sbox(x^y) for x,y in zip(out,k)]
def forward(x,k):
    f=sf(x[:8],k)
    mix=xor(f,x[8:])
    return mix[2:]+mix[:2]+x[:8]
def backward(x,k):
    return x[8:]+xor(sf(x[8:],k),x[6:8]+x[:6])
def val(m,a): return [m.eval(x,model_completion=True).as_long() for x in a]
def sources():
    j=json.loads(SRC.read_text())
    return j,j["diff_upper_trail"],j["diff_lower_trail"]
def make(mode,timeout):
    j,up,lo=sources()
    s=z3.SolverFor("QF_BV");s.set(timeout=timeout,random_seed=20261124)
    b=fresh("mk",32)
    d=nv(up["master_key_diff"]);n=nv(lo["master_key_diff"])
    masters=[b,xor(b,d),xor(b,n),xor(b,xor(d,n))]
    ks=[];rk=[]
    for u,m in enumerate(masters):
        states=[[m[i:i+8] for i in range(0,32,8)]]
        keys=[]
        for r in range(18):
            nxt,k=key_update(s,states[-1],f"a{u}",r)
            states.append(nxt);keys.append(k)
        ks.append(states);rk.append(keys)
    if mode in ("outer_rk","recorded_ks"):
        for edges,trail,offset in ((U,up,0),(L,lo,10)):
            for u,v in edges:
                for t in range(8): deq(s,rk[u][t+offset],rk[v][t+offset],trail[f"rk_{t}"])
    if mode=="recorded_ks":
        for edges,trail,last in ((U,up,8),(L,lo,18)):
            for u,v in edges:
                for i in range(last+1):
                    deq(s,flat(ks[u][i]),flat(ks[v][i]),trail[f"ks_global_{i}"])
    return s,b,masters,ks,rk
def concrete_schedule(m):
    k=nv(m)
    states=[k]
    for r in range(18):
        a,b,c,d=[k[i:i+8] for i in range(0,32,8)]
        nk=xor(xor(_module["key_core"](a,P),b),_module["round_constant_nibbles"](r,P))
        k=nk+c+d+a;states.append(k)
    keys=_module["key_schedule"](m,P)
    assert keys==[x[:8] for x in states[1:]]
    return states,keys
def add_pair(s,x,edges,d):
    for u,v in edges: deq(s,x[u],x[v],d)
def fresh_round(s,x,rk,r):
    out=[fresh(f"x{r+1}_{u}") for u in range(4)]
    for u in range(4): eq(s,out[u],forward(x[u],rk[u][r]))
    return out
def layers(x,k):
    y=[sbox(t) for t in x[:8]];l=[]
    for off in (0,4):
        a,b,c,d=y[off:off+4];l.extend([a^c^d,a,b^c,a^c])
    ak=xor(l,k);return {"y":y,"l":l,"ak":ak,"z":[sbox(t) for t in ak]}
def add_exact_layers(s,x,rk,edges,trail,t,r):
    q=[layers(x[u],rk[u][r]) for u in range(4)]
    for u,v in edges:
        for name in ("y","l","ak","z"):
            deq(s,q[u][name],q[v][name],trail[f"{name}_{t}"])
def build_data(s,rk,scope):
    _,up,lo=sources()
    if scope=="middle": start,end=8,10
    elif scope=="last_upper_middle": start,end=7,10
    elif scope=="full": start,end=0,18
    elif scope=="endpoints": start,end=0,18
    else: raise ValueError(scope)
    if scope=="full":
        # Cutpoint at X8. Exact outer states plus every recorded y/l/ak/z.
        a,c=fresh("mid_a"),fresh("mid_c")
        du=nv(up["x_8"])
        x=[a,xor(a,du),c,xor(c,du)]
        states={8:x}
        for r in reversed(range(8)):
            prev=[fresh(f"rev_{r}_{u}") for u in range(4)]
            for u in range(4): eq(s,prev[u],backward(x[u],rk[u][r]))
            add_pair(s,prev,U,up[f"x_{r}"])
            add_exact_layers(s,prev,rk,U,up,r,r)
            states[r]=prev;x=prev
        x=states[8]
        for r in range(8,18):
            if r>=10: add_exact_layers(s,x,rk,L,lo,r-10,r)
            x=fresh_round(s,x,rk,r);states[r+1]=x
            if r+1>=10: add_pair(s,x,L,lo[f"x_{r+1-10}"])
        return states
    a,c=fresh("base_a"),fresh("base_c")
    diff=up[f"x_{start}"] if scope!="endpoints" else up["x_0"]
    d=nv(diff)
    x=[a,xor(a,d),c,xor(c,d)];states={start:x}
    for r in range(start,end):
        x=fresh_round(s,x,rk,r);states[r+1]=x
        if scope=="last_upper_middle" and r==7: add_pair(s,x,U,up["x_8"])
    add_pair(s,x,L,lo["x_8" if scope=="endpoints" else "x_0"])
    return states
def replay(m,masters,ks,rk,states,scope,mode):
    _,up,lo=sources()
    mk=[hx(val(m,k)) for k in masters]
    assert xor(nv(mk[0]),nv(mk[1]))==nv(up["master_key_diff"])
    assert xor(nv(mk[0]),nv(mk[2]))==nv(lo["master_key_diff"])
    assert xor(nv(mk[2]),nv(mk[3]))==nv(up["master_key_diff"])
    assert xor(nv(mk[1]),nv(mk[3]))==nv(lo["master_key_diff"])
    sched=[concrete_schedule(k) for k in mk]
    for u,(ss,rr) in enumerate(sched):
        assert rr==[val(m,x) for x in rk[u]]
        assert ss==[val(m,flat(x)) for x in ks[u]]
    if mode in ("outer_rk","recorded_ks"):
        for edges,trail,offset in ((U,up,0),(L,lo,10)):
            for u,v in edges:
                for t in range(8): assert hx(xor(sched[u][1][t+offset],sched[v][1][t+offset]))==trail[f"rk_{t}"]
    if mode=="recorded_ks":
        for edges,trail,last in ((U,up,8),(L,lo,18)):
            for u,v in edges:
                for r in range(last+1): assert hx(xor(sched[u][0][r],sched[v][0][r]))==trail[f"ks_global_{r}"]
    out={"masters":mk,"middle_rk_differences":{},"replay":"PASS"}
    for r in (7,8,9):
        out["middle_rk_differences"][str(r)]=[hx(xor(sched[u][1][r],sched[v][1][r])) for u,v in U+L]
    if states:
        tr={r:[val(m,x) for x in q] for r,q in states.items()}
        for r in sorted(tr):
            if r+1 not in tr: continue
            for u in range(4): assert concrete_round(tr[r][u],sched[u][1][r])==tr[r+1][u]
        def verify(r,edges,d):
            for u,v in edges: assert hx(xor(tr[r][u],tr[r][v]))==d
        if scope=="full":
            for r in range(9): verify(r,U,up[f"x_{r}"])
            for r in range(10,19): verify(r,L,lo[f"x_{r-10}"])
            for edges,trail,offset in ((U,up,0),(L,lo,10)):
                for t in range(8):
                    r=t+offset;layer=[]
                    for u in range(4):
                        y=_module["s_layer"](tr[r][u][:8],P)
                        l=_module["linear_layer"](y,P);ak=xor(l,sched[u][1][r]);z=_module["s_layer"](ak,P)
                        layer.append(dict(y=y,l=l,ak=ak,z=z))
                    for u,v in edges:
                        for name in ("y","l","ak","z"): assert hx(xor(layer[u][name],layer[v][name]))==trail[f"{name}_{t}"]
        elif scope=="middle": verify(8,U,up["x_8"]);verify(10,L,lo["x_0"])
        elif scope=="last_upper_middle":
            verify(7,U,up["x_7"]);verify(8,U,up["x_8"]);verify(10,L,lo["x_0"])
        elif scope=="endpoints": verify(0,U,up["x_0"]);verify(18,L,lo["x_8"])
        out["data_states"]={str(r):[hx(x) for x in q] for r,q in tr.items()}
    return out
def query(name,mode,scope,timeout,mask=None):
    s,b,masters,ks,rk=make(mode,timeout)
    j,up,lo=sources()
    if mask is not None:
        r,pos=mask
        # Original truncated upper active nibble. One edge suffices to refute.
        assert j["upper_trail"][f"rk_{r}"][pos]=="1"
        s.add(rk[0][r][pos]^rk[1][r][pos]!=0)
    states=build_data(s,rk,scope) if scope else None
    t=time.perf_counter();st=s.check()
    out={"name":name,"key_mode":mode,"data_scope":scope,"status":str(st),"seconds":time.perf_counter()-t,"timeout_ms":timeout}
    if mask: out["original_truncated_required_active_rk"]=list(mask)
    if st==z3.sat: out["witness"]=replay(s.model(),masters,ks,rk,states,scope,mode)
    elif st==z3.unknown: out["reason_unknown"]=s.reason_unknown()
    print(json.dumps({k:v for k,v in out.items() if k!="witness"}),flush=True)
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);p.add_argument("--timeout-ms",type=int,default=30000);p.add_argument("--full-timeout-ms",type=int,default=90000);a=p.parse_args()
    a.out.parent.mkdir(parents=True,exist_ok=True)
    j,up,lo=sources()
    rows=[]
    def q(name,mode,scope=None,mask=None,full=False):
        rec=query(name,mode,scope,a.full_timeout_ms if full else a.timeout_ms,mask)
        rows.append(rec)
        a.out.with_suffix(".partial.json").write_text(json.dumps(rows,indent=2)+"\n")
        return rec["status"]
    q("core_entry_key_domain","entry")
    rk8_pos=[i for i,ch in enumerate(j["upper_trail"]["rk_8"]) if ch=="1"]
    rk9_pos=[i for i,ch in enumerate(j["upper_trail"]["rk_9"]) if ch=="1"]
    assert len(rk8_pos)==1 and len(rk9_pos)==1,(rk8_pos,rk9_pos)
    q("truncated_upper_rk8_active","entry",mask=(8,rk8_pos[0]))
    q("truncated_upper_rk9_active","entry",mask=(9,rk9_pos[0]))
    q("recorded_outer_rk_key_domain","outer_rk")
    q("recorded_key_characteristics","recorded_ks")
    q("standalone_middle","entry","middle")
    a0=q("last_upper_middle_entry","entry","last_upper_middle")
    a1=q("last_upper_middle_outer_rk","outer_rk","last_upper_middle")
    a2=q("last_upper_middle_recorded_ks","recorded_ks","last_upper_middle")
    # An UNSAT local necessary condition logically excludes the stronger
    # fixed outer exact path. Otherwise actually solve the full exact path.
    if a0=="unsat" or a1=="unsat" or a2=="unsat":
        rows.append({"name":"full_original_concrete_characteristic","status":"unsat_by_necessary_subsystem","basis":[x["name"] for x in rows if x["name"].startswith("last_upper_middle") and x["status"]=="unsat"],"scope":"Original exact outer characteristic with recorded key states; includes the local necessary conditions."})
    else:
        q("full_original_concrete_characteristic","recorded_ks","full",full=True)
    # Boundary-only is a different, broader event; no fixed internal paths.
    q("endpoint_only_distinguisher","entry","endpoints",full=True)
    result={"task":"D-03-A-COPT-NEW","base_method":"D-03-A d03a_original18.py","source":{"repo":"Splight_BD_search (COPT) local new run","results_dir":"Splight_H_RK_COPT/results/8-2-8_636 (created 2026-12-20 22:55:07)","case":"8-2-8_636","frozen":"source_frozen/copt_new_8-2-8.json"},"rounds":18,"round_constants":"0..17","master_differences":{"upper":up["master_key_diff"],"lower":lo["master_key_diff"]},"no_22_round_constraints":True,"modes":{"entry":"only core master XOR differences","outer_rk":"entry plus both upper/lower outer RK differences","recorded_ks":"outer_rk plus recorded upper KS0..8 and lower KS0..18 differences on both parallel edges"},"queries":rows,"warning":"UNSAT fixed characteristic does not exclude other trails with same endpoints. SAT is existence only. Original truncated activity is checked separately; it is not assumed to be the exact middle trail."}
    a.out.write_text(json.dumps(result,indent=2)+"\n");a.out.with_suffix(".partial.json").unlink(missing_ok=True)
if __name__=="__main__": main()
