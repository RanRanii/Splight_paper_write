# 论文稿件修改状态与版本追踪 (`MANUSCRIPT_STATUS.md`)

> **文档职责**：实时记录 `draft/chapters/` 下所有章节文件的当前完成状态、已冻结的关键数值与口径决策、插图与待补项清单，以及按时间倒序排列的修改日志。**每次修改任一章节正文后均须同步更新本文件；正文任何引用的增删或顺序改动，均须同步更新 `06_references.md` 与 `reference_inventory.md`。**

- **最近更新时间**：2026-12-23（Asia/Shanghai）
- **当前阶段**：正文全部六份章节文件（`00_abstract.md` 至 `05_conclusion.md`）均已完成本轮主线统稿（其中第 3 章、第 4 章已定稿，第 0、1、2、5 章已完成首版全面修订并与最新冻结口径及文献引用库严格对齐）；两份备选章节与未纳入正文之 RK 20/21 轮 CP 攻击对照已全部移入 `draft_artifact/supplementary_materials/` 归档。下一阶段进入全文精细化润色、第 4.1 节插图核查、参考文献清点以及同步 `iie-word/draft_latex/`。

---

## 一、已冻结的核心研究决策（全局唯一口径）

| 决策项 | 最终冻结结论 | 支撑归档 / 理论依据 |
| :--- | :--- | :--- |
| **SK 10 轮 $(3,4,3)$ 权威路径** | 采纳 **版本 A（`3-4-3_636-1020`）**；未采纳的新版 `2026-12-22` 对称解已独立归档对照 | [sk10_343_clustering_20261223](../../draft_artifact/external_trail_clustering/sk10_343_clustering_20261223/README.md)；未采纳对照见 [sk10_343_copt_vB_comparison_20261223](../../draft_artifact/supplementary_materials/sk10_343_copt_vB_comparison_20261223/README.md) |
| **RK 18 轮 $(8,2,8)$ 权威路径** | 采纳 **COPT-new 权威解（`Splight_H_RK_COPT/results/8-2-8_636`）**，停用旧版 Gurobi 路径 | [rk18_copt_new_20261220](../../draft_artifact/rk18_copt_new_20261220/source_frozen/copt_new_8-2-8.json) |
| **SK 主概率口径（`SK-1`）** | 外部段 Z3 零截断聚类 + 四轮 Markov 精确值：$P_{B,\mathrm{SK}} = 28\,449\,034\,375/2^{88} \approx \mathbf{2^{-53.27}}$（单特征未聚类 $2^{-58.56}$ 作对照） | [sk10_343_clustering_20261223](../../draft_artifact/external_trail_clustering/sk10_343_clustering_20261223/results/summary.json) |
| **RK 主概率口径（`RK-1`）** | 主报**域内条件数据二元组**：$(\rho_{K,18}=2^{-13}\,[2^{115}],\; P_{B,\mathrm{RK}}^{\Omega_K\text{-data}}=3347/2^{56}\approx\mathbf{2^{-44.29}})$；第 3 章并列全空间下界 $2^{-57.29}$ 与搜索联合保守对照 $2^{-52.29}$；第 4.2 节在 $\lvert\Omega_{K,22}\rvert=2^{110}\ (\rho_{K,22}=2^{-18})$ 内用 $2^{-44.29}$ | [em_orbit_theory_copt_20261222](../../draft_artifact/em_orbit_theory_copt_20261222/README.md)、[rk18_copt_clustering_20261223](../../draft_artifact/external_trail_clustering/rk18_copt_clustering_20261223/README.md)、[boomerang_pb_composition_and_key_domain_theory.md](../theory/boomerang_pb_composition_and_key_domain_theory.md) |
| **第 4 章统一信号期望与突破结论** | **$\mu = 4$**（纯 CP 模型：SK 4.1 节 13 轮 $D\approx 2^{60.64}$、累计四元组 $2^{107.27}$、存储 $2^{65.72}\text{ B}$、$P_S\approx 96.93\%$；RK 4.2 节 22 轮 $4D\approx 2^{57.15}$、记录级两步哈希匹配 $2^{94.73}$、筛选 $\le 2^{104.29}$、原像 $2^{90}$、存储 $\approx 2^{62.0}\text{ B}$、$P_S\approx 97.70\%$，**全部阶段严格低于同域穷举 $2^{110}$ 与全空间穷举 $2^{128}$**） | [rk22_free_orbits_exact.json](../../draft_artifact/rk22_copt_new_20261221/results/rk22_free_orbits_exact.json)、[rk22_record_level_join_verification.json](../../draft_artifact/rk22_copt_new_20261221/results/rk22_record_level_join_verification.json)、[sk13_68bit_independence.json](../../draft_artifact/sk13_1-10-2_copt_20261222/results/sk13_68bit_independence.json) |

