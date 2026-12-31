# 论文稿件修改状态与版本追踪 (`MANUSCRIPT_STATUS.md`)

> **文档职责**：实时记录 `draft/chapters/` 下所有章节文件的当前完成状态、已冻结的关键数值与口径决策、插图与待补项清单，以及按时间倒序排列的修改日志。**每次修改任一章节正文后均须同步更新本文件；正文任何引用的增删或顺序改动，均须同步更新 `06_references.md` 与 `reference_inventory.md`。**

- **最近更新时间**：2026-12-31（Asia/Shanghai）
- **当前阶段**：正文全部六份章节文件（`00_abstract.md` 至 `05_conclusion.md`）均已完成定稿级统稿与跨章严格对齐（第 0–5 章与图 1–图 7、表 1–表 6、23 条参考文献口径完全一致）；两份备选章节与未纳入正文之 RK 20/21 轮 CP 攻击对照已全部移入 `draft_artifact/supplementary_materials/` 归档。下一阶段进入最终通读、同步 `iie-word/draft_latex/` 及排版投稿准备。

---

## 一、已冻结的核心研究决策（全局唯一口径）

| 决策项 | 最终冻结结论 | 支撑归档 / 理论依据 |
| :--- | :--- | :--- |
| **SK 10 轮 $(3,4,3)$ 权威路径** | 采纳 **版本 A（`3-4-3_636-1020`）**；未采纳的新版 `2026-12-22` 对称解已独立归档对照 | [sk10_343_clustering_20261223](../../draft_artifact/external_trail_clustering/sk10_343_clustering_20261223/README.md)；未采纳对照见 [sk10_343_copt_vB_comparison_20261223](../../draft_artifact/supplementary_materials/sk10_343_copt_vB_comparison_20261223/README.md) |
| **RK 18 轮 $(8,2,8)$ 权威路径** | 采纳 **COPT-new 权威解（`Splight_H_RK_COPT/results/8-2-8_636`）**，停用旧版 Gurobi 路径 | [rk18_copt_new_20261220](../../draft_artifact/rk18_copt_new_20261220/source_frozen/copt_new_8-2-8.json) |
| **SK 主概率口径（`SK-1`）** | 外部段 Z3 零截断聚类 + 四轮 Markov 精确值：$P_{B,\mathrm{SK}} = 28\,449\,034\,375/2^{88} \approx \mathbf{2^{-53.27}}$（单特征未聚类 $2^{-58.56}$ 作对照） | [sk10_343_clustering_20261223](../../draft_artifact/external_trail_clustering/sk10_343_clustering_20261223/results/summary.json) |
| **RK 主概率口径（`RK-1`）** | 主报**域内条件数据二元组**：$(\rho_{K,18}=2^{-13}\,[2^{115}],\; P_{B,\mathrm{RK}}^{\Omega_K\text{-data}}=3347/2^{56}\approx\mathbf{2^{-44.29}})$；第 3 章并列全空间下界 $2^{-57.29}$ 与搜索联合保守对照 $2^{-52.29}$；第 4.2 节在 $\lvert\Omega_{K,22}\rvert=2^{110}\ (\rho_{K,22}=2^{-18})$ 内用 $2^{-44.29}$ | [em_orbit_theory_copt_20261222](../../draft_artifact/em_orbit_theory_copt_20261222/README.md)、[rk18_copt_clustering_20261223](../../draft_artifact/external_trail_clustering/rk18_copt_clustering_20261223/README.md)、[boomerang_pb_composition_and_key_domain_theory.md](../theory/boomerang_pb_composition_and_key_domain_theory.md) |
| **第 4 章统一信号期望与突破结论** | **$\mu = 4$**（选择明文模型：SK 4.1 节 13 轮 $D\approx 2^{60.64}$、总时间 $T\approx 2^{104.07}$、峰值存储 $2^{65.72}$ 字节、$P_S\approx 96.93\%$；RK 4.2 节 22 轮 $4D\approx 2^{57.15}$、总时间 $T\le 2^{102.15}$、峰值存储 $2^{61.47}$ 字节、$P_S\approx 97.70\%$，**全部指标严格低于同域穷举 $2^{110}$ 与全空间穷举 $2^{128}$**） | [rk22_free_orbits_exact.json](../../draft_artifact/rk22_copt_new_20261221/results/rk22_free_orbits_exact.json)、[rk22_record_level_join_verification.json](../../draft_artifact/rk22_copt_new_20261221/results/rk22_record_level_join_verification.json)、[sk13_68bit_independence.json](../../draft_artifact/sk13_1-10-2_copt_20261222/results/sk13_68bit_independence.json) |

