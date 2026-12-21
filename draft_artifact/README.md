# draft_artifact — 正文 ↔ artifact 一对一对照清单

生成日期：2026-12-20（Asia/Shanghai）。本目录只做只读核对与登记，未修改任何正文、仓库或结果文件。

## 1. 范围与基准

- **正文范围**（`draft/chapters/`，共 7 个文件）：
  - `00_abstract.md`、`01_introduction.md`、`02_preliminaries.md`、`03_boomerang_search.md`、`04_rectangle_attack.md`、`05_conclusion.md`
  - `optional_weak_key_boomerang_rectangle.md` —— 按作者 2026-12-20 决定**纳入正文**（其 HTML 注释仍写“状态：待选择”，后续需同步标记）。
  - `reference_inventory.md` 为文献管理清单，明确“不作为论文章节”，不纳入对照表。
- **搜索基准**：最新可执行搜索以 `Splight_B_Search`（COPT，`Splight_H_COPT` / `Splight_H_RK_COPT`）为准；后续扩展以 `Extension_for_Splight`、`Splight_optimize`、`Splight_test`、`Splight_figure_generate`、`Research_for_me_BD-KeyRecovey`、`paper-splight` 为准。
- **明确不作为参考**：`Splight_H`、`Splight_H_RK`、`Splight_research_package`（`Splight_H` / `Splight_H_RK` 是 Gurobi 旧版，已被 COPT 版取代；但旧 Gurobi 本地工作区 `OLD` 仍是正文第 3 章部分结果原文的所在路径，见下）。

## 2. 路径别名

| 别名 | 绝对路径 | 说明 |
|---|---|---|
| WS | `E:\Codex_project\Splight_研究辅助\Splight_paper_write` | 当前论文工作区（正文、decisions、other_docs、support、audit、draft） |
| GH | `E:\Codex_project\Splight_研究辅助\Splight_github` | GitHub 克隆镜像（Splight_B_Search 等 13 个仓库） |
| BDLOCAL | `E:\Codex_project\Splight_研究辅助\Splight_BD_search` | `Splight_B_Search` 的本地工作副本，含未提交的 COPT 运行产物 |
| TOSC | `E:\Codex_project\Splight_研究辅助\Splight_ToSC_submission_20261104\submission` | 弱密钥章主来源（ToSC 投稿包） |
| OLD | `E:\Codex_project\Feistel-Boomerang自动化搜索\Test` | 旧 Gurobi 工作区（`Splight-H` / `Splight-H-RK` 原始结果；第 3 章 HTML 注释指向） |

表内路径省略别名时：`Splight_github/...` 相对 GH，`other_docs/...`、`decisions/...`、`support/...`、`audit/...`、`draft/...` 相对 WS。

## 3. 状态图例

| 状态 | 含义 |
|---|---|
| ✅ 完全对应 | 正文数值 / 结论可在 artifact 指定字段或节次直接核实，版本一致 |
| ⚠️ 部分对应 | 有支撑，但存在版本差异、口径差异、待更新或仅条件性支撑 |
| ❌ 无支撑 | 正文是占位（待补）或找不到对应 artifact |
| 🕒 未决 | artifact 存在但结论为未决 / 超时 / 条件性假设，正文已如实标注 |

## 4. 文件清单

| 文件 | 内容 |
|---|---|
| `artifact_inventory.md` | 两侧 artifact 总目录：本地工作区、本地兄弟目录、GitHub 克隆、旧 Gurobi 工作区 |
| `traceability_00_abstract.md` | 摘要（中文 + 英文） |
| `traceability_01_introduction.md` | 第 1 章 引言（含表 1） |
| `traceability_02_preliminaries.md` | 第 2 章 预备知识 |
| `traceability_03_boomerang_search.md` | 第 3 章 飞去来器区分器搜索与结果分析 |
| `traceability_04_rectangle_attack.md` | 第 4 章 Rectangle 攻击 |
| `traceability_05_conclusion.md` | 第 5 章 结论与展望 |
| `traceability_optional_weak_key.md` | 弱密钥章节（已纳入正文） |
| `gap_summary.md` | 缺口、冲突、版本差异汇总（按优先级） |