---

## 二、各章节文件当前状态总览

| 章节文件 | 当前状态 | 最近更新 | 关键待办 / 需同步项 |
| :--- | :---: | :---: | :--- |
| [00_abstract.md](00_abstract.md) | 🟢 初版修订完成（待精细化润色） | **2026-12-23** | 已全面同步中英文摘要至 SK 10/13 轮与 RK 18/22 轮纯 CP 冻结数值、模 4 轨道分解与记录级两步哈希匹配术语（`0 bare |`） |
| [01_introduction.md](01_introduction.md) | 🟢 初版修订完成（待精细化润色） | **2026-12-23** | 已纠正第 3 段 Splight 密钥编排与单 32 比特轮密钥史实错误；更新研究贡献、章节组织及纯 Markdown 表 1（含区分器与密钥恢复完整对照、CLAASP-MP 10/11 轮统一口径、23 条 `[@Key]` 全部校验通过） |
| [02_preliminaries.md](02_preliminaries.md) | 🟢 初版修订完成（待精细化润色） | **2026-12-23** | 已在 2.1 节精简补入模 4 轨道不变量 $(i+b+j)\bmod 4$；在 2.2 节建立非线性密钥编排下有效密钥域 $\Omega_K$ 与域内条件数据概率口径；在 2.3 节聚焦纯 CP Rectangle 框架、双向边界预猜与 Selçuk 成功率公式 |
| [03_boomerang_search.md](03_boomerang_search.md) | 🟢 **已完稿封板（含 3.1 节首集中引用与 0 裸竖线）** | **2026-12-23** | 已完成 COPT-new 对齐、`SK-1`+`RK-1` 精确聚类与 $E_m$/轨道推导、最终概率汇总表、缩减轮极简克制收口与尾注清理；已在 3.1 节首集中补充两阶段主框架与非线性密钥编排互斥约束引用（`HadipourNagelerEichlseder2022Feistel`、`ShiRenChen2026HALFLOOP`），并将 3 处裸竖线统一为 `\lvert/\rvert` |
| [04_rectangle_attack.md](04_rectangle_attack.md) | 🟢 **已完稿定型（待核图）** | **2026-12-23** | 已完成 SK 13 轮（$1+10+2$）与 RK 22 轮（$2+18+2$）统一 $\mu=4$、`SK-1`+`RK-1`、精确自由轨道计数、术语与首现引用规范化、全章 `\lvert/\rvert` 统一，以及 4.2 节记录级两步哈希匹配升级（时间 $2^{94.73}$/$\le 2^{104.29}$、存储 $2^{62.0}\text{ B}$，全面严格低于 $2^{110}$ 与 $2^{128}$）；仅待核查 `ch04_sk_13r_1_10_2.pdf` 逐格读数 |
| [05_conclusion.md](05_conclusion.md) | 🟢 初版修订完成（待精细化润色） | **2026-12-23** | 已全面同步至最新冻结结论与双基准破译成果；移除已解决的旧局限，更新为严格客观的研究边界（有效密钥域密度、缩减轮跨段聚类、扩展轮上限与单密钥强安全余量）与 3 项具体后续方向（含跨轨道密钥编排设计启示） |
| ~~`optional_weak_key_boomerang_rectangle.md`~~ | ⚪ 已迁出归档 | 2026-12-23 | 已确认不纳入本次正文，移至 [`draft_artifact/supplementary_materials/weak_key_19r_23r_archive_20261223/`](../../draft_artifact/supplementary_materials/weak_key_19r_23r_archive_20261223/README.md) 留档 |
| ~~`optional_boomerang_key_recovery.md`~~ | ⚪ 已迁出归档 | 2026-12-23 | 已确认纯 CP 主线不纳入 ACPC 章节，优化版迁至 [`draft_artifact/supplementary_materials/acpc_boomerang_kr_archive_20261223/`](../../draft_artifact/supplementary_materials/acpc_boomerang_kr_archive_20261223/README.md) 留档 |
| [06_references.md](06_references.md) | 🟢 **已定稿（锁定 23 条，GB/T 7714）** | **2026-12-23** | 正式正文参考文献章节（区别于工作清单 `reference_inventory.md`），仅保留正文实际引用的 23 条文献，按 `01→05` 首次出现顺序严格编号 `[1]`–`[23]`，符合《信息安全学报》格式规范 |
| [reference_inventory.md](reference_inventory.md) | 🟢 **已同步（2026-12-23，锁定 23 篇引用）** | **2026-12-23** | 已同步 6 章结构与 32 条库内文献的真实引用状态（23 条已引用 `[01]–[23]` 汇总于 `06_references.md`，9 条备选归档不纳入正文） |