---

## 二、各章节文件当前状态总览

| 章节文件 | 当前状态 | 最近更新 | 关键待办 / 需同步项 |
| :--- | :---: | :---: | :--- |
| [00_abstract.md](00_abstract.md) | 🟢 **已完稿封板（中英文摘要严格对齐）** | **2026-12-31** | 同步至表 4/表 6 冻结数值（$T\approx 2^{104.07}$、$T\le 2^{102.15}$、$M\approx 2^{61.47}$ 字节）、$\lvert\Gamma_f\rvert$ 与“Feistel 型 / 选择明文模型 / 明文固定位匹配”；中文摘要 0 中文括号、0 裸 `|` |
| [01_introduction.md](01_introduction.md) | 🟢 **已完稿封板（五段式 + 8 列拆分版表 1）** | **2026-12-31** | 修正第 3 段轮函数与挑战表述；瘦身第 4 段并取消行内加粗；同步表 4/表 6 冻结数值与简化符号；表 1 拆分为 8 列并去表题括号；严守 23 条 `[@Key]` 顺序零变动；全章 0 中文括号、0 裸 `|` |
| [02_preliminaries.md](02_preliminaries.md) | 🟢 **已完稿封板（两节制精简版 + 图 1–图 3）** | **2026-12-30** | 2.1 节密钥编排变换改用原论文 $f'$、轨道观察精简为无冗余方案 A（$t=(i+b+j)\bmod 4$ 与 $\mathcal F_t$）；原 2.2/2.3 合并为 `2.2 飞去来器与矩形攻击`，仅保留单一 $P_B$（矩形行内 $2^{-n}P_B$），新增并入库图 2 双子图与图 3 相关密钥图；全章正文 0 中文括号、0 “位宽”、0 “伙伴” |
| [03_boomerang_search.md](03_boomerang_search.md) | 🟢 **已完稿封板（两节制精简版 + 图 4–图 5 + 表 3–表 5）** | **2026-12-30** | 2026-12-27 完成两节制与表 3–表 5 定稿；2026-12-30 同步图号顺延（原图 2、图 3 → 图 4、图 5） |
| [04_rectangle_attack.md](04_rectangle_attack.md) | 🟢 **已完稿定型（含 4.2.1/4.2.2 + 图 6–图 7 + 表 6）** | **2026-12-30** | 2026-12-30 在章首导语补齐沿用的预先猜测记号（用 $m_b=\lvert k_b\rvert$ 等式替代“位宽”）、双侧构对判据与五段式 $T_0\text{--}T_4$；同步 4.1 节 `G -> f'`、去除 `G_L` 与“伙伴”、去除 4.2 节 `P_R`，图号顺延为图 6、图 7（全章 0 中文括号、0 “位宽”） |
| [05_conclusion.md](05_conclusion.md) | 🟢 **已完稿封板（四段连续论述）** | **2026-12-31** | 消除与摘要/引言三处复读并同步表 4/表 6 冻结数值与简化符号；补充 32 轮总体安全裕量评价；校准 SAT 边界并删除防守性常数因子句；删除正文未论证的 19/23 轮举例；全章 0 中文括号、0 裸 `|` |
| ~~`optional_weak_key_boomerang_rectangle.md`~~ | ⚪ 已迁出归档 | 2026-12-23 | 已确认不纳入本次正文，移至 [`draft_artifact/supplementary_materials/weak_key_19r_23r_archive_20261223/`](../../draft_artifact/supplementary_materials/weak_key_19r_23r_archive_20261223/README.md) 留档 |
| ~~`optional_boomerang_key_recovery.md`~~ | ⚪ 已迁出归档 | 2026-12-23 | 已确认纯 CP 主线不纳入 ACPC 章节，优化版迁至 [`draft_artifact/supplementary_materials/acpc_boomerang_kr_archive_20261223/`](../../draft_artifact/supplementary_materials/acpc_boomerang_kr_archive_20261223/README.md) 留档 |
| [06_references.md](06_references.md) | 🟢 **已定稿（锁定 23 条，GB/T 7714）** | **2026-12-23** | 正式正文参考文献章节（区别于工作清单 `reference_inventory.md`），仅保留正文实际引用的 23 条文献，按 `01→05` 首次出现顺序严格编号 `[1]`–`[23]`，符合《信息安全学报》格式规范 |
| [reference_inventory.md](reference_inventory.md) | 🟢 **已同步（2026-12-23，锁定 23 篇引用）** | **2026-12-23** | 已同步 6 章结构与 32 条库内文献的真实引用状态（23 条已引用 `[01]–[23]` 汇总于 `06_references.md`，9 条备选归档不纳入正文） |
| [figure_table_algorithm_inventory.md](figure_table_algorithm_inventory.md) | 🟢 **已同步（2026-12-30）** | **2026-12-30** | 统一登记图 1–图 7、表 1–表 6、算法 1 双语题注与源文件映射，同步新增图 2/图 3 及表 2 题注无括号更新 |
| [paper_figures_migration_plan.md](../figures/paper_figures_migration_plan.md) | 🟢 **已完成迁入（2026-12-25）** | **2026-12-25** | 双语自包含插图包 `paper_figures/`（分 `pdf/ch/`、`pdf/en/` 子目录，图 1 无后缀通用）已建成验收 |

