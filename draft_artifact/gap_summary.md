# 缺口、冲突与版本差异汇总

生成日期：2026-12-20。优先级：**P0** = 投稿前必须由作者定夺 / 会改变正文数值或结论；**P1** = 应在本轮修订中处理；**P2** = 记录、排版或可选改进。

## 1. 全章对照统计（按各 `traceability_*.md` 末尾结论）

| 章节 | 断言单元数 | ✅ 完全对应 | ⚠️ 部分对应 | ❌ 无支撑 | 🕒 未决 |
|---|---:|---:|---:|---:|---:|
| 摘要 `00_abstract.md` | 8 | 7 | 1 | 0 | 0 |
| 第 1 章 `01_introduction.md` | 11 | 5 | 5 | 0 | 1 |
| 第 2 章 `02_preliminaries.md` | 6 | 4 | 2 | 0 | 0 |
| 第 3 章 `03_boomerang_search.md` | 34 | 21 | 8 | 3 | 2 |
| 第 4 章 `04_rectangle_attack.md` | 18 | 12 | 5 | 0 | 1 |
| 第 5 章 `05_conclusion.md` | 7 | 5 | 1 | 0 | 1 |
| 弱密钥章 `optional_weak_key_boomerang_rectangle.md` | 28 | 12 | 8 | 0 | 8 |
| **合计** | **112** | **66** | **30** | **3** | **13** |

## 2. 缺口与冲突（按优先级）

### G-01【P0】COPT 版 RK `8-2-8_636` 与正文/旧 Gurobi 的接受路径不同

- **关联正文**：`03_boomerang_search.md` 3.2 RK 案例（S-25、S-26、S-27）、RK 插图（S-28）、`decisions/boomerang_probability_support.md` §5 的局部条件与实验解释（S-30、S-32）。
- **正文/旧版**（`OLD/Splight-H-RK/results/8-2-8_636`、`GH/Splight_test/distinguishers/RK-BD-18r_8-2-8_636`、`GH/Splight_figure_generate/Splight_BD/RK-BD_8-2-8_636` 一致）：
  - upper `characteristic.x_0=0000000000000200`（$\alpha$）、lower `x_0=0000000000000004`（offset 10）、$\delta=\mathtt{00A0000000000000}$；
  - `middle_part.s_1=0000000100001000`，共同活跃 $(9,7),(9,12)$；
  - 参数 `timelimit=300`、`global_timelimit=1200`、`probtest=false`、`exact_path_timeout_sec=1800`；`raw_truncated_candidates=10`。
- **COPT 版**（`GH/Splight_B_Search/Splight_H_RK_COPT/results.zip` → `8-2-8_636/`）：
  - upper `characteristic.x_0=0000000002000000`、lower `x_0=00000000000E0000`；upper/lower 权重仍 8/18、SAT/PASS；密钥编排权重仍在 offset 10 后的 index 1、5（全局轮 11、15）；
  - `middle_part.s_1=0001000010000000`，共同活跃位于索引 3、8；
  - 参数 `timelimit=1200`、`global_timelimit=null`、`probtest=true`、`exact_path_timeout_sec=null`；`raw_truncated_candidates=7`。
- **旁证**：`7-4-3_636` 在 COPT 本地与 OLD 也不同（OLD upper `x_0=0000000000000500`、`s_0=0000000000100000`；COPT `x_0=000000000C000000`、`s_0=0000000000000010`），说明 COPT 迁移后部分 case 选到了不同的最优接受路径；`7-2-9_636`、`8-2-6_636`、`3-4-3_636` 两版一致。
- **影响**：按作者“以 `Splight_B_Search` 为准”的要求，第 3 章 3.2 的 RK 端点／共同活跃位置／插图／$r_{\mathrm{RK}}$ 两轮边界分析目前对应的是旧 Gurobi 路径，而不是 COPT `results.zip` 的路径。若打包以 COPT 为唯一权威，则这些内容需重算或改引。
- **建议**：作者先定夺权威版本：(a) 若采用 COPT 新路径，重做 3.2 的 RK 路径描述、中间连接概率 $r_{\mathrm{RK}}(\theta)$ 的两轮边界、插图与相关局部验证；(b) 若保留正文旧路径，则在正文/数据可用性中明确 COPT `results.zip` 含替代最优解，并锁定引用来源为旧结果或重新以 COPT 固定端点复现同一路径。