---

## 三、插图资产状态（关联 [figures/README.md](../figures/README.md)）

| 图文件 | 对应章节 | 状态 | 备注 |
| :--- | :---: | :---: | :--- |
| [ch03_sk_10r_3_4_3.pdf](../figures/ch03_sk_10r_3_4_3.pdf) | 3.2 节 SK 10 轮 | 🟢 已就位 | 对应版本 A `1020`，定稿前微调图内符号 |
| [ch03_rk_18r_8_2_8.pdf](../figures/ch03_rk_18r_8_2_8.pdf) | 3.2 节 RK 18 轮 | 🟢 已替换（COPT `local`） | 2026-12-22 替换，已通过绘图脚本校验 |
| [ch04_sk_13r_1_10_2.pdf](../figures/ch04_sk_13r_1_10_2.pdf) | 4.1 节 SK 13 轮 | 🟡 已复制入库，待核查 | 2026-12-23 从 `sk13r_1-10-2_20261222/output/13r_sk_keyrecovery_1_10_2.pdf` 复制；正确性待后续统一核查 |
| [ch04_rk_22r_2_18_2.pdf](../figures/ch04_rk_22r_2_18_2.pdf) | 4.2 节 RK 22 轮 | 🟢 已替换（COPT `local`） | 2026-12-22 替换，已通过绘图脚本校验 |
| [ch04_sk_14r_2_10_2.pdf](../figures/ch04_sk_14r_2_10_2.pdf) | （历史停用） | ⚪ 已淘汰存档 | 旧 14 轮基线图，不再引用 |

---

## 四、修改日志（按时间倒序）

### 2026-12-23（更新 7）：第 3 章搜索框架集中引用、建立正式参考文献章节 `06_references.md`
- **修订 [03_boomerang_search.md](03_boomerang_search.md)**：在 3.1 节开篇新增集中溯源与定制差异说明段（符合中文期刊规范，不含 `+` 与分号 `；`），仅标注 `[@HadipourNagelerEichlseder2022Feistel]` 与 `[@ShiRenChen2026HALFLOOP]` 2 篇直接参考源头，正文其余部分保持零散引用为 0；顺带将 L266/268/292（顺延后 L268/270/294）共 3 处遗留裸 `|` 统一为 `\lvert ... \rvert`。
- **新建正式参考文献章节 [06_references.md](06_references.md)**：仅保留最终稿件正文实际引用的 23 条文献，按《信息安全学报》GB/T 7714 格式及正文首次出现顺序严格编号 `[1]`–`[23]`，并明确后续任何引用变动须同步更新。
- **同步更新 [reference_inventory.md](reference_inventory.md)**：标明第 3.1 节实际引用的 `[13]` 与 `[18]`，取消其余 3 篇候选的“第 3 章核心补引候选”标记，锁定全稿 23 篇引用集合。