---

## 三、插图资产状态（关联 [figures/README.md](../figures/README.md)）

| 图文件 | 对应章节 | 状态 | 备注 |
| :--- | :---: | :---: | :--- |
| [ch02_splight_round.pdf](../figures/ch02_splight_round.pdf) / [ch02_splight_ks.pdf](../figures/ch02_splight_ks.pdf) | 2.1 节 Splight 结构（图 1） | 🟢 **已生成并入库（2026-12-24）** | 纯黑白竖向独立双子图（严格等高 `174.064 pt`），适配单栏 `8.32 cm` 内左右并排；无彩色格与状态矩阵格，简写 $c_i$、标 $S_{\{3,7\}}$ 与 $RK_i$ 提取，已通过目视质检 |
| [ch02_boomerang_attack.pdf](../figures/ch02_boomerang_attack.pdf) / [ch02_sandwich_attack.pdf](../figures/ch02_sandwich_attack.pdf) | 2.2 节飞去来器与三明治结构（图 2） | 🟢 **已生成并入库（2026-12-30）** | 语言无关双子图（严格等宽等高 `121.375 × 166.778 pt`），适配单栏左右并排；红虚线上差分 + 蓝点划线下差分，无括号上标 $P^a\text{--}P^d, C^a\text{--}C^d$，不含密钥标注，已通过 300 DPI 目视质检与 SHA-256 校验 |
| [ch02_rk_boomerang_attack.pdf](../figures/ch02_rk_boomerang_attack.pdf) | 2.2 节相关密钥飞去来器结构（图 3） | 🟢 **已生成并入库（2026-12-30）** | 语言无关单栏居中图（`165.462 × 147.487 pt`）；顶部 3D 四密钥平行四边形（$K^a\text{--}K^d, \Delta K, \nabla K$），下方四条全向下错位轨迹、单层框 $E$ 及左侧短箭头注入 $K^u\to E$，保留 $\alpha, \delta$，已通过 300 DPI 目视质检与 SHA-256 校验 |
| [ch03_sk_10r_3_4_3.pdf](../figures/ch03_sk_10r_3_4_3.pdf) | 3.2 节 SK 10 轮（图 4） | 🟢 **已定稿（中文统一版）** | 2026-12-25 重编（`paper_zh_figures_20261225/`），统一轮号下标版、花体 $\mathcal{L}$、中文图例，`wire_audit` PASS |
| [ch03_rk_18r_8_2_8.pdf](../figures/ch03_rk_18r_8_2_8.pdf) | 3.2 节 RK 18 轮（图 5） | 🟢 **已定稿（中文统一版）** | 2026-12-25 基于 COPT `local` 重编，统一轮号下标版、花体 $\mathcal{L}$、中文图例，`wire_audit` PASS |
| [ch04_sk_13r_1_10_2.pdf](../figures/ch04_sk_13r_1_10_2.pdf) | 4.1 节 SK 13 轮（图 6） | 🟢 **已定稿（中文统一版）** | 2026-12-25 重编，统一轮号下标版、花体 $\mathcal{L}$、纯中文黑盒“10 轮飞去来器区分器”，逐格读数已核对，`wire_audit` PASS |
| [ch04_rk_22r_2_18_2.pdf](../figures/ch04_rk_22r_2_18_2.pdf) | 4.2 节 RK 22 轮（图 7） | 🟢 **已定稿（中文统一版）** | 2026-12-25 基于 COPT `local` 重编，统一轮号下标版、花体 $\mathcal{L}$、$\Delta/\nabla RK_i$ 列头、纯中文黑盒“18 轮飞去来器区分器”，`wire_audit` PASS |
| [ch04_sk_14r_2_10_2.pdf](../figures/ch04_sk_14r_2_10_2.pdf) | （历史停用） | ⚪ 已淘汰存档 | 旧 14 轮基线图，不再引用 |

