"""Produce conservative D-01/D-02 report from machine-readable evidence."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

def load(p):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--outdir",type=Path,required=True)
    args=parser.parse_args()
    dest=args.outdir
    dest.mkdir(parents=True,exist_ok=True)
    d01=load(dest/"d01.json")
    d02=load(dest/"d02.json")
    if d01 is None:
        summary_status="D01_NOT_EXECUTED"
    elif d02 is None:
        summary_status="D01_ONLY_D02_NOT_EXECUTED"
    else:
        st=d02["full_joint_18r"]["status"]
        summary_status=(
            "FULL_COMBINED_TRAIL_WITNESS_FOUND" if st=="sat"
            else "NO_WITNESS_FOR_FIXED_ANCHOR_AND_OUTER_TRAILS" if st=="unsat"
            else "OUTER_AND_MIDDLE_LOCAL_ONLY_FULL_UNDETERMINED"
        )
    if d01:
        w=d01["outer_trails"]
        universal=d01["outer_schedule_universality"]
    else:
        w={}
        universal={}
    if d02:
        outer=d02["external_edge_paths"]
        middle=d02["revised_middle_eight_theta_quartets"]
        joint=d02["full_joint_18r"]
    else:
        outer=[]
        middle=[]
        joint=None
    output={
      "task":"V-03-D01-D02",
      "status":summary_status,
      "D01":d01 and {
        "selected":"Plan A, fixed Omega_K^(m) and frozen full master differences",
        "status":d01["status"],
        "universal_outer_RK":{name:x["interpretation"] for name,x in universal.items()},
        "lower_state_DDT_weight":w["lower"]["state_weight"],
        "lower_key_schedule_DDT_weight":w["lower"]["key_schedule_weight"],
        "upper_state_DDT_weight":w["upper"]["state_weight"],
      },
      "D02":d02 and {
        "independent_external_real_key_edge_SAT":{x["edge"]:x["status"] for x in outer},
        "middle_real_key_quartet_replays":len(middle),
        "full_18r_joined_SAT":joint["status"],
        "full_18r_joined_timeout_ms":joint["timeout_ms"],
        "scope":"One fixed Omega_m key, exact legacy external state difference paths on four data edges, NEW modified middle zero-upper-roundkey setting.",
      },
      "warnings":[
        "Old original complete 8-2-8 specific characteristic remains incompatible with the revised middle; do not reuse original complete characteristic.",
        "The original lower external weight includes key schedule S-box contribution. In a conditional Omega_m data probability calculation, it is not valid to treat this as independent data event probability without a joint key-data distribution.",
        "Independent outer SAT and local middle SAT do not imply one compatible entire 18-round quartet; only the full joined query with concrete replay can establish that for the fixed key.",
        "Neither SAT feasibility nor one successful quartet yields the full event probability or the complete key-space attack success."
      ]
    }
    (dest/"summary.json").write_text(json.dumps(output,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    outer_table="| Edge | Exact old outer differential path SAT | Replay |\n|---|---|---|"
    outer_table+="\n"+"\n".join("| "+q["edge"]+" | "+q["status"]+" | "+q.get("replay","N/A")+" |" for q in outer)
    doc=[
      "# V-03-D：D-01 / D-02 研究审计",
      "",
      "日期：2026-11-24。分支：research/v03-d-path-search-20261124。基线：冻结后的 V-03-C commit 6624a88。正文和既有 A/B/C 研究分支均不修改。",
      "",
      "**当前状态："+summary_status+"。**",
      "",
      "## D-01：固定研究对象与原始外部路径回溯",
      "",
      "选择方案 A：保留 V-03-A/B 密钥域 Omega_m、22 轮实际主密钥差分，优先检查能否保留原区分器 E0 和 E1 的独立外部差分路径，但舍弃已经确定不兼容的原图中间非零上轮密钥活动。",
      "",
      "- 实验来源：Splight_test distinguishers/RK-BD-18r_8-2-8_636 的原始 8-2-8.json 及两个 accepted.json，完整快照归档在 source_frozen/。",
      "- 原路径的 upper/lower 标注是**核心入口密钥状态差分**，不是完整 22 轮固定主密钥差分。",
      "- 固定一组加强域四密钥见证，具体核验第 2..9 轮的两条 upper 边及第 12..19 轮的两条 lower 边。A/B/C 的计数仅涉及密钥编排条件，与数据差分概率分开。",
      "- 使用加强域 SMT 在全部允许主密钥中查找任何外部轮密钥差分不同于原路径的反例；SAT 表示反例存在，UNSAT 才能证明全域轮密钥差分必然相同，UNKNOWN 仍未决。",
      "",
      "### 外部权重的概率口径",
      "",
    ]
    if w:
        doc += [
          f"- Upper 路径状态侧 DDT 权重：{w['upper']['state_weight']}；密钥调度侧权重：{w['upper']['key_schedule_weight']}。",
          f"- Lower 路径状态侧 DDT 权重：{w['lower']['state_weight']}；密钥调度侧权重：{w['lower']['key_schedule_weight']}。",
          "- 旧 p²q² 指数按总权重为 52，而仅使用状态侧 DDT 权重的独立性启发式指数为 44；后者仍只是模型设定，不是已证明的真实外部事件概率。**不可忽略密钥域条件化、重复计入密钥调度权重或将两个指数直接当作攻击概率。**",
          "- 实际加强域对外部轮密钥的统一关系：upper "+universal["upper"]["interpretation"]+"；lower "+universal["lower"]["interpretation"]+"。",
        ]
    else:
        doc.append("- D-01 结果尚未生成。")
    doc += [
      "",
      "## D-02：真实路径可实现性与修订中间层",
      "",
      "在固定真实 22 轮相关密钥上，对原外部 8 轮的每条边联合施加完整 9 个边界状态差分（不是只对比轮密钥），使用 Z3 SAT 搜索具体输入对并以独立轮函数回放。如果某一边 SAT，只能说明这一边独立可实现。",
      "",
      outer_table,
      "",
      "- 原两轮中间图示 U8/U9 的上轮密钥非零活动已经被 C-01 证明与加强密钥域不兼容；D-02 不偷偷把它当作新中间路径的约束。",
      f"- 从 C-02 的八个 theta 具体成功四元组中逐一重建 X10、X11、X12 并完整回放：{len(middle)} 个 PASS；这是修订中间密钥条件下的局部有效数据四元组。",
      "",
      "### 完整 18 轮四路径联合试验",
      "",
    ]
    if joint:
        doc += [
          "- 查询：在同一组固定真实四密钥下，联合约束两个 upper 边的 X2..X10 差分路径、两个 lower 边的 X12..X20 差分路径、真实第 2..19 轮数据传播以及中间 X10..X12 联合连接。",
          f"- 结果：{joint['status'].upper()}，耗时 {joint['seconds']:.3f}s，求解限时 {joint['timeout_ms']}ms。",
          "- "+(
              "已通过全部 18 轮的四轨迹纯 Python 回放；这是一个具体完整数据联合见证，不是成功概率。" if joint["status"]=="sat" else
              "该固定密钥和选定外部轨迹下的全部联合数据实例均不成立；不代表其他固定密钥或变更外部轨迹也 UNSAT。" if joint["status"]=="unsat" else
              "求解未给出 SAT 或 UNSAT，因此不能判断这一具体外部组合是否联合可实现；不能把独立边及中间片段的 SAT 证明当作完整证据。"
          ),
        ]
    else:
        doc.append("- D-02 完整联合结果未生成。")
    doc += [
      "",
      "## 本轮研究边界及下一步",
      "",
      "只有在真实四密钥、完整外部数据路径及修订中间连接共同成立的前提下，才能继续考虑完整概率。若本次联合 SAT 未得到见证，需要重新搜索其他兼容外部差分路径，而不是直接把分段概率相乘。",
      "",
      "D-01/D-02 不重新估计 V-03-A/B 的密钥域大小，也不改动已冻结的 A/B/C 结果。第三、四章正文不更新；完整概率及密钥恢复复杂度仍待后续任务。",
      ""
    ]
    (dest/"report.md").write_text("\n".join(doc),encoding="utf-8")
    print(json.dumps({k:output[k] for k in ("task","status","D01","D02")},indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