### 2026-12-23（更新 6）：完成第 2、1、0、5 章首版全量修订与未入正文 CP 矩形攻击归档
- **归档未纳入正文的 CP 矩形攻击对照**：新建 [`draft_artifact/supplementary_materials/notes/unincluded_rectangle_attacks_20261223.md`](../../draft_artifact/supplementary_materials/notes/unincluded_rectangle_attacks_20261223.md)，完整留存 RK 21 轮（`1+18+2`）、RK 20 轮（`0+18+2`）纯 CP 矩形攻击推导与 20/21/22 轮横向权衡表及历史基线说明，并登记至 `supplementary_materials/README.md` 与 `draft_artifact/README.md`。
- **首版全面修订 [02_preliminaries.md](02_preliminaries.md)**：在 2.1 节精简形式化 Splight 密钥编排模 4 轨道不变量 $(i+b+j)\bmod 4$；在 2.2 节补充非线性密钥编排下有效主密钥域 $\Omega_K$、域密度 $\rho_K$、域内条件数据概率 $P_B^{\Omega_K\text{-data}}$ 与全空间下界 $P_B^{\mathrm{full,lb}}$ 的概率分解口径；在 2.3 节聚焦纯 CP Rectangle 模型、边界预猜通用分析框架与 Selçuk 成功率公式。
- **首版全面修订 [01_introduction.md](01_introduction.md)**：修正旧稿第 3 段对 Splight 轮子密钥个数与密钥寄存器结构的事实错误（更正为单 32 比特轮密钥 $RK_i$ 与四个 32 比特分块）；按冻结口径更新研究动机、贡献总结与章节结构；将表 1 由硬编码 LaTeX 转为标准 Markdown + `[@Key]` 格式，全面覆盖单密钥/相关密钥区分器与密钥恢复结果并统一 CLAASP-MP（10/11 轮）表述。
- **首版全面修订 [00_abstract.md](00_abstract.md) 与 [05_conclusion.md](05_conclusion.md)**：同步中英文摘要与总结展望至 SK 10/13 轮、RK 18/22 轮冻结指标及规范化术语；更新第 5 章局限性讨论（删除已解决的旧 22 轮建表瓶颈）并提炼跨轨道扩散的密码设计启示。
- **全稿一致性脚本初检**：确认 `00/01/02/04/05` 五份文件均为 `0 bare | in math`，全部 `[@Key]` 引用均存在于 `draft/literature/references.bib`（32 条），无原始 LaTeX 表格残留。
- **同步更新 [reference_inventory.md](reference_inventory.md)**：对齐当前 6 章进度与第 2 章三节结构，标明 32 条库内文献中 23 条正文已引用（暂定 `[01]–[23]`）与 9 条未引用候选状态。

### 2026-12-23（更新 5）：第 4 章术语规范化、RK 22 轮记录级两步哈希匹配升级并归档 ACPC 备选稿
- **完成真实 22 轮三算法等价验证**：新建 [`verify_rk22_record_level_join.py`](../../draft_artifact/rk22_copt_new_20261221/scripts/verify_rk22_record_level_join.py) 与 [`rk22_record_level_join_verification.json`](../../draft_artifact/rk22_copt_new_20261221/results/rk22_record_level_join_verification.json)，证实“密文侧部分解密记录级 64 比特哈希碰撞 + 明文结构编号匹配”与无预猜基线及显式对连接 100% 逐元素等价。
- **定稿升级 [04_rectangle_attack.md](04_rectangle_attack.md)**：按 Song 2022 / Yang 2024 / Selçuk 2008 规范化全部专有名词（取消“边界签名/连接键/旧 14 轮基线”等非标准或过期表述）并在首次出现处标注引用；升级 4.2 节四元组构造算法，将连接时间由 $2^{125.73}$ 降至 $2^{94.73}$、峰值存储由 $2^{93.15}\text{ B}$ 降至 $\approx 2^{62.0}\text{ B}$，使 22 轮纯 CP 攻击全面严格低于同域穷举基准 $2^{110}$ 与全空间穷举基准 $2^{128}$；全章数学竖线统一为 `\lvert ... \rvert`。
- **迁出归档 ACPC 备选稿**：将 `optional_boomerang_key_recovery.md` 移至 [`draft_artifact/supplementary_materials/acpc_boomerang_kr_archive_20261223/`](../../draft_artifact/supplementary_materials/acpc_boomerang_kr_archive_20261223/README.md)，正文聚焦纯 CP 五章主线。

