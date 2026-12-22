# Artifact 总目录（两侧）

说明：本文件只登记 artifact 的位置、类型与用途，不做数值判定；数值对照见各 `traceability_*.md`。路径别名见 [README.md](README.md)。

## 1. 本地工作区（WS）

### 1.1 `decisions/` —— 规范与决策

| 文件 | 类型 | 用途 | 主要对应章节 |
|---|---|---|---|
| `decisions/search_model_specification.md` | 模型规范（冻结版） | §2 符号、§3 截断 MILP、§4 具体差分实例化与验证、§5 搜索伪算法与 no-good | 3.1 |
| `decisions/terminology_and_scope.md` | 术语/符号规范 | Splight 符号、状态与四标签、差分与密钥关系、密钥编排符号、表达边界 | 2、3.1、4、弱密钥章 |
| `decisions/boomerang_probability_support.md` | 理论推导 | §4 SK 四轮 Markov 模型；§5 RK 两轮条件概率（含 5.1 轮密钥条件、5.5 密钥平均、5.6 实验解释范围）；§6 与外部权重衔接 | 3.2、弱密钥章 |
| `decisions/key_recovery_notation_and_generic_strategy.md` | 符号/策略备忘 | 四标签、两组密钥差分、扩展轮符号、通用密钥恢复策略 | 2.2、4、1 |

### 1.2 `other_docs/` —— 第四章推导主稿与文献

| 文件 | 类型 | 用途 |
|---|---|---|
| `other_docs/Splight_SK10_Basic_Rectangle_Key_Recovery.md` | 推导稿（2026-10-27） | SK 14 轮基础流程：掩码、25 位置、桥接、计数、恢复、成本（§15–19） |
| `other_docs/Splight_SK10_Key_Bridging_Derivation.md` | 代数推导 | 非线性密钥桥接关系 Q13[3]、Q13[7] 与 96 比特名义编码 |
| `other_docs/Splight_SK10_Complexity_Optimization_Candidates.md` | 优化候选稿 | SK 复杂度优化候选（非最终方案） |
| `other_docs/Splight_SK10_Optimization_Test_Report.md` | 局部测试记录 | SK 优化补充的局部测试（非完整攻击实验） |
| `other_docs/Splight_RK18_Basic_Rectangle_Key_Recovery.md` | 推导稿（2026-10-23 修订） | RK 22 轮基础流程：Ω_K、19 位置、D=s2^60、μ=s^2、75.83%、阶段成本 |
| `other_docs/Splight_RK18_Rectangle_Optimization.md` | 优化推导 | 密文侧预先猜测、64 比特签名、128 比特连接键、计数等价 |
| `other_docs/Splight_RK_Rectangle_Extension_Roadmap.md` | 研究路线 | 后续扩展路线（不作当前正文结论） |
| `other_docs/2024-1197.pdf` 等 4 篇 PDF | 文献 | 2024-1197(Yang 2024)、ESF 2026、HALFLOOP 2026、LILLIPUT 2026 |

### 1.3 `audit/` —— 只读核验与基线盘点

| 文件 | 用途 |
|---|---|
| `audit/phase1_source_inventory.md` | 2026-10-21 阶段一原始证据只读盘点（第 3 章注释引用的验证边界） |
| `audit/sk10_execution_checks.py` | SK 端点/局部执行核验（局部方程、恢复映射与计数检查，非完整攻击） |
| `audit/rk18_extension_checks.py` | RK18 扩展方程局部核验与排名近似复算 |
| `audit/sk10_optimization_checks.py` | SK 优化候选的只读确定性局部检查 |

### 1.4 `support/chapter04_rectangle_attack/` —— 第四章理论支撑包（2026-11-23）