### G-02【P1】第 3 章 SK 参数表 3 个配置只存在于旧 Gurobi 结果

- **关联正文**：表（单密钥 10 轮）中的 `(2,6,2)`、`(3,5,2)`、`(4,3,3)`（S-14）。
- **现状**：`BDLOCAL/Splight_H_COPT/results/` 仅有 `1-1-1_424`、`2-3-2_636`、`3-4-3_636`、`7-3-4_636`；`GH/Splight_B_Search` 无 `results/`；上述 3 个配置只在 `OLD/Splight-H/results/` 与派生表 `GH/paper-splight/draft/results_data/sk_search_table.md` 有记录。`(3,4,3)` 在 COPT 与 Gurobi 一致。
- **建议**：以 COPT 重跑这 3 个配置并纳入可复现结果，或在正文/附件明确标注这 3 行取自旧版 Gurobi 搜索；也可将这 3 个旧结果（含哈希）纳入归档，与 COPT 主结果分开引用。

### G-03【P0】第 4 章正文仍使用旧概率输入，与最新支撑包不同步

- **关联正文**：`04_rectangle_attack.md` 4.1（R-04、R-09）、4.2（R-16）。
- **正文旧值**：SK $P_B=2^{-58}$（由此 $\mu_{\mathrm{SK}}\approx D^22^{-124}$，$D=2^{62}\Rightarrow\mu\approx1$）；RK $P_B=2^{-56}$（由此 $P_R=2^{-120},S_N=256,D=s2^{60}$，$s=1$ 时 $75.83\%$）。
- **最新支撑包/作者决定**（`support/chapter04_rectangle_attack/assumptions_and_parameters.md` 2026-11-22、`complexity_summary.md`、`artifacts/numerical/summary.md`）：
  - SK：$\hat p=\hat q=5/2^{13}$、$r_A=45518455/2^{36}$ → 选定 $P_{B,\mathrm{SK}}=28\,449\,034\,375/2^{88}\approx2^{-53.27}$。保持 $D=2^{62}$（8192 结构）时 $\mu=26.495228$、$\mathbb E Q\approx2^{186}$；最少使 $\mu\ge1$ 的完整结构 $y=1592$、$D\approx2^{59.64}$、$\mu=1.000631$、$\mathbb E Q\approx2^{181.27}$。
  - RK：$\bar r_{\mathrm{RK}}=1145/16384$，$P_{B,\mathrm{RK}}=1145/2^{66}\approx2^{-55.84}$；$S_N=1145/4=286.25$；保持总查询 $2^{62}$ 时 $\mu=1.118164$、正态排名近似 $78.07\%$；最少整数结构 $y=253855814$、总查询 $\approx2^{61.92}$、$\mu\approx1$、排名近似 $76.34\%$。
- **状态说明**：`support/.../README.md` 明确“本轮不改第三、四章正文：第三章 SK 聚类尚待入稿，第四章旧概率派生算例尚待按本包更新”；`draft/planning/chapter04_draft_notes.md` 2026-11-22 条亦称“第四章正文及旧算例尚未重算”；`v03_key_domain_counting.md` 注“正文概率未作替换”。
- **影响**：同一篇论文中，摘要/第 3 章用启发式 $2^{-58.56}$/$2^{-55.84}$，第 4 章用 $2^{-58}$/$2^{-56}$，支撑包用 $2^{-53.27}$/$2^{-55.84}$，数值算例互不一致；审稿会直接质疑。
- **建议**：尽快由作者决定第 4 章采用哪一口径：若要采用新输入，则按 `support` 包更新 R-04、R-09、R-16 全部数值与相应公式常数，并同步摘要/引言/结论中引用第 4 章的数字；若要保留旧值，须说明旧值仅为历史占位并与新支撑包明确区分。

### G-04【P1】RK `8-2-8` 的 full-quartet 验证记录不在 COPT 仓库