---

## 四、修改日志（按时间倒序）

### 2026-12-31（更新 17）：完成第 0、1、5 章定稿封板、表 1 八列拆分与全稿口径彻底对齐
- **修订 [01_introduction.md](01_introduction.md)**：在不改动 23 条 `[@Key]` 首次出现顺序的前提下精炼第 1–2 段（`DDT²` 改为 `$\mathrm{DDT}^2$`）；修正第 3 段轮函数执行语序与挑战 3 表述；大幅瘦身第 4 段并取消行内加粗，统一同步表 4 与表 6 冻结数值（SK 13 轮 $T\approx 2^{104.07}$、$M\approx 2^{65.72}$ 字节；RK 22 轮 $T\le 2^{102.15}$、$M\approx 2^{61.47}$ 字节）及简化符号（$r_\Omega, P_{B,\mathrm{RK}}, P_{B,\mathrm{RK}}^{\mathrm{full}}, \lvert\Gamma_f\rvert$）；将表 1 拆分为 8 列（与表 6 宽度和列头口径统一）并去除表题中文括号；微调第 5 段章节导览；全章正文与表题达成 0 中文全角括号、0 裸 `|`。
- **修订 [05_conclusion.md](05_conclusion.md)**：凝练第 1–2 段打破与摘要/引言三处复读，同步表 4/表 6 冻结数值与“明文固定位匹配 / 选择明文模型 / Feistel 型”定案表述，补充 Splight 32 轮总体抗飞去来器/矩形安全裕量评估；第 3 段精准区分 RK 18 轮含中间约束 SAT 通过与放开中间状态端点级判定未决，删除防守性常数因子末句；第 4 段删除正文未论证的 19/23 轮举例；全章 0 中文全角括号、0 裸 `|`。
- **同步修订 [00_abstract.md](00_abstract.md)**：全面对齐中英文摘要中的折算总时间（$2^{104.07}$、$\le 2^{102.15}$）、精确峰值存储（$2^{61.47}$ 字节）、$\lvert\Gamma_f\rvert$ 及“明文固定位匹配 / 选择明文模型 / Feistel 型”术语；中文摘要 0 中文全角括号、0 裸 `|`。
- **同步台账**：更新 [figure_table_algorithm_inventory.md](figure_table_algorithm_inventory.md)（表 1 更新为无括号双语表题与 `8 × 8` 规模）及本文件。