| 路径 | 类型 | 用途 |
|---|---|---|
| `README.md` | 包说明 | 交付清单、已完成/未完成、结论边界 |
| `assumptions_and_parameters.md` | 参数表 | 已选定概率输入（SK 2^-53.27、RK 2^-55.84）、条件 A-01..A-09、轮号与结构参数 |
| `complexity_summary.md` | 复杂度复算 | 新概率下的完整结构、信号期望、主导项、成功率复算 |
| `sk_derivation.md` | 命题 SK-01..SK-12 | SK 密钥依赖、检查、桥接、覆盖、计数、恢复、成本、排名 |
| `rk_derivation.md` | 命题 RK-01..RK-14 | RK Ω_K、19 位置、候选、原像、签名、计数等价、成本、缺口 |
| `validation_plan.md` | 验证计划 | 已运行核验范围、旧脚本覆盖差异、后续验收条件 |
| `v01_conditions.md` | V-01 | 轮号/常数/概率条件核对；SK 全零中段唯一密钥 |
| `v02_key_domain.md` | V-02 | RK 联合密钥域非空见证（四密钥 SAT + 回放） |
| `v03_key_domain_counting.md` | V-03（修正版） | 固定差分下域关系、支持集、可回放计数界、旧证据纠正 |
| `scripts/` | 脚本（21 个） | `recompute_parameters.py`、`run_local_checks.py`、`verify_v01_sk_zero_middle.py`、`verify_v02_key_domain.py`、`certify_v02/v03_artifacts.py`、`v03_*.py` 等 |
| `artifacts/numerical/` | 数值复算 | `parameters.json`、`parameters.csv`、`summary.md` |
| `artifacts/sk/` | SK 证据 | `clustering_source.json`、`local_checks_20261122/`、`v01_20261122/` |
| `artifacts/rk/` | RK 证据 | `eta_support.json`、`local_checks_20261122/`、`v02_20261122/`（SMT2 + result）、`v03_20261123/`、`v03_corrected_20261123/`（theta_*、relation、regression、source_initial） |
| `artifacts/input_manifest.json`、`v01_v02_integrity.json`、`v03_integrity.json` | 清单/完整性 | 输入与产物哈希 |

### 1.5 `draft/` 其他支撑

| 路径 | 类型 | 用途 |
|---|---|---|
| `draft/figures/README.md` | 插图清单 | 第 3 章 2 图 + 第 4 章 2 图的核对、差异与待办 |
| `draft/figures/ch03_sk_10r_3_4_3.pdf`、`ch03_rk_18r_8_2_8.pdf`、`ch04_sk_14r_2_10_2.pdf`、`ch04_rk_22r_2_18_2.pdf` | PDF 图 | 正文 4 张插图 |
| `draft/theory/boomerang_probability_derivation.md` | 空/无正文 | 第 3 章注释标“当前无推导正文”，实际推导在 `decisions/boomerang_probability_support.md` |
| `draft/planning/paper_structure.md`、`paper_structure_draft.md`、`paper_structure_migration_index.md`、`chapter04_draft_notes.md` | 规划/修订记录 | 结构依据；第 4 章编写说明与 2026-11-22 概率采用决定 |
| `draft/literature/references.bib` | 书目（32 条） | 正文引用键 |
| `draft/literature/papers/`（13 篇 PDF）、`notes/`（3 份）、`copy_manifest.json` | 文献 | 已复制 PDF 与简读/检索记录 |
| `draft/chapters/reference_inventory.md` | 文献清单 | 32 条候选及 PDF 定位状态（非正文） |

### 1.6 其他

| 路径 | 说明 |
|---|---|
| `iie-word/draft_latex/sections/*.tex` | 期刊 LaTeX 源；`00_abstract.md` 与 `05_conclusion.md` 的迁移来源（2026-12-20） |
| `iie-word/draft_latex/figures/` | 与 `draft/figures/` 同名的 4 张图副本 |
| `review/nature-reviewer_review_2026-12-20/` | 外部模拟审稿意见（不是正文断言来源） |

## 2. 本地兄弟目录

