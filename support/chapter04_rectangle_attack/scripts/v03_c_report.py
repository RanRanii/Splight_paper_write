"""V-03-C05: synthesize qualified evidence from C01-C04."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--outdir",type=Path,required=True)
    args=p.parse_args()
    folder=args.outdir
    folder.mkdir(parents=True,exist_ok=True)
    stages={name:read(folder/(name+".json")) for name in ("c01","c02","c03","c04")}
    available=[name for name,x in stages.items() if x]
    ab=read(ROOT/"artifacts/rk/v03_ab_approx_20261123/run-45212734165/result.json")
    if not ab or ab.get("status")!="COMPLETE_APPROXIMATE":
        raise RuntimeError("Frozen V-03-A/B result is missing")
    c1,c2,c3,c4=(stages[x] for x in ("c01","c02","c03","c04"))
    conflict=bool(c1 and c1.get("old_characteristic_with_strengthened_domain")=="UNSAT")
    exact_local=bool(c2 and c2.get("status")=="PASS_CONDITIONAL_LOCAL_PROBABILITY")
    outer_sample=bool(c3 and c3.get("status","").startswith("FINITE_SAMPLE"))
    local_sat=bool(c4 and c4["local_two_round_fourpath"]["status"]=="sat")
    full_status=c4["full_18_round_boundary_quartet"]["status"] if c4 else "not_run"
    status="BLOCKED_OLD_CHARACTERISTIC_INCOMPATIBLE" if conflict else "INCOMPLETE_C01_NOT_PROVED"
    result={
        "task":"V-03-C05",
        "status":status,
        "available_artifacts":available,
        "baseline_AB":{
            "source_run":"45212734165",
            "middle_key_domain_log2_estimate":ab["summary"]["domain_counts"]["with_middle"]["log2"],
            "rbar_middle_pac":ab["summary"]["rbar_middle"],
            "theta_weights_pac":ab["summary"]["theta_weights_middle"]
        },
        "claims":{
            "legacy_characteristic_and_strong_key_domain":{
                "status":"UNSAT" if conflict else "UNDETERMINED",
                "reason":"Legacy upper middle round-key activity is nonzero at rounds 8,9, but strong key domain enforces zero after shifting to full 10,11."
            },
            "fixed_key_local_r_theta":{
                "status":"VERIFIED_UNIFORM_LOCAL_MODEL" if exact_local else "UNDETERMINED",
                "scope":"Corrected 2-round local model at full rounds 10,11; actual scheduled keys and independent uniform local data."
            },
            "external_conditioned_data_distribution":{
                "status":"E0_ONLY_FINITE_SAMPLE" if outer_sample else "UNDETERMINED",
                "scope":"No complete E1 or full four-path condition."
            },
            "local_two_round_sat":{"status":"SAT_PASS" if local_sat else "UNDETERMINED"},
            "global_18_round_endpoint_quartet":{
                "status":full_status,
                "scope":"One fixed real master key; endpoints only; no legacy internal characteristic."
            },
            "original_full_boomerang_probability_equals_1167_over_2_pow_66":{
                "status":"NOT_JUSTIFIED",
                "reason":"Existing old trail is incompatible with constrained middle schedule; replacement characteristic and probability composition not proven."
            }
        },
        "remaining":"New complete compatible differential trails, real external-path weights, full data distribution conditional on all four paths, probability composition, key coverage and cost.",
        "warning":"Uniform-in-strong-domain success is not uniform-in-all-128-bit-keys success."
    }
    (folder/"c05_result.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

    total=sum(x["outer_samples"] for x in c3["records"]) if c3 else None
    hits=sum(x["outer_hits"] for x in c3["records"]) if c3 else None
    returns=sum(x["conditioned_local_return_hits"] for x in c3["records"]) if c3 else None
    table=["| theta | Exact local probability | MC successes/trials |","|---|---:|---:|"]
    if c2:
        for item in c2["exact_probability_table"]:
            mc=item["mc"]
            table.append(f"| {item['theta']} | {item['exact_local_fraction']} | {mc['successes']}/{mc['samples']} |")
    else:
        table.append("| pending | pending | pending |")
    report=[
        "# V-03-C：完整四路径概率核验阶段报告",
        "",
        "研究日期：2026-11-24。分支：research/v03-c-probability-20261124。父提交：b718474。论文正文不变。",
        "",
        "**总状态："+status+"。**",
        "",
        "## C-01：原 18 轮区分器与加强密钥域",
        "",
        "原图的中间上轮密钥活动在局部 8 轮位置 [1] 和局部 9 轮位置 [0] 均为非零；完整轮号为 10 和 11。加强密钥域强制这两轮的上轮密钥差分全部为零。",
        "",
        "- 结论："+("四条附加非零条件经 Z3 逐项证明 UNSAT。" if conflict else "尚未获得确定性 UNSAT 证据。"),
        "- 这仅排除原图具体中间密钥活动与加强域的联合，不排除新差分路径；不推翻 A/B 的独立密钥域计数。",
        "- 原绘图的主密钥差分标注属于原核心入口记录，不能误用为 22 轮冻结主密钥差分。",
        "",
        "## C-02：真实相关密钥的两轮局部概率",
        "",
        "- 状态："+("PASS" if exact_local else "UNDETERMINED")+"。全局轮号第 10、11 轮，使用真实四主密钥调度。",
        "- 精确直接 16-bit 分组枚举、独立四项计数式及两轮具体加解密返回实验。",
        "",
        *table,
        "",
        "- 八个 theta 的等权 1/8 仅是 A/B PAC 近似计数得到的点估计，不是严格均匀性证明；局部等权概率为 1167/16384。",
        "",
        "## C-03：外部条件下的中间分布",
        "",
        "- 状态："+("有限样本诊断已执行" if outer_sample else "未完成")+"。",
        f"- 上外部单边输入数：{total if total is not None else 'N/A'}；E0 命中数：{hits if hits is not None else 'N/A'}；这些命中的局部返回数：{returns if returns is not None else 'N/A'}。",
        "- 只条件化单个 upper E0 边，未施加整个 E1 或完整四路径联合事件，故不能作为 P(M|E0,E1,theta) 的估计。",
        "",
        "## C-04：固定真实密钥的四路径约束",
        "",
        "- 两轮模型："+("SAT 且具体回放通过。" if local_sat else "未决或失败。"),
        "- 18 轮边界四路径："+full_status+"。",
        "- 18 轮查询不施加已经冲突的旧图内部密钥活动；即便 SAT，也不能验证原 8-2-8 characteristic。",
        "",
        "## C-05：概率结论",
        "",
        "精确概率分解必须明确同一联合条件下的 E 和 M：",
        "",
        "$$",
        "P_B=\\sum_{\\theta}\\pi_m(\\theta)\\Pr(E\\mid\\Omega_m,\\theta)\\Pr(M\\mid E,\\Omega_m,\\theta).",
        "$$",
        "",
        "原组合 2^-52 × 1167/16384 = 1167/2^66 目前只能作为新的中间模型下的**条件性启发式数值**，不能报告为原始 18 轮图示区分器的已证明概率。旧图内层活动与强制零差分直接冲突，必须先寻找与修订密钥条件一致的完整差分路径，重新核对外部 DDT 权重、密钥编排权重、轮常数与条件数据分布。",
        "",
        "进一步需要处理全空间密钥覆盖、联合投影计数及密钥恢复成本，属于其他独立研究任务。",
        ""
    ]
    (folder/"final_report.md").write_text("\n".join(report),encoding="utf-8")
    print(json.dumps({"status":status,"artifacts":available,"conflict":conflict,"local":exact_local,"outer_diagnostic":outer_sample,"full":full_status},indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