### 2026-12-30（更新 16）：完成图 2/图 3 定稿入库、第 2 章两节制重构及第 4 章导语与图 1–图 7 全稿同步
- **定稿并入库图 2 与图 3（`paper_figures/` → `draft/figures/`）**：修订 `ch02_boomerang_attack.tex` 与 `ch02_sandwich_attack.tex`（去密钥、收紧顶部竖线与微调 `P^b,P^d`），新建 `ch02_rk_boomerang_attack.tex`（顶部 3D 四密钥平行四边形 + 四条向下错位轨迹 + 单层框 $E$ + 左侧短箭头注入 $K^u\to E$ + 端点 $\alpha,\delta$），更新 `build.ps1` 编译并通过 300 DPI 目视质检，三份 PDF 逐字节同步至 `draft/figures/`（SHA-256 校验一致）。
- **重构 [02_preliminaries.md](02_preliminaries.md)**：2.1 节将密钥编排变换 $G$ 替换为原论文 $f'$，轨道观察精简为无冗余方案 A（删去 $\mathcal I$ 与 $m$，仅保留不变量 $t=(i+b+j)\bmod 4$ 与 $\mathcal F_t$），清理表 2 与正文全部中文全角括号；原 2.2 与 2.3 节合并为 `2.2 飞去来器与矩形攻击`，按“飞去来器 → 放大飞去来器 → 矩形（$\beta_i\neq\gamma_j$ 路径聚合）→ 三明治（$E_m$ 刻画依赖关系）→ 相关密钥”重排叙述并提前图 2(a)/图 2(b)/图 3 正文引用，统一单一概率符号 $P_B$（矩形行内 $2^{-n}P_B$），去重复四元组等式块、去“伙伴”与括号缩写。
- **联动更新 [04_rectangle_attack.md](04_rectangle_attack.md)、[03_boomerang_search.md](03_boomerang_search.md) 与 [01_introduction.md](01_introduction.md)**：第 4 章章首导语补齐沿用记号（以 $m_b=\lvert k_b\rvert$ 等式替代“位宽”）、双侧构对判据与五段式 $T_0\text{--}T_4$，同步清理 4.1 节 `G -> f'`、删除 `G_L` 与“伙伴”、删除 4.2 节 `P_R`；全稿图号顺延为图 1–图 7（第 3 章图 4–图 5、第 4 章图 6–图 7）；同步第 1 章 L33 章节介绍（全稿 23 条参考文献顺序零变动）。
- **同步全部台账**：更新 `paper_figures/README.md`、`draft/figures/README.md`、`figure_table_algorithm_inventory.md`、`decisions/math_notation_registry.md` 与本文件。

### 2026-12-27（更新 15）：采用优化版方案 B + 压缩版 3.2，完成第 3、4 章结构与表 1–表 6 统一
- **修订 [03_boomerang_search.md](03_boomerang_search.md)**：更新章首导语；3.1 节仅将 $X_i^{(a)}$ 统一改为无括号上标 $X_i^a$（与 3.2 及第 4 章一致）；3.2 节更名为 `3.2 Splight 的飞去来器区分器` 并按“先双区分器与双图 → 再精确概率与表 4 → 最后简明实验验证与表 5”压缩重构（合并原表 3/表 4 为表 3，精简图 2/图 3 题注，新增表 5 并在表内与表后明确区分第 2 行 $\theta$ 均匀均值 $2^{-2.59}$ 验证与第 4 行 $\Omega_{K,18}$ 内精化值 $2^{-2.29}$ 验证，末句微调为自然过渡至第 4 章）。
- **微调 [04_rectangle_attack.md](04_rectangle_attack.md)**：将 `4.2.1` 标题调整为 `4.2.1 22 轮有效主密钥域与子密钥投影空间`，4.2 全节统一用 $\Omega_{K,22},\rho_{K,22}$ 区分第 3 章 $\Omega_{K,18}$；补充说明 $\Gamma_f$ 提前封装四轨迹自洽轮密钥及第 21 轮未知差分 $\eta_2$ 以支撑预先猜测；将末尾重复的 $r_\Omega$ 与 $Wl^{\mathrm{key}}=4$ 推导浓缩为 2 句对第 3 章表 4 主概率 $2^{-44.29}$ 在 $\Omega_{K,22}$ 上保持不变的衔接确认；核对 4.1、4.2.2 正文与表 6（SK 13 轮 $T\approx 2^{104.07},M\approx 2^{65.72}$；RK 22 轮 $T\le 2^{102.15},M\approx 2^{61.47}$）逐项一致。
- **同步台账 [figure_table_algorithm_inventory.md](figure_table_algorithm_inventory.md) 与本文件**：更新全稿表格映射为表 1–表 6（连续无空号），同步图 4/图 5 精简题注与无括号上标口径。