### 2026-12-23（更新 4）：归档弱密钥历史稿、完成 ACPC 多布局无损核验并重写优化 `optional_boomerang_key_recovery.md`
- **迁移归档旧稿**：将原 `draft/chapters/optional_weak_key_boomerang_rectangle.md` 移至 [`draft_artifact/supplementary_materials/weak_key_19r_23r_archive_20261223/`](../../draft_artifact/supplementary_materials/weak_key_19r_23r_archive_20261223/README.md) 留档。
- **新建精确验证归档 [`boomerang_kr_verification_20261223/`](../../draft_artifact/boomerang_kr_verification_20261223/README.md)**：完成 SK 12 轮 `0+10+2`/`2+10+0` 与 RK $s\in\{0,1,2\}$ 三组核心轨道全空间无损枚举及 128 比特四轨迹回放校验。
- **全面重写优化 [optional_boomerang_key_recovery.md](optional_boomerang_key_recovery.md)**：统一至最新冻结主概率与 $\mu=4$，以更优的 `0+10+2` 为 SK 12 轮主方案，并给出 RK 20 轮 `0+18+2`（$\lvert\Omega_K\rvert=2^{115}$）、`2+18+0`（$N_{\Gamma_b}=2^{26}$、$2^{37}\text{ B}$）与 **21 轮双侧 `1+18+2`**（7 比特核心轨道前端预猜、数据 $2^{55.30}$、原像 $2^{90}\ll 2^{110}$）；同步将本次新建/修改文档的数学竖线统一为 `\lvert ... \rvert`。

### 2026-12-23（更新 3）：第 3 章缩减轮表述按方案 1 克制收口，并独立归档缩减轮机理分析报告
- **新建 [`reduced_round_mechanism_analysis.md`](../../draft_artifact/reduced_round_verification_20261223/reduced_round_mechanism_analysis.md)**：系统拆解 4 组缩减轮实验（SK-R1、RK-R1、RK-R2、RK-R3）中 Fixed-Mid 与 End-to-End 差异的两层机理（多中间边界并行接通 + 第 9–11 轮仿射陪集跨段正向耦合），并同步登记至 [`reduced_round_verification_20261223/README.md`](../../draft_artifact/reduced_round_verification_20261223/README.md)、[`draft_artifact/README.md`](../../draft_artifact/README.md) 与 [`boomerang_probability_derivation.md`](../theory/boomerang_probability_derivation.md)。
- **定稿封板 [03_boomerang_search.md](03_boomerang_search.md)**：按方案 1 删去正文第 318 行尚未配齐多边界总聚类理论的缩减轮数值长段，改为克制严谨的端到端有效性实测收口语句，避免审稿人质疑“偏差 3–5 比特为何称一致”；同步清理尾部 2 处过时编辑注释。

### 2026-12-23（更新 2）：完成第 3 章全部待补项清理与缩减轮端到端实验归档
- **新建 [`draft_artifact/README.md`](../../draft_artifact/README.md)**：统一归档本机实验软硬件/求解器环境、全部搜索/验证耗时参数及 `draft_artifact/` 目录总索引。
- **新建 [`draft_artifact/reduced_round_verification_20261223/`](../../draft_artifact/reduced_round_verification_20261223/README.md)**：使用 C99（`gcc -O3`，经 32 轮官方测试向量校验）完成 SK 6 轮 $(1+4+1)$（$2^{21}$ 四元组，实测 $2^{-10.46}$ vs 理论 $2^{-10.56}$）、RK 7 轮 $(4+2+1)$（$2^{23}$ 四元组，固定中界 $2^{-14.45}$ vs $2^{-14.29}$、端到端 $2^{-11.05}$）、RK 7 轮 $(3+2+2)$（$2^{23}$ 四元组，端到端 $2^{-8.90}$）与 RK 8 轮 $(4+2+2)$（$2^{24}$ 四元组，跨 $W_K=2$，端到端 $2^{-12.88}$）四组真实密钥编排缩减轮实验。
- **完稿抛光 [03_boomerang_search.md](03_boomerang_search.md)**：精简 `6:3:6` 权重范式说明，去除正文内求解时间、超时参数与实验运行环境，补齐“缩减轮端到端实验验证”连续段落，第 3 章全部 `待补` 项已清零。