| 别名 / 目录 | 内容 | 与正文关系 |
|---|---|---|
| `BDLOCAL/`（= `Splight_BD_search`，`Splight_B_Search` 工作副本） | `Splight_H_COPT/results/`：`1-1-1_424`、`2-3-2_636`、`3-4-3_636`、`7-3-4_636`；`probability_results/`：`1-1-1_424`、`2-3-2_636`；`Splight_H_RK_COPT/results/`：`1-1-1_636`、`2-3-2_636`、`4-4-4_636`、`7-4-3_636`、`8-1-7_636`、`8-2-6_636`、`9-2-7_636` | 第 3 章 COPT 实际可查结果；**没有 8-2-8_636 / 7-2-9_636 的解压目录**（在 `results.zip`） |
| `TOSC/`（= `Splight_ToSC_submission_20261104/submission`） | `tex/splight_tosc.tex`（752 行）与 PDF；`artifact/` 11 个文件；`review/round1.md`、`round2.md`；`AUTHOR_TODO.md`；`README.md`；`corpus/STYLE.md` | 弱密钥章主来源；tex 归一化换行后与 GH `Splight_optimize/tex/splight_tosc.tex` 逐行一致 |
| `Splight算法绘图/` | `Splight_BD/`、`Splight_FIG_tex/`、`Splight_implement_py/` | 绘图项目根；`draft/figures/README.md` 记录其为图的直接来源 |
| `Splight_Sbox_Research/`（非 git） | `research/2026-11-25_P1_P2/{code,results,README.md}` | S 盒/复合非线性函数研究；当前正文未直接引用 |
| `Splight密钥差分分析/`、`Splight密钥调度算法研究/` | keydiff 代码/结果与密钥调度研究文档 | 背景支撑；当前正文未直接引用 |

## 3. GitHub 克隆（GH）

### 3.1 `Splight_B_Search`（最新可执行搜索，权威）