### 2026-12-26（更新 14）：阶段 B 完成——全稿去工程/代码口吻专项润色（方案 B2 + 2B + 3A + 4A）
- **修订 [03_boomerang_search.md](03_boomerang_search.md)**：删除本地路径 `Splight_H_RK_COPT/results/8-2-8_636`；清除算法 1 分支复用注释与脚本异常日志表述，凝练可满足性判定与终止条件说明；按 **2B** 删除表 3/4 重复的“验证状态”列并在表前统一说明；按 **4A** 将图 2/3 重编校验备注移入 HTML 注释；理顺 SK 4 轮测试、RK 18 轮聚类与缩减轮收口（清除遗留“跨段相关性”），并精简多余 `完整`。
- **修订 [04_rectangle_attack.md](04_rectangle_attack.md)**：按 **B2** 精炼 4.1/4.2 节时间与存储复杂度公式（收束基线方案为瓶颈直述、消除冗余抽象记账符号与 `不足 32 MB`，全部冻结数值保持不变）；清除 `释放`/`在线`/`工作空间`/`管理开销`/`访存` 等工程内存口吻；清理 4 处阶段 A 漏网词（`四条消息`/`投影`/`候选前缀`/`矩形信号模型`）；按 **3A** 删除“小规模真实 22 轮数值等价校验”单元测试腔；按 **4A** 将图 4/5 重编备注移入 HTML 注释；精简冗余 `完整`/`彻底`/`完全`/`全面`。
- **轻量对齐 [01_introduction.md](01_introduction.md)、[02_preliminaries.md](02_preliminaries.md)、[05_conclusion.md](05_conclusion.md) 与 [figure_table_algorithm_inventory.md](figure_table_algorithm_inventory.md)**：同步精简多余 `完整`/`彻底`/`全面`/`求解预算` 并更新表 3/4 规模（`5 × 4`、`5 × 2`）；严守冻结数值、`\lvert/\rvert` 与 23 条 `[@Key]` 顺序零变更。

### 2026-12-26（更新 13）：阶段 A 完成——82 项术语 100% 定案、全稿同步与冗余修饰语精简
- **全量定案 [`decisions/terminology_decisions.md`](../../decisions/terminology_decisions.md)**：全部 82 项专业术语锁定为 `🟢 已定案`（`⏳ 待裁定` 清零），完成 `优势度 h`、`有效部分子密钥候选`、3A（8 项自定义概念）与 3B（19 项工程/口语词）裁定；增补语言风格总则与第五节释义 12–13（含 4 轮模型“逐轮满足四状态异或为零”假设说明）。
- **同步全稿 `00_abstract.md`–`05_conclusion.md` 及台账**：落地全部阶段 A 定案术语（如“独立轨道”“全空间枚举”“密文侧单记录两步哈希匹配”“64 比特部分解密边界状态”“20 比特部分加密入口状态”“状态权重/状态侧 S 盒”“主密钥候选/反推/集合”“有序配对组合”“允许中间边界取多组不同差分带来的聚合效应”“明/密文端未知差分比特数”“全密钥空间平均概率下界”“分批局部计数”“同计数排序规则”等），同步中英文摘要、表 1/3/4/5、图 4/5 图注，并系统精简 `完备/完整/精确/无损/严格` 等冗余修饰语；不改动冻结数值及 23 条 `[@Key]` 引用顺序。

### 2026-12-26（更新 12）：建立唯一权威术语维护文件并同步第一、二类定案术语
- **新建 [`decisions/terminology_decisions.md`](../../decisions/terminology_decisions.md)**（并在 `terminology_and_scope.md` 第 4 节追加权威入口指引）：按第一类（36 项）、第二类（19 项）、第三类（27 项）完整建档，标明来源文献/DOI 与 11 条核心疑问详解。
- **同步正文 `01`–`05` 章与关联台账**：落地已定案的第一、二类术语（统一“活跃”“差分路径”“明文对”“明文结构”“排除约束”“马尔可夫/泊松”“中间连接部分无异或抵消”“共同活跃 S 盒的线性化建模”“具体差分候选”“存在可行解”“截断活跃位置”“预先猜测”“明/密文端截断差分”“确定性代数依赖关系”“逆向密钥编排推算次数”“随机置换概率”“有效主密钥差分对”）；`可实现（联合）前缀`、`排名过滤参数 h` 与全部第三类 27 项按边界暂不改动，`标准检验统计量 z=+1.31` 正文保持不加括号补充。