## 5. 关键发现（先看这里）

1. **【高】COPT 版 RK `8-2-8_636` 是另一条接受路径。** `Splight_github/Splight_B_Search/Splight_H_RK_COPT/results.zip` 中 `8-2-8_636/truncated_0001/upper/accepted.json` 的 `characteristic.x_0=` `0000000002000000`、`middle_part.s_1=` `0001000010000000`（共同活跃位于索引 3、8）；而正文第 3 章与 `OLD/Splight-H-RK/results/8-2-8_636`、`Splight_test/distinguishers/RK-BD-18r_8-2-8_636`、`Splight_figure_generate/Splight_BD/RK-BD_8-2-8_636` 一致的是 `x_0=` `0000000000000200`、`s_1=` `0000000100001000`（共同活跃 (9,7),(9,12)），权重同为 8/18、都 SAT/PASS。需确认以 COPT 新路径为准还是保留旧路径。
2. **【高】第 3 章 SK 参数比较表有 3 个 case 不在 COPT 结果中。** 表中 `(2,6,2)`、`(3,5,2)`、`(4,3,3)` 只在 `OLD/Splight-H/results/` 与派生表 `paper-splight/draft/results_data/sk_search_table.md` 可查；COPT 本地 `BDLOCAL/Splight_H_COPT/results/` 仅有 `1-1-1_424`、`2-3-2_636`、`3-4-3_636`、`7-3-4_636`。选中案例 `3-4-3_636` 的 COPT 与 Gurobi 数值一致（Wu=Wl=12、CAS=4、SAT/PASS）。
3. **【高】第 4 章正文仍使用旧概率输入。** 正文按 `P_B=2^-58`（SK）、`2^-56`（RK）计算；`support/chapter04_rectangle_attack/assumptions_and_parameters.md`（2026-11-22/23）已选定新输入 SK `P_B=2^-53.27`、RK `P_B=2^-55.84`，并明确“正文概率未作替换、旧算例尚待更新”。数值算例（SK `D=2^62→μ≈1`、RK `75.83%` 等）与新 `complexity_summary.md`（`26.5`、`78.07%/76.34%`）不一致。
4. **【中】RK `8-2-8` 的 full-quartet 验证记录不在 COPT 仓库。** `em=SAT/PASS`、`full=TIMEOUT/unknown` 只在 `OLD/Splight-H-RK/rk-bd_verify/8-2-8_636/{em,full}/summary.json`；`Splight_B_Search` 与 `results.zip` 均无 `rk-bd_verify`。
5. **【中】第 3 章有 3 处正文自标“待补”：** 权重 (6,3,6) 的选择依据与过程、实验运行环境、缩减化实验概率分析；无对应 artifact（❌）。
6. **【中】RK 18 轮插图存在未决差异：** 旧图第 8、9 轮上轮密钥活动为非零（`01000000`、`10000000`），正文理论采用 `ΔRK_8=ΔRK_9=0`（见 `draft/figures/README.md` §3–4）。
7. **【中】弱密钥章为条件性研究，不是已验证的完整攻击。** 全部数值可追溯到 `TOSC/tex/splight_tosc.tex`、`Splight_optimize/artifact/*` 与 `AUTHOR_TODO.md`；其中 `N_G=2^62`、`N_Γf=3·2^40` 等在源码注释中标为待认证（随机采样去重、int64 打包、核心参数化等价性未完成）。
8. **【低】第 2 章结构图仍是占位。** 可用的 TikZ 候选图在 `Splight_github/Splight_figure_generate/Splight_FIG_tex/output/`（`Splight_round.pdf`、`Splight_KS.pdf`），正文图位尚未插入。