| 路径 | 内容 |
|---|---|
| `Splight_H_COPT/` | SK 搜索：`boom.py`、`boom_full.py`、`truncboom.py`、`truncdiff.py`、`diff.py`、`solver_backend.py`、`tools/exact_verify.py`、`probability/`、`tests/`、`README.md`、`README_EXACT.md`、`COPT_MIGRATION.md` 等（**仓库内无 results/**） |
| `Splight_H_RK_COPT/` | RK 搜索：`rkboom.py`、`rkboom_full.py`、`rktruncboom.py`、`rktruncdiff.py`、`rkdiff.py`、`keydiff.py`、`copt_solver.py`、`tools/{rk_exact_verify.py,rk_bm_exact_verify.py,rkdiff_cli.py,probtest_from_results.py}`、`probability/`、`RK_LADDER_DESIGN_NOTE.md`、`results.zip`（约 95 个 case：含 `8-2-8_636`、`7-2-9_636` 等；不含 `rk-bd_verify`） |
| `Splight_implement/` | 参考实现：`implement_py/enc.py`、`dec.py`、`probability_tests/probability_test.py`、`key_schedule_observer/`；`implement_c/enc.cpp`、`dec.cpp`；`configs/*.yaml`；`概率测试说明.md` |
| `Splight_H与Splight_H_RK项目解读.md` | 两套搜索工程的对比解读（含结果读取顺序、状态字段语义） |

### 3.2 `Extension_for_Splight`

| 路径 | 内容 |
|---|---|
| `Theoretical_Boomerang_Connectivity_Probability/Case_Studies/SK/3-4-3_636/` | `README.md`（r_A=45518455/2^36、50150/80000000）、`SK343_Em_Markov_Derivation.md`、`SK343_Fixed_Endpoint_Trail_Clustering_Results.md`、`code/splight_em343_markov.py`、`results/{markov_summary.json,optimization_summary.json}` |
| `Theoretical_Boomerang_Connectivity_Probability/Case_Studies/RK/8-2-8_636/` | `README.md`（rbar=1145/16384、268/4096、Wilson 区间）、`RK828_Em_Differential_Derivation.md`、`RK828_Em_Theory_vs_Experiment_Comparison.md`、`RK828_Fixed_Endpoint_Trail_Clustering_Results.md`、`code/*.py`、`results/{em_probability_summary.json,optimization_summary.json}` |
| `Theoretical_Boomerang_Connectivity_Probability/` 根 | 4 份总论：`Splight_SK343_ZeroMismatch_Markov_Em_Probability.md`、`Splight_RK828_2Round_Em_Differential_Probability.md`、`Splight_RK828_Em_Theory_vs_Experiment_Comparison.md`、`Splight_Composite_FBCT_and_4Round_Em_Probability.md` |
| 根目录 4 份文档 | `Splight_SK10_Basic_Rectangle_Key_Recovery.md`、`Splight_RK18_Basic_Rectangle_Key_Recovery.md`、`Splight_RK18_Independent_Key_Space_Analysis.md`、`Splight_RK22_External_Key_Schedule_Conditions_Derivation.md` |
| `rectangle_key_recovery_optimization/` | 15 份推导/审计文档（RK18_*、RK20_1_18_1_*、RK22_Three_Link_*、SK10_* 等）+ 3 个探测脚本（`sk10_cost_ratio_audit.py`、`sk10_joint_key_projection_probe.py`、`sk10_preguess_filter_probe.py`） |
| `scripts/` | `splight_em343_markov.py`、`splight_rk828_em_two_round_sum.py`、`rk18_projection_count.cpp`、`rk20_1_18_1_projection_count.cpp`、`rk22_fixed_diff_exact_keyspace.py`、`rk22_joint_ciphertext_projection_count.cpp`、`verify_rk18_four_track_ks.py` |

### 3.3 `Splight_optimize`（= TOSC 的 GitHub 镜像）

| 路径 | 内容 |
|---|---|
| `tex/splight_tosc.tex`、`tex/splight_tosc.pdf` | ToSC 投稿源（与 TOSC 同内容，字节差异仅换行/编码） |
| `artifact/` | `kw_check.py`、`mid_switch.py`、`compose_check.py`、`check_829.py`、`mid_829.py`、`lower_829_fixed.py`、`ng_image_fast.py`、`ng_scan.py`、`filter_check.py`、`reference.py`、`FINDINGS.md` |
| `review/round1.md`、`round2.md`；`AUTHOR_TODO.md`；`README.md` | 两轮外审与开放项 |

### 3.4 `Splight_test`

| 路径 | 内容 |
|---|---|
| `distinguishers/SK-BD-10r_3-4-3_636/` | SK 10 轮区分器结果快照（`3-4-3_636.json`、`exact_summary.json`、`truncated_0001/`、`probability_summary.json`、`probability_tests.*` 等） |
| `distinguishers/RK-BD-18r_8-2-8_636/` | RK 18 轮区分器结果快照（`8-2-8_636-probtest/`、`exact_summary.json`、`truncated_0001/` 等；与旧 Gurobi 路径同） |
| `experiments/sk_endpoint_extension/`、`endpoint_extension/` | 端点粗粒度扩展（2 轮扩展规则、推导审计） |
| `experiments/sk_quartet_verify/`、`rk_quartet_verify/` | SK/RK 四条真实轨迹 SAT 核验 |
| `experiments/sk10_key_recovery_audit/` | SK 14 轮联合模型审计（当前 TIMEOUT） |
| `experiments/sk_em_fixed_trail_clustering/`、`rk_em_fixed_trail_clustering/` | 固定 Em 边界的外部段聚类与概率验证（Stage 2 COMPLETE，不含完整联合验证） |
| `experiments/rk18_round_filter_validation/` | RK-18 19 个端点检查位置核验（顺序 21,20,0,1） |
| `experiments/rk22_key_schedule_feasibility/` | RK-22 四相关主密钥联合可实现性（A/B/C 层 SAT） |

### 3.5 `Splight_figure_generate`

| 路径 | 内容 |
|---|---|
| `Splight_BD/SK-BD_3-4-3_636/`、`RK-BD_8-2-8_636/` | 区分器结果快照（`exact_summary.json`、`truncated_0001/`、`bmd.tex`、`*_distinguisher.md`、`upper/lower_diff_trail.*`；RK 无 `probability_tests`） |
| `Splight_FIG_tex/` | 自包含 TikZ 绘图包：`generate_all.py`、`generators/`、`output/Splight_round.pdf`、`output/Splight_KS.pdf`、`test_splight/` 等 |
| `Splight_implement_py/` | `enc.py`、`dec.py`、概率测试、`key_schedule_observer/` |

### 3.6 `paper-splight` 与其余仓库

| 仓库 / 路径 | 内容与关系 |
|---|---|
| `paper-splight/draft/results_data/` | `sk_search_table.md`、`rk_search_table.md`、`result_source_map.md`、`sk_chapter_claim_map.md`、`rk_chapter_claim_map.md`、`quartet_verification_table.md`、`extraction_notes.md`（基于 G-stage baseline v1 的派生表，指向旧 Gurobi 路径） |
| `paper-splight/evidence_freeze/{manifest,verified_claims,pending_items}.md`；`profile_freeze/SPLIGHT_PROFILE_FREEZE_v1.md`；`PAPER_STATUS.md`；`Splight_SK_RK_repository_digest.md` | 冻结证据、算法 profile 冻结、写作状态 |
| `Splight_Sbox_Research`（本地 branch `sbox-research`，工作树当前 main） | sbox-research 分支：`RESEARCH_PLAN.md`、`research/2026-11-25_P1_P2/`、`P2_EXT_A_B/`、`P2_EXT_C/`（FBCT/DDT 等 S 盒研究）；当前正文未直接引用 |
| `Research_for_me_BD-KeyRecovey`（main + 5 分支） | `docs/RK_A_*`（密钥恢复理论母稿、审计）、`code/`；RK 密钥恢复扩展背景 |
| `Research_for_me_splight` | `docs/idea_report.md`、`user_requirements.md`、`literature_search_log.md`、`distinguisher_search_mechanism.md`（前期研究） |
| `Software_lightcipher` | 空（`boom_eval_recovered` 为 gitlink，无内容）；不相关 |
| **不作参考**：`Splight_H`、`Splight_H_RK`、`Splight_research_package` | Gurobi 旧版 / 归档整合包；仅作历史对照，不入正文依据 |

## 4. 旧 Gurobi 工作区（OLD）

| 路径 | 说明 |
|---|---|
| `OLD/Splight-H/results/<case>/` | 第 3 章 SK 4 个表项及基线结果（含 `2-6-2_636`、`3-4-3_636`、`3-5-2_636`、`4-3-3_636`，及 `3-4-3_636/truncated_0001/{upper,lower}/accepted.json`、`probability_summary.json` 等） |
| `OLD/Splight-H-RK/results/<case>/` | 第 3 章 RK 表项：`8-2-8_636`、`7-2-9_636`（含 `.json/<name>.json`、`exact_summary.json`、`truncated_0001/`） |
| `OLD/Splight-H-RK/rk-bd_verify/{2-2-2_636,8-2-8_636}/{em,full}/summary.json` | 四执行验证：`8-2-8 em=SAT/PASS`、`full=TIMEOUT/unknown`；`2-2-2 em/full=SAT/PASS` |
| `OLD/paper_write/` | 旧论文工作区（图源与旧草稿） |

> 备注：第 3 章 HTML 注释中写的 `E:/Codex_project/Feistel-Boomerang自动化搜索/Test/Splight-H/...` 与 `Splight-H-RK/...` 即指本节的 OLD 目录（本机仍存在）。按 2026-12-20 约定，`Splight_H` / `Splight_H_RK` 仓库不作为参考，但 OLD 中的原始结果文件是当前正文若干数值的实际出处。