### 2026-12-25（更新 11）：建成自包含双语插图包 `Splight_paper_write/paper_figures/`
- **新建完全脱离外部路径的双语插图包 [`paper_figures/`](../../paper_figures/README.md)**：本地化全部 TikZ 依赖、冻结数据与 `tools/wire_audit.py`，通过 `config_lang.tex` 与 `common/paper_unified_styles.tex` 实现单一 `.tex` 源码切换 `ch`/`en`（`en` 模式不加载 `CJKutf8`，黑盒采用标题体 `10-round Boomerang Distinguisher` / `18-round Boomerang Distinguisher`）；图 1 保留无后缀通用 PDF 于 `pdf/`，图 2–图 5 输出至 `pdf/ch/` 与 `pdf/en/` 子目录。
- **全量独立编译与验收**：执行 `build.ps1 -Lang all` 一次生成全部 10 份 PDF，`wire_audit.py` 8/8 `PASS`（`intrusions=0`），目视检查英文版与中文抽检版全部通过；同步 `draft/figures/` 中 6 份无后缀 PDF（SHA-256 逐字节一致），更新迁移计划、插图清单与图表总台账；顺带将历史旧日志 3 处裸 `|` 统一为 `\lvert/\rvert`。

### 2026-12-25（更新 10）：在独立目录完成图 2–图 5 中文统一版重编、质检与入库
- **新建独立绘图任务目录 [`paper_zh_figures_20261225/`](../../../Splight算法绘图/Splight_FIG_tex/test_splight/splight_bd/paper_zh_figures_20261225/README.md)**：在不修改任何原有英文绘图目录（`xrright_trial/`、`rk18r_copt_20261221/`、`rk22r_copt_20261221/`、`sk13r_1-10-2_20261222/` 等）的前提下，统一重编图 2–图 5 中文版：列头/边界统一为轮号下标版（$Xl_i, Y_i, L_i, RK_i, A_i, Z_i, Xr_i$，图 5 密钥列头 $\Delta/\nabla RK_i$），行标改为 `i=0,...`，线性层算子改为花体 $\mathcal{L}$，图 2/3 图例汉化，图 4/5 中央黑盒改为纯中文“10 轮飞去来器区分器”与“18 轮飞去来器区分器”。
- **验证与入库**：4 份 PDF 全部通过 `wire_audit.py`（`PASS`, `intrusions=0`）与高分辨率渲染目视质检，已覆盖复制至 `draft/figures/`（SHA-256 逐字节一致）；同步清理 `03_boomerang_search.md` 与 `04_rectangle_attack.md` 4 处“后续步骤将同步重编为...”提示，更新 `draft/figures/README.md`（补入 SK 13 轮核对读数）、`paper_figures_migration_plan.md`（锁定目标自包含目录 `Splight_paper_write/paper_figures_zh/`）与 `figure_table_algorithm_inventory.md`。

### 2026-12-25（更新 9）：完成全稿符号与中文期刊规范精校、建立图表算法总台账与中文插图迁移计划
- **精校 `00_abstract.md`–`05_conclusion.md` 全部 6 份章节**：按冻结口径 A 精简版将中文正文、标题、表题与中文图注统一为“飞去来器”“矩形”（首次出现不附英文括号）；大幅拆分长分号句为句号短句；规范 **表 1–表 5**、**图 1–图 5** 中英文双语题注与正文呼应，规范 **算法 1** 编号与关键词大写；清理 `03/04` 章图注中旧版 `X_{r,\mathrm L}` / `图位` 残留，严守全稿 23 条 `[@Key]` 与 `06_references.md` 顺序不变。
- **新建台账**：[figure_table_algorithm_inventory.md](figure_table_algorithm_inventory.md)（含第 五 节“后续可选补充清单”）与 [paper_figures_migration_plan.md](../figures/paper_figures_migration_plan.md)；顺带修复 `draft_artifact/README.md` L35 末处裸竖线 `|`。