- **关联正文**：S-29、C-02、第 4 章与弱密钥章引用。
- **现状**：`em=SAT/PASS`、`full=TIMEOUT/unknown` 只在 `OLD/Splight-H-RK/rk-bd_verify/8-2-8_636/{em,full}/summary.json`（以及 `GH/Splight_test/distinguishers/...`）；`GH/Splight_B_Search` 与 `results.zip` 均无 `rk-bd_verify` 目录或 `/summary.json`。
- **建议**：将 `rk-bd_verify` 的 summary/witness/terminal log 纳入统一 artifact 归档并记录来源路径与哈希；若以 COPT 路径重做区分器，还需对新路径重跑 EM-local / full 验证。

### G-05【P1】RK 中间模型的 $\eta_6$ 覆盖、$\theta$ 均匀假设与 V-03 修正

- **关联正文**：3.2 S-30、S-32；4.2 R-11、R-16；弱密钥章 W-05、W-10、W-24 相关概率输入。
- **现状**：
  - `support/chapter04_rectangle_attack/validation_plan.md` 指出原 RK 局部脚本对 $\eta_6$ 的取样集合与正文 $\{2,4,8,C\}$ 不同；旧脚本给出的历史排名概率为 $75.83\%$。
  - `support/chapter04_rectangle_attack/v03_key_domain_counting.md`（修正版）重新验证加强域支持集为 $\{0,1,2,3,8,9,A,B\}$，排除 16 值均匀前提；$1145/2^{66}$ 仍是原模型条件性参数，不是加强域已证实均值；加强域规模上界 $9\cdot2^{121}$。
  - `draft/figures/README.md` §3–4 记录插图 `ch03_rk_18r_8_2_8.pdf` 第 8、9 轮上轮密钥活动非零（`01000000`、`10000000`），与正文/§5.1 的 $\Delta RK_8=\Delta RK_9=0$ 不一致。
- **建议**：在正文中统一说明概率支撑使用的是原局部条件模型（均匀 $\theta$），明确 V-03 的加强域修正与适用范围；同时核对并修正插图活动数据或图注；这是评审易抓的“假设—图形—数值”一致性问题。

### G-06【P1】第 3 章三处正文自标“待补 / 占位”

- **关联正文**：S-10（权重 (6,3,6) 的选择依据与“2:1 贡献”说法的文献/公式/测试记录）、S-12（硬件/求解器/实现版本等运行环境）、S-23（缩减化实验概率分析）。
- **现状**：三者均无对应 artifact（`draft/planning`、`decisions`、`support` 中没有对应记录）；`Splight_test/experiments/*` 的聚类/核验记录可作相关材料，但正文明确其不等价于完整缩减化概率实验。
- **建议**：由作者补充（或改为有据可引的已有记录）；补齐后在 `draft_artifact` 登记 artifact 路径并更新状态。

### G-07【P2】第 1 章表 1 与文献定位

- **关联正文**：I-01、I-02、I-04、I-10。
- **现状**：表 1 中 [31]、[32] 为占位编号，`reference_inventory.md` 明确“最终数字序号未定”；CLAASP-MP、Bariant–Leurent 2023 无本地 PDF（仅在线查阅）；14 篇参考条目未定位本地 PDF。
- **建议**：整稿阶段按首次引用顺序重排编号；对需要在评审中核对的文献补充 PDF 或注明在线来源。

### G-08【P2】第 2 章算法结构图仍为占位

- **关联正文**：P-05。
- **现状**：`Splight_FIG_tex/output/` 已有 `Splight_round.pdf`、`Splight_KS.pdf` 候选图；正文只有图位。
- **建议**：作者确认候选图与当前符号/轮常数约定是否匹配后插入（注意正文用 $Xl_i$/$Xr_i$，旧图可能用 $X_{r,\mathrm L}$ 等旧符号）。

### G-09【P1】弱密钥章纳入正文后的状态与交叉引用同步

- **关联正文**：`optional_weak_key_boomerang_rectangle.md` 文件头注释（W-28）。
- **现状**：注释仍写“状态：待选择。完整章节候选，尚未纳入正式论文结构，章号与最终位置未定”；亦注明“本稿采用时需统一全文章号、表号和交叉引用”。
- **建议**：按作者决定改为“已纳入正文”，确定章号与图表编号；同步 `paper_structure.md`、目录/交叉引用及 `draft_artifact` 的链接。

### G-10【P1】弱密钥章核心计数与联合域等价性未认证