### 2026-12-23：完成第 3 章、第 4 章核心定稿更新与 SK 13 轮插图入库
- **建立本状态文件**：`draft/chapters/MANUSCRIPT_STATUS.md`。
- **更新 [03_boomerang_search.md](03_boomerang_search.md)**：
  - 3.1 节补充相关密钥权重分解 $Wu=Wu^{\mathrm{data}}+Wu^{\mathrm{key}}$、$Wl=Wl^{\mathrm{data}}+Wl^{\mathrm{key}}$；
  - 3.2 节 SK 10 轮补入 Z3 零截断外部段聚类（各 9 条，$\hat p=\hat q=5/2^{13}\approx 2^{-10.68}$）与最终主概率 $P_{B,\mathrm{SK}}\approx 2^{-53.27}$；
  - 3.2 节 RK 18 轮彻底移除旧版 Gurobi 的 $r_{\mathrm{RK}}$ 占位段，写入 COPT-new 的两轮条件精确概率（$\bar r=1361/8192$、20 万次 MC 校验）、模 4 轨道无损枚举（$|\Omega_{K,18}|=2^{115},\,\rho_{K,18}=2^{-13}$、$r_{\mathrm{RK}}^{\Omega_K}=3347/16384\approx 2^{-2.29}$）、Z3 零截断外部段聚类（1 / 3 条，三模式收敛一致）以及三层 $P_{B,\mathrm{RK}}$ 口径（域内主值 $2^{-44.29}$、全空间下界 $2^{-57.29}$、搜索联合对照 $2^{-52.29}$）；
  - 更新 `ch03_rk_18r_8_2_8.pdf` 图位，并在 3.2 节末新增 SK/RK 最终概率汇总表。
- **更新 [04_rectangle_attack.md](04_rectangle_attack.md)**：
  - 4.1 节（SK 13 轮）切换至主概率 $P_{B,\mathrm{SK}}\approx 2^{-53.27}$ 与统一信号期望 $\mu_{\mathrm{SK}}=4$（$D\approx 2^{60.64}$、累计四元组 $2^{107.27}$、峰值存储 $2^{65.72}\text{ B}$、$h=24$ 时直接闭式原像恢复 $2^{104}$、Selçuk 成功率 $\approx 96.93\%$），并嵌入 [ch04_sk_13r_1_10_2.pdf](../figures/ch04_sk_13r_1_10_2.pdf) 图位；
  - 4.2 节（RK 22 轮）将轨道投影与原像计数升级为精确等式（$|\Omega_{K,22}|=2^{110}$、$N_G=2^{58}$、$N_{\Gamma_f}=3\cdot 2^{36}\approx 2^{37.58}$、$|\mathcal K(g)|\in[2^{51.95},2^{52.05}]$），切换至域内条件数据主概率 $P_{B,\mathrm{RK}}^{\Omega_K\text{-data}}\approx 2^{-44.29}$ 与统一信号期望 $\mu_{\mathrm{RK}}=4$（$D\approx 2^{55.15}$、$4D\approx 2^{57.15}$、$P_{S,\mathrm{RK}}\approx 97.70\%$、签名 $2^{94.73}$、四元组输出 $2^{83.88}$、明文筛选 $2^{104.29}$、原像验证 $2^{90}$、显式建表 $2^{125.73}<2^{128}$），加入双基准（$2^{128}$ 与同域穷举 $2^{110}$）收口，并嵌入 [ch04_rk_22r_2_18_2.pdf](../figures/ch04_rk_22r_2_18_2.pdf) 图位。
- **插图与辅助归档**：复制 `13r_sk_keyrecovery_1_10_2.pdf` 为 [ch04_sk_13r_1_10_2.pdf](../figures/ch04_sk_13r_1_10_2.pdf) 并登记至 [figures/README.md](../figures/README.md)；完成 3 份核心理论补充文档（`splight_key_schedule_orbit_properties.md`、`splight_em_connectivity_derivation_framework.md`、`boomerang_pb_composition_and_key_domain_theory.md`）及 SK 版本 B 未采纳对照归档。

### 2026-12-22：RK 路径切换至 COPT-new、清理旧 SK 14 轮残段与替换两张 RK 插图
- 在 `03_boomerang_search.md` 与 `04_rectangle_attack.md` 中将 RK 18/22 轮路径统一至 COPT-new，删除 `04_rectangle_attack.md` 残留旧 SK 14 轮正文及冗余副本 `04_rectangle_attack copy.md`。
- 替换 `ch03_rk_18r_8_2_8.pdf` 与 `ch04_rk_22r_2_18_2.pdf` 为 COPT `local` 新版。