### 2026-12-24（更新 8）：完成第 2.1 节图 1（Splight 竖向纯黑白双子图）绘制、验收与入库
- **新建独立绘图工程 [`splight_structure_20261224/`](../../../Splight算法绘图/Splight_FIG_tex/test_splight/splight_bd/splight_structure_20261224/README.md)**：在不改动历史绘图文件的前提下，新建纯黑白无彩色格、无状态矩阵格的竖向轮函数与密钥编排 TikZ 源码、编译脚本 `build.ps1` 与单栏 `8.32 cm` 左右并排 QA 预览图；符号严格对齐第 2.1 节（$Xl_i, Xr_i, \mathcal{L}, RK_i, \operatorname{SHI}^2$；$k_0^{(i)}\ldots k_3^{(i)}, S_{\{3,7\}}, \operatorname{SHI}^1, c_i$ 与 $RK_i=k_0^{(i+1)}$ 提取）。
- **入库并同步台账**：将 `ch02_splight_round.pdf` 与 `ch02_splight_ks.pdf` 复制至 `draft/figures/`，更新 [02_preliminaries.md](02_preliminaries.md) 图位链接与双语图注草稿，同步更新 [figures/README.md](../figures/README.md) 与本文件。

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
  - 3.2 节 RK 18 轮彻底移除旧版 Gurobi 的 $r_{\mathrm{RK}}$ 占位段，写入 COPT-new 的两轮条件精确概率（$\bar r=1361/8192$、20 万次 MC 校验）、模 4 轨道无损枚举（$\lvert\Omega_{K,18}\rvert=2^{115},\,\rho_{K,18}=2^{-13}$、$r_{\mathrm{RK}}^{\Omega_K}=3347/16384\approx 2^{-2.29}$）、Z3 零截断外部段聚类（1 / 3 条，三模式收敛一致）以及三层 $P_{B,\mathrm{RK}}$ 口径（域内主值 $2^{-44.29}$、全空间下界 $2^{-57.29}$、搜索联合对照 $2^{-52.29}$）；
  - 更新 `ch03_rk_18r_8_2_8.pdf` 图位，并在 3.2 节末新增 SK/RK 最终概率汇总表。
- **更新 [04_rectangle_attack.md](04_rectangle_attack.md)**：
  - 4.1 节（SK 13 轮）切换至主概率 $P_{B,\mathrm{SK}}\approx 2^{-53.27}$ 与统一信号期望 $\mu_{\mathrm{SK}}=4$（$D\approx 2^{60.64}$、累计四元组 $2^{107.27}$、峰值存储 $2^{65.72}\text{ B}$、$h=24$ 时直接闭式原像恢复 $2^{104}$、Selçuk 成功率 $\approx 96.93\%$），并嵌入 [ch04_sk_13r_1_10_2.pdf](../figures/ch04_sk_13r_1_10_2.pdf) 图位；
  - 4.2 节（RK 22 轮）将轨道投影与原像计数升级为精确等式（$\lvert\Omega_{K,22}\rvert=2^{110}$、$N_G=2^{58}$、$N_{\Gamma_f}=3\cdot 2^{36}\approx 2^{37.58}$、$\lvert\mathcal K(g)\rvert\in[2^{51.95},2^{52.05}]$），切换至域内条件数据主概率 $P_{B,\mathrm{RK}}^{\Omega_K\text{-data}}\approx 2^{-44.29}$ 与统一信号期望 $\mu_{\mathrm{RK}}=4$（$D\approx 2^{55.15}$、$4D\approx 2^{57.15}$、$P_{S,\mathrm{RK}}\approx 97.70\%$、签名 $2^{94.73}$、四元组输出 $2^{83.88}$、明文筛选 $2^{104.29}$、原像验证 $2^{90}$、显式建表 $2^{125.73}<2^{128}$），加入双基准（$2^{128}$ 与同域穷举 $2^{110}$）收口，并嵌入 [ch04_rk_22r_2_18_2.pdf](../figures/ch04_rk_22r_2_18_2.pdf) 图位。
- **插图与辅助归档**：复制 `13r_sk_keyrecovery_1_10_2.pdf` 为 [ch04_sk_13r_1_10_2.pdf](../figures/ch04_sk_13r_1_10_2.pdf) 并登记至 [figures/README.md](../figures/README.md)；完成 3 份核心理论补充文档（`splight_key_schedule_orbit_properties.md`、`splight_em_connectivity_derivation_framework.md`、`boomerang_pb_composition_and_key_domain_theory.md`）及 SK 版本 B 未采纳对照归档。

### 2026-12-22：RK 路径切换至 COPT-new、清理旧 SK 14 轮残段与替换两张 RK 插图
- 在 `03_boomerang_search.md` 与 `04_rectangle_attack.md` 中将 RK 18/22 轮路径统一至 COPT-new，删除 `04_rectangle_attack.md` 残留旧 SK 14 轮正文及冗余副本 `04_rectangle_attack copy.md`。
- 替换 `ch03_rk_18r_8_2_8.pdf` 与 `ch04_rk_22r_2_18_2.pdf` 为 COPT `local` 新版。