- **关联正文**：W-03、W-04、W-06、W-09、W-11、W-15、W-16、W-17、W-23..W-27。
- **现状**：源注释自述：`ng_image_fast.py` 的 `free_image` 为随机采样去重；`pack` 用 int64，四轨迹 128-bit 需核对无损编码；`build_core` 七参数与完整固定主密钥差分域/两平行边/中间条件的等价性未完成；19 轮四边联合域等价性未证明；19 轮弱密钥域规模不能沿用 $2^{114}$；`AUTHOR_TODO.md` 保留开放项。`Splight_optimize/artifact/FINDINGS.md` 的完整概率下界等措辞已被主稿收窄，正文已不沿用。
- **建议**：若要作为“可发表数值结论”，需补齐无损编码/穷举计数与等价性证明；否则维持当前条件性措辞，并在正文/附录显式标注这些“报告值、待认证”。

### G-11【P2】弱密钥主来源版本差异（仅字节/LF）

- **现状**：`TOSC/tex/splight_tosc.tex` 与 `GH/Splight_optimize/tex/splight_tosc.tex` 行数同为 752、`Compare-Object` 0 差异，但原始文件 SHA-256 不同（`2EC3173E…` vs `4C2A472E…`），为 CRLF/LF 或编码差异；`artifact/*.py`、`FINDINGS.md`、`README.md`、`AUTHOR_TODO.md` 归一化换行后内容一致（原始字节长度略异）。
- **建议**：选定一个规范来源（建议 `Splight_optimize` 仓库为可公开/可提交版本，`TOSC` 为本地原始投稿包）并在 artifact 登记其 commit；不需要修改内容。

### G-12【P2】`Splight_B_Search` 的 COPT 结果不在 GitHub 仓库内

- **现状**：`GH/Splight_B_Search` 无 `results/`（SK 侧）；RK 侧只有未解压的 `results.zip`；实际 COPT 运行产物散落在 `BDLOCAL/`（SK 4 个 case、RK 7 个 case）与未纳入 git 的本地目录。文档则引用旧 Gurobi 的 `OLD/`。
- **建议**：为可复现性，明确“代码版（GitHub）与结果版（本地 BDLOCAL + results.zip）”的出处和版本（commit/日期/哈希）；将论文使用的 case 结果单独打包并登记来源。

### G-13【P2】第 4 章开放数值（非缺陷，正文已如实声明）

- **现状**：SK 排名分布 / 数值成功率未定；RK $N_G,N_{\Gamma_f}$、原像分布与生成成本、单位成本、$|\Omega_K|$ 覆盖率未定；SK 桥接后 $B_q,F_q,J_q$ 未定量；RK 完整联合可实现性仅 V-02 非空见证，V-03 加强域计数未完成。正文与结论章均如实保留。
- **建议**：作为后续研究项保留；不要在摘要/引言中升级为已证实攻击优势。

## 3. 未发现问题的核对项（示例）

- 第 2 章算法定义与 `Splight_implement/implement_py/enc.py`、`Splight_optimize/artifact/reference.py`、`SPLIGHT_PROFILE_FREEZE_v1.md` 一致（除已声明的接受稿/出版版轮常数来源限制）。
- 第 3 章 SK 代表案例 `3-4-3_636`：COPT 与旧 Gurobi 一致，端点、逐轮权重、共同活跃位置、SAT/PASS 均能对上。
- 第 3 章 RK `7-2-9_636`：COPT zip 与 OLD 一致（weights 12/18、CAS 0、x_0 一致）。
- 第 3 章理论概率 `r_A=45518455/2^36`、`rbar=1145/16384` 与 `Extension_for_Splight` 案例/代码/JSON 一致；SK 四轮实验 50150/80000000 一致；RK 两轮实验 268/4096 与 Wilson 区间一致（来源声明为本地日志）。
- 第 4 章各代数公式、桥接关系、64 比特签名与计数等价、成本/存储表达式在 `other_docs` 与 `support` 中有对应命题；问题集中在概率输入版本与数值算例（G-03）。
- 弱密钥章全部数值在 `TOSC/tex/splight_tosc.tex` 与 `TOSC/artifact/*` 中有对应；未发现需外部新来源的数值。
