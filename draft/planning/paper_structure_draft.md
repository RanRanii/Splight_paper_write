# Splight 论文结构框架（讨论草案）

- 状态：**讨论草案，待作者确认**；不是最终冻结版。
- 建立日期：2026-10-22（Asia/Shanghai）。
- 当前仓库：`RanRanii/Splight_paper_write`。
- 适用范围：论文主章、可选附录、章节职责与材料去向；不包含完整章节正文。
- 工作区事实：当前目标仓库尚未包含 `draft/` 下的旧稿和 V2 章节。本文件依据的外部 V2 材料位于 `E:\Codex_project\Feistel-Boomerang自动化搜索\Test\paper_write`，迁移索引会逐项登记；不得把外部路径当作当前仓库已存在的文件。

## 0. 路径口径与设计原则

### 0.1 路径标记

| 标记 | 实际根目录 | 用途 |
|---|---|---|
| `[CUR]` | `E:\Codex_project\Splight_研究辅助\Splight_paper_write` | 当前写作仓库中的规范、审计与新建规划文件 |
| `[SRC]` | `E:\Codex_project\Feistel-Boomerang自动化搜索\Test\paper_write` | 旧稿、V2 章节、结果索引、文献与规划材料 |

表中路径均为相对路径。`[SRC]` 文件目前只存在于外部源仓库；迁移到当前仓库前，写作任务须先由作者批准文件迁入范围。

### 0.2 设计原则

1. **五章结构是当前工作方案，不是最终裁决。** 章数、标题和顺序仍可调整；最终版本以作者确认后的独立框架文件为准。
2. **研究对象固定。** 本文研究 Splight 飞去来器区分器的自动化搜索与分析，不把区分器搜索结果写成已完成的密钥恢复攻击。
3. **职责分离。** 第 2 章交代算法背景与已有工作；第 3 章集中搜索、实例化、验证和概率方法；第 4 章呈现结果与证据；第 5 章讨论适用范围、限制和结论。
4. **方法不重复推导。** 通用模型和第 3 章的 SK/RK 约束只在第 3 章定义；第 4 章直接引用，不重复建模。
5. **结果章不等于结论审批。** 结果表、图和概率分析的编排位置不代表作者已批准其中任何实验结论。
6. **证据分层。** 模型可行性、单侧 `SAT`/replay、局部 `full` 验证、统计观测分别登记；`UNKNOWN`、`TIMEOUT` 不外推为成功或失败。
7. **概率边界后置确认。** 模型端点、Monte Carlo 分量和组合指标的含义由作者后续确认；本框架只规定呈现位置与需保留的限制。
8. **搜索模型保持冻结口径。** 两阶段框架与固定 `6:3:6` 权重来自 `[CUR] decisions/search_model_specification.md`，不在本章节草案中改写。

### 0.3 五章工作版总览

| 章 | 拟定标题 | 核心职责 | 主要输入 |
|---|---|---|---|
| 1 | 引言 | 背景、问题、目标、贡献边界与全文导航 | 旧稿第 1 章、作者确认的研究定位 |
| 2 | 预备知识与相关工作 | Splight 结构、Boomerang/Rectangle 基础、已有搜索与通用密钥恢复工作 | V2 第 2 章、文献目录、密钥恢复规范 |
| 3 | Splight 飞去来器区分器 | 两阶段模型、具体实例化、`upper/lower/full` 验证及概率方法 | 冻结搜索规范、V2 第 3 章 |
| 4 | 搜索结果与验证分析 | SK/RK 代表结果、结构观察、证据与概率分析 | V2 第 4、5 章、结果题录、claim maps |
| 5 | 讨论与结论 | 综合解释、适用范围、限制、贡献总结与后续工作 | V2 第 6、7 章、待办登记 |
| 附录 | 可选补充材料 | 实现、未决案例、复现参数、版本差异 | V2 附录 A–D |

备选安排：若作者希望保持“SK 与 RK 各自独立成章”，可把第 4 章拆成两章，形成六章正文；该方案会改变全文章节编号，当前不采用为默认工作版。

## 1. 第 1 章：引言

**本章目的与问题。** 说明研究背景、Splight 的实现版本限定、自动化搜索所解决的问题、已有方法的不足及本文定位。需要回答：为什么研究 Splight；为何采用截断—具体两级搜索与分层验证；本文可主张和不可主张什么；后续各章如何组织。

| 小节 | 目的与需要回答的问题 | 拟定内容概要 | 材料、图表、公式与证据 | 衔接与去重 | 待作者确认 |
|---|---|---|---|---|---|
| 1.1 研究背景与问题 | 为什么飞去来器自动搜索对 Splight 有意义 | 轻量级分组密码、Boomerang/Rectangle 背景、自动化搜索与真实性验证的必要性 | `[SRC] draft/manuscript_v2/chapters/01_introduction.md` §1.1；文献目录 | 为 1.2 引出研究对象；不在引言展开模型细节 | 背景篇幅与近邻工作覆盖范围 |
| 1.2 分析对象、版本限定与研究问题 | 研究对象是什么，结论适用于哪个实现 | Splight 参数、实现版本限定、Q1–Q5 研究问题 | 同章 §1.2；`[SRC] profile_freeze/SPLIGHT_PROFILE_FREEZE_v1.md`；`[CUR] decisions/terminology_and_scope.md` | 将版本差异留给第 5 章展开；此处只建立范围 | 正式出版规范未取得时采用何种限定措辞 |
| 1.3 主要工作与贡献边界 | 本文实际完成了什么 | 候选贡献：Splight 适配、SK/RK 搜索结果、结构观察、分层证据；明确不主张通用理论首创或完整攻击 | 同章 §1.3；`[SRC] draft/planning/g3c_final_paper_structure.md` §1–§2 | 详细证据放第 4 章；限制放第 5 章 | 最终贡献数量、顺序和是否存在“方法贡献”表述 |
| 1.4 论文组织 | 为读者建立章节地图 | 五章职责与附录入口 | 本文件第 0.3 节 | 与最终章号同步；不得继续引用旧七章编号 | 五章是否最终采用 |

**本章来源路径。** `[SRC] draft/manuscript_v2/chapters/01_introduction.md`；`[SRC] draft/manuscript_v2/chapters/00_abstract.md`（只用于核对既有措辞，摘要待全文定稿后重写）；`[SRC] draft/literature/verified_bibliography.md`；`[SRC] profile_freeze/SPLIGHT_PROFILE_FREEZE_v1.md`；`[CUR] decisions/terminology_and_scope.md`。

**衔接与去重。** 第 1 章只提出问题与边界，不提前展开三段式公式、SK/RK 约束或验证等级表。旧稿第 1 章“贡献二/三”的结构观察应压缩为候选贡献，具体位置、权重和证据统一放第 4 章。

## 2. 第 2 章：预备知识与相关工作

**本章目的与问题。** 使读者不依赖旧稿即可理解 Splight 的状态、轮函数、密钥编排与差分符号，并明确哪些方法来自已有文献、哪些是本文的 Splight 适配。需要回答：Splight 如何运算；Boomerang 与 Rectangle 如何组织上下路径；通用密钥恢复框架提供什么；本文相对最近邻工作的增量在哪里。

| 小节 | 目的与需要回答的问题 | 拟定内容概要 | 材料、图表、公式与证据 | 衔接与去重 | 待作者确认 |
|---|---|---|---|---|---|
| 2.1 算法参数、状态表示与版本 | Splight 由哪些参数和状态约定构成 | 64 bit 分组、128 bit 主密钥、32 轮；左右分支、nibble 与位序；实现版本与出版规格的区分 | V2 第 2 章 §2.1 与式 (2.1)–(2.2)；`[SRC] draft/latex_preview/figures/fig_2_1_splight_round.pdf`；附录 D | 版本差异的完整证据移第 5.3 节；此处只定义使用范围 | 出版规范取得后是否更新参数/轮常数说明 |
| 2.2 轮函数与线性层 | 一轮运算如何传播状态差分 | 第一层 S 盒、线性层、轮密钥异或、第二层 S 盒、分支交换；`Xl/Xr` 记号 | V2 式 (2.3)–(2.4)；`[SRC] draft/manuscript_v2/NOTATION_STANDARD.md` §2–§5；图 2.1 | 只讲密码结构，不讲 MILP 变量；模型放到第 3.2 节 | 中间变量命名是否采用旧稿 `Y/P/A/Z` |
| 2.3 密钥编排、轮密钥与四密钥记号 | 轮密钥如何由主密钥导出，相关密钥四元组如何表示 | 四分支广义 Feistel、key-core、轮常数、轮密钥索引；`K00/K10/K01/K11` 或统一四主密钥记号 | V2 式 (2.5)–(2.7)、(2.13)；图 2.2；`[CUR] decisions/key_recovery_notation_and_generic_strategy.md` §2 | 不在此展开 SK/RK 搜索约束；第 3.2–3.3 节使用这些定义 | 四相关密钥记号在全文统一采用哪一种写法 |
| 2.4 差分传播、权重与三段式 Boomerang | 区分器概率与搜索目标分别是什么 | DDT、局部转移权重、characteristic 与 differential 的区分；$E=E_1\circ E_m\circ E_0$；$p^2\eta_mq^2$ 的组合边界 | V2 式 (2.8)–(2.12)；V2 第 2 章 §2.4；`[CUR] decisions/search_model_specification.md` §1、§3 | 模型定义留给第 3 章；此处只建立术语与概率层级 | `CAS` 仅作为记号出现时采用何表述；$\eta_m$ 定义是否冻结 |
| 2.5 相关工作 | 已有方法各覆盖什么，本文增量是什么 | 2.5.1 Boomerang/Rectangle 与 BCT/FBCT；2.5.2 自动化与截断—具体搜索；2.5.3 通用密钥恢复框架；2.5.4 SAT/SMT 与验证；2.5.5 Splight 当前研究定位 | V2 第 2 章 §2.5；`[SRC] draft/literature/verified_bibliography.md`；`[SRC] draft/literature/prior_work_comparison_matrix.md`；`[CUR] decisions/key_recovery_notation_and_generic_strategy.md` §6 | 不把文献 11/14 的框架写成本文新方法；不选第 6 节 A/B/C 候选稿 | 相关工作最终采用 Rectangle、Boomerang 或融合候选中的哪一版；文献 11/14 编号是否保持 |
| 2.5.1 Boomerang、Rectangle、BCT 与 FBCT | 中间连接为什么不能只用活动计数替代 | 经典概率组合、BCT/FBCT、中间连接的多轮依赖与概率限制 | 文献目录 WAGNER99、CID18、BHLM20、KT22；V2 §2.5.1–2.5.2 | 与 2.4 分工：定义在 2.4，文献评价在 2.5.1 | 是否保留 BCT 公式级介绍或仅保留概念 |
| 2.5.2 自动化与截断—具体搜索 | 哪些搜索构件已有先例 | MILP、Feistel 三段式、截断到具体、动态活跃与其他改进 | 文献目录 MWGP12、DDV20、HNE22、ZTX25、WZZSHW26；V2 §2.5.3 | 与第 3 章模型描述分开；只在文献层说明来源 | 是否把动态权重列为本文未采用的替代方案 |
| 2.5.3 通用密钥恢复框架 | 密钥恢复在本文中的文献位置是什么 | [11] 的 Rectangle 通用框架；[14] 的 Rectangle/Boomerang 对应框架；本文不提出新框架 | `[CUR] decisions/key_recovery_notation_and_generic_strategy.md` §4–§6；文献 11、14 | 细节保留在第 6 节候选稿，正文只选一版；不得写成已完成的 Splight 密钥恢复 | 最终选用 A/B/C 哪一版；是否只保留一段融合概述 |
| 2.5.4 SAT/SMT、具体见证与证据边界 | 为什么模型可行不等于真实实现 | SAT/CNF、密钥条件、参考实现 replay；存在性与统计证据的区别 | 文献目录 SRB21、NGJE25；V2 §2.5.5；`[SRC] draft/results_data/quartet_verification_table.md` | 方法定义放第 3.4 节；这里只做文献比较 | 是否在相关工作展开 full-scope 的 E4/E5 术语 |
| 2.5.5 Splight 已有分析与本文定位 | 本文相对 Splight 文献的边界 | 设计论文参数、实现版本差异、当前未核验事项；明确方法适配而非通用首创 | V2 §2.5.6；`[SRC] profile_freeze/SPLIGHT_PROFILE_FREEZE_v1.md`；`[CUR] audit/phase1_source_inventory.md` | 把“未发现公开分析”限定为检索范围；详细版本争议移第 5 章 | 如何表述“未发现其他 Splight 分析”的检索边界 |

**本章来源路径。** `[SRC] draft/manuscript_v2/chapters/02_preliminaries_related_work.md`；`[SRC] draft/manuscript_v2/NOTATION_STANDARD.md`；`[SRC] draft/manuscript_v2/equation_map.md` §2；`[SRC] draft/latex_preview/figures/fig_2_1_splight_round.pdf`；`[SRC] draft/latex_preview/figures/fig_2_2_splight_ks.pdf`；`[SRC] draft/literature/verified_bibliography.md`；`[SRC] draft/literature/prior_work_comparison_matrix.md`；`[CUR] decisions/search_model_specification.md`；`[CUR] decisions/key_recovery_notation_and_generic_strategy.md`；`[CUR] audit/phase1_source_inventory.md`。

**衔接、合并与移出。** 第 2 章只定义密码算法、通用理论与文献定位。第 3 章拥有搜索变量、MILP 约束、目标函数、候选枚举、验证与概率方法；第 4 章拥有具体结果。旧稿第 3 章中的轮函数和密钥编排定义回迁到 2.2–2.3，旧第 3 章的模型部分留在新的第 3 章。相关工作不得使用第 6 节未选定的候选段落作为“已定稿”。

**本章待作者决定的问题。** 第 2 章的篇幅与公式深度；是否保留四相关密钥公式还是采用更简短的主密钥差分记号；BCT/FBCT 的理论展开程度；相关工作采用哪一候选版本；密钥恢复框架是否进入正文或仅作为未来工作背景。

## 3. 第 3 章：Splight 飞去来器区分器

**本章目的与问题。** 把冻结的两阶段搜索模型、具体路径实例化、验证范围和概率方法组织成一套可写清楚的方法章。需要回答：怎样把 Splight 结构变成截断差分搜索；怎样固定活动模式并实例化位级差分；怎样定义 `upper`、`lower`、`full`；哪些结论属于模型、哪些属于真实验证或统计观测。

| 小节 | 目的与需要回答的问题 | 拟定内容概要 | 材料、图表、公式与证据 | 衔接与去重 | 待作者确认 |
|---|---|---|---|---|---|
| 3.1 两阶段搜索与证据总览 | 全文的方法主线是什么 | 阶段一截断搜索、阶段二具体差分实例化与验证；固定 $6:3:6$；从候选到证据的流程示意图或文字图 | `[CUR] decisions/search_model_specification.md` §1、§4–§5；`[SRC] draft/manuscript_v2/chapters/03_search_validation_framework.md` §3.1；V2 式 (3.1)–(3.4) | 接第 2 章的三段式与差分定义；不重复算法背景 | 是否用流程图，图号与篇幅待定 |
| 3.2 截断差分搜索模型 | 如何以活动变量筛选结构候选 | 活动变量、三段轮号、外部允许抵消与中间共同活跃传播；SK/RK 目标函数 | 冻结规范 §3；V2 §3.2、§3.3、§3.4；式 (3.5)–(3.20) | 与第 2 章 DDT/三段定义衔接；所有模型集中于此 | 旧稿的 `CAS`、`s_i`、`common active S-box` 用词是否统一 |
| 3.2.1 状态活动与传播约束 | 截断层如何表示 S 盒活跃 | 两层 S 盒活动、线性层、轮连接、非平凡性与 XOR 模板 | V2 式 (3.5)–(3.12)；`[SRC] draft/manuscript_v2/NOTATION_STANDARD.md` §7 | 第 2 章只定义轮函数；这里定义模型变量 | 无抵消模板是否在正文展开到公式级 |
| 3.2.2 相关密钥密钥编排与互斥约束 | 为什么 RK 不是把子密钥当自由变量 | 全局密钥状态、轮密钥抽取、key-core 活动、中间密钥侧互斥 | 冻结规范 §2.3、§3.2；V2 式 (3.13)–(3.15)；(2.5)–(2.7)、(2.13) | 不在第 4 章重复密钥编排推导 | 代码中 `ks_common` 冗余项是否在正文只作注释 |
| 3.2.3 截断目标函数与 $6:3:6$ | 搜索目标到底优化什么 | 单密钥和相关密钥目标；状态侧/密钥侧计费范围；$w_0,w_m,w_1=(6,3,6)$ | 冻结规范 §3.3；V2 §3.4、式 (3.18)–(3.20) | 与第 4 章结果表分开；目标是活动加权，不是概率 | 是否把权重定义放在 3.2.3 或 3.1 |
| 3.3 具体差分路径实例化 | 截断活动如何变成具体差分 | 固定零/非零模式、DDT 约束、上下路径的具体目标、$W_u/W_l$ | 冻结规范 §4；V2 §3.5–§3.6、式 (3.21)–(3.27) | 第 4 章只引用得到的权重与路径 | 是否展示完整 DDT 约束组，或只给摘要 |
| 3.3.1 具体目标与候选枚举 | 如何避免重复候选 | 具体路径权重、完整赋值排除、候选签名与继续搜索 | V2 §3.5–§3.6；`[SRC] draft/manuscript_v2/equation_map.md` §3；附录 A | 实现细节放附录 A；正文保留逻辑 | no-good 的实现细节是否正文说明 |
| 3.4 `upper`、`lower` 与 `full` 验证 | 怎样界定真实可实现性与候选淘汰 | 先固定活动模式和外部路径；`upper/lower` 单侧；`full` 联合范围；状态语义 | `[CUR]` 冻结规范 §4–§5；V2 §3.7、式 (3.28)–(3.30)；`[SRC] draft/results_data/quartet_verification_table.md` | 不把 `full` 写成第三阶段；结果证据回第 4 章 | 是否使用 `full-span` 英文术语或统一中文“全区间验证” |
| 3.5 概率估计与解释边界 | 理论概率、模型端点和实验统计如何区分 | characteristic 概率、differential/中间连接、Monte Carlo 分量和启发式组合 | V2 §3.8、式 (3.31)–(3.34)；文献目录 WAGNER99、CID18、BHLM20、KT22；`[SRC] draft/results_data/probability_tables.md` | 作为区分器分析补充，不独立成概率理论章 | 是否保留 $p^2\eta_mq^2$ 记号；理论概率是否有足够材料 |
| 3.6 整体伪算法与实现边界 | 如何让读者理解流程而不陷入代码 | 冻结规范的搜索伪算法；说明实例化约束、命令、代码和内部路径不进入正文 | `[CUR] decisions/search_model_specification.md` §5–§6；附录 A | 与第 4 章结果衔接；不重复结果表 | 伪算法是否保留 `full` 分支，或只用文字说明 |

**本章来源路径。** `[CUR] decisions/search_model_specification.md`；`[CUR] decisions/terminology_and_scope.md` §9–§11；`[SRC] draft/manuscript_v2/chapters/03_search_validation_framework.md`；`[SRC] draft/manuscript_v2/equation_map.md` §3；`[SRC] draft/manuscript_v2/NOTATION_STANDARD.md`；`[SRC] draft/results_data/quartet_verification_table.md`；`[SRC] draft/results_data/probability_tables.md`；`[SRC] draft/appendices/appendix_a_implementation.md`。

**衔接、合并与移出。** 本章吸收旧稿第 3 章以及旧第 4、5 章中的模型约束。第 4 章不得重新定义 $r_0,r_m,r_1$、活动变量、DDT 权重、目标函数或验证范围。旧稿第 3 章中的概率方法保留在 3.5，但理论概率的未决部分不得写成已证明结论。附录 A 只收实现映射、API、签名和编码细节，不收核心数学定义。

**本章待作者决定的问题。** 第 3 章是否保留全部 34 条编号公式；是否采用“截断搜索与验证框架”或“Splight 飞去来器区分器”的章名；`CAS` 术语是否仅在公式中保留；概率方法需要写到公式级还是文字级；伪算法是否画成图。

## 4. 第 4 章：搜索结果与验证分析

**本章目的与问题。** 分别呈现单密钥与相关密钥环境下的主要搜索结果，并回答：固定 `6:3:6` 和结果选择口径下有哪些代表案例；代表性路径的结构和权重是什么；单侧、局部与全区间验证各支持什么；概率观测能说到哪里。

> **状态声明。** 本章的表格安排、代表案例和图位只是结构规划。任何实验结论、概率解释、验证范围争议或结果意义均标记为“待作者确认”，并链接到原始记录与审计材料。

当前仓库可直接打开的历史证据入口：[phase1_source_inventory.md](../../audit/phase1_source_inventory.md)。外部源仓库的结果映射入口为 `[SRC] draft/results_data/result_source_map.md`、`probability_tables.md` 与 `quartet_verification_table.md`；迁入当前仓库后方可改为仓库内链接。

| 小节 | 目的与需要回答的问题 | 拟定内容概要 | 材料、图表、公式与证据 | 衔接与去重 | 待作者确认 |
|---|---|---|---|---|---|
| 4.1 结果报告口径与证据等级 | 读者如何比较 SK/RK 结果而不混淆数值 | 统一说明筛选口径、$W_u/W_l$、共同活跃计数、E2–E5、模型指数不是概率界；说明未决案例不参与成功排序 | V2 第 4 章 §4.1、第 5 章 §5.1；`[CUR] audit/phase1_source_inventory.md`；`[SRC] draft/results_data/probability_tables.md`；`[SRC] draft/results_data/quartet_verification_table.md` | 作为全章共同导引；不在 SK/RK 各自小节重复定义 E 等级 | 是否保留 E0–E5 编号；模型指数是否只在附录说明 |
| 4.2 单密钥主要结果 | SK 搜索得到了哪些代表案例 | 10 轮工作主结果 `3-4-3_636` 的单侧 `SAT`/replay、$W_u=W_l=12$、共同活跃计数 4、概率分量；7–10 轮代表表 | V2 第 4 章 §4.2–§4.4；表 4.1、表 4.2；图 4.1；`[SRC] draft/results_data/sk_search_table.md`；`[SRC] draft/results_data/sk_chapter_claim_map.md` | 与其他 SK 配置只作对照；10 轮主结果按作者已确认的主要配置处理 | 是否将 8 组表全部保留，或只保留 10 轮主结果加少量对照 |
| 4.2.1 `3-4-3_636` 代表路径 | 10 轮代表性区分器的结构是什么 | 三段划分、端点差分、两侧权重分布、中间共同活跃位置、图 4.1 | V2 §4.3；式 (4.1)–(4.2)；图 4.1；`[SRC] draft/results_data/sk_chapter_claim_map.md`；`[CUR] audit/phase1_source_inventory.md` | 图只表示活动结构；不写成为 `full` 已验证 | 图 4.1 的最终标题、图注与路径引用机制 |
| 4.2.2 SK 结构观察与其他配置 | 不同轮数/配置的活动分布有什么差异 | 逐轮共同活跃位置、10 轮配置对照；相同计数不表示相同分布；不推断稳定性或最优性 | V2 §4.4、表 4.2；`[SRC] draft/results_data/sk_search_table.md` | 与代表路径分开，不把所有配置并列成主结果 | 4.2.2 是否独立成节，或并入 4.2 |
| 4.2.3 单密钥概率与验证 | 现有统计和验证能支持哪些话 | 单次分量抽样、组合指标边界；E2 不是 quartet；未完成的更高范围验证 | V2 §4.5–§4.6；`[SRC] draft/results_data/probability_tables.md`；`[SRC] draft/results_data/quartet_verification_table.md`；`[CUR] audit/phase1_source_inventory.md` | 与 RK 概率分节；概率方法定义回 3.5 | 是否在正文展示具体 seed/样本量，还是移附录 C |
| 4.3 相关密钥主要结果 | RK 搜索得到了哪些代表案例和证据 | 18 轮工作主结果 `8-2-8_636` 的单侧 `SAT`/replay、$W_u=8,W_l=18$、共同活跃计数 2、中间段 E4、全区间超时；16–19 轮代表表 | V2 第 5 章 §5.1–§5.4；表 5.1、表 5.2；图 5.1；`[SRC] draft/results_data/rk_search_table.md`；`[SRC] draft/results_data/rk_chapter_claim_map.md` | 不在本章重复密钥编排建模；只引用第 3 章 | 是否把 17 组表放进正文，或保留主结果+汇总 |
| 4.3.1 `8-2-8_636` 代表路径与密钥编排影响 | 相关密钥路径为何体现真实密钥编排 | 三段划分、端点差分、四相关主密钥差分、状态/密钥权重分项、第二层 S 盒抵消与单独激活 | V2 §5.3–§5.4；式 (5.1)–(5.4)；图 5.1；`[SRC] draft/results_data/rk_chapter_claim_map.md`；`[CUR] decisions/search_model_specification.md` §2.3 | 结构观察归本节；模型公式留第 3 章 | 是否保留具体十六进制差分与逐轮位置，或移附录 C |
| 4.3.2 RK 验证证据与未决状态 | 18 轮记录究竟验证到哪里 | `upper/lower` 单侧见证、中间局部 2 轮 `SAT/PASS`、全区间 `TIMEOUT/unknown`；不把局部外推全区间 | V2 §5.5；`[SRC] draft/results_data/quartet_verification_table.md`；`[CUR] audit/phase1_source_inventory.md`；`[SRC] draft/planning/spm/spm05b_p5_pending_registry.md` R17 | 与 4.3.1 结构图分开；图注不得写成 full 已验证 | `full` 固定条件与 6 轮/18 轮口径是否需作者裁定（R17） |
| 4.3.3 RK 概率与未决案例 | 分量实验和未决记录怎么呈现 | 四组概率记录、跳过分量、seed/样本边界；10 个未决案例只作分类摘要，明细入附录 B | V2 §5.6；`[SRC] draft/results_data/probability_tables.md`；`[SRC] draft/results_data/rk_search_table.md`；附录 B | 与 SK 概率共享 3.5 方法、不共享数值；未决不排入成功表 | 历史 RK 概率记录和版本差异是否进入正文 |
| 4.4 综合对照与待确认结果边界 | SK 与 RK 能比较到什么程度 | 只比较结构/流程/证据层级；不直接比较模型指数和攻击效率；汇总待裁决项 | `[CUR] audit/phase1_source_inventory.md`；`[CUR] decisions/terminology_and_scope.md` §12；V2 第 6 章 §6.1–§6.2 | 把重复的限制讨论留给第 5 章；本章做结果层小结 | 是否设置独立的“跨环境比较”小节 |

**本章来源路径。** `[SRC] draft/manuscript_v2/chapters/04_sk_boomerang.md`；`[SRC] draft/manuscript_v2/chapters/05_rk_boomerang.md`；`[SRC] draft/results_data/sk_search_table.md`；`[SRC] draft/results_data/rk_search_table.md`；`[SRC] draft/results_data/sk_chapter_claim_map.md`；`[SRC] draft/results_data/rk_chapter_claim_map.md`；`[SRC] draft/results_data/result_source_map.md`；`[SRC] draft/results_data/probability_tables.md`；`[SRC] draft/results_data/quartet_verification_table.md`；`[SRC] draft/latex_preview/figures/fig_4_1_sk_10r.pdf`；`[SRC] draft/latex_preview/figures/fig_5_1_rk_18r.pdf`；`[CUR] audit/phase1_source_inventory.md`；`[CUR] decisions/terminology_and_scope.md` §12；`[SRC] draft/planning/spm/spm05b_p5_pending_registry.md`。

**衔接、合并与移出。** 4.2/4.3 的主结果分别围绕 `3-4-3_636` 与 `8-2-8_636` 组织，其他配置只作结构对照。概率与验证的具体方法回到 3.4–3.5；跨环境的宽泛限制回到 5.2–5.4。旧稿第 4、5 章中的模型公式已在 V2 被移出，本框架不把它们重新搬回结果章。

**本章待作者决定的问题。** 结果表是否保留全部代表集合还是只保留主结果；图 4.1/5.1 的最终图注与放置；单侧/局部/全区间证据是否使用表格；18 轮全区间超时与 lower 固定条件过滤的表述（R17）；概率分量是否在正文展示；历史 13/24 例与当前主表规模如何说明。

## 5. 第 5 章：讨论与结论

**本章目的与问题。** 解释第 3、4 章结果能支持什么，哪些仍是模型推断、实现观测或未决问题。需要回答：Splight 适配的价值在哪里；验证和概率的边界是什么；实现版本与复现性限制如何影响结论；哪些方向留在未来工作。

| 小节 | 目的与需要回答的问题 | 拟定内容概要 | 材料、图表、公式与证据 | 衔接与去重 | 待作者确认 |
|---|---|---|---|---|---|
| 5.1 主要发现与贡献 | 本文相较已有工作新增了什么 | 适配性、SK/RK 代表结果、密钥编排影响、分层证据；明确不主张通用搜索理论或已完成攻击 | V2 第 6 章 §6.1；第 7 章前半；`[SRC] draft/planning/g3c_final_paper_structure.md` §1–§2 | 不重复第 4 章数值；只解释其意义 | 最终贡献条目与“方法适配”措辞 |
| 5.2 概率与验证证据的边界 | 哪些结论可由 SAT、回放、Monte Carlo 支持 | 概率层级、启发式端点、分量组合、E3/E4/E5 不可比较；无法推出的攻击优势 | V2 第 6 章 §6.2；`[CUR] audit/phase1_source_inventory.md`；`[SRC] draft/results_data/probability_tables.md`；`[SRC] draft/results_data/quartet_verification_table.md` | 方法定义回第 3.4–3.5；结果数值回第 4 章 | `p^2η_mq^2` 的解释与 RK 独立性问题 |
| 5.3 实现版本、复现条件与来源限制 | 本文结果属于哪个 Splight 实现 | Profile 冻结、正式出版规格差异、历史环境缺口、参考实现出处；可复现的边界 | V2 第 6 章 §6.3；`[SRC] profile_freeze/SPLIGHT_PROFILE_FREEZE_v1.md`；附录 C、D；`[CUR] audit/phase1_source_inventory.md` | 版本细节从第 2 章移入；第 4 章只引用 | 正式出版规格未取得时如何限定摘要与结论 |
| 5.4 局限性、未决事项与后续方向 | 哪些问题不能在本稿关闭 | S3 约束完备性、概率模型、四执行范围、历史版本身份、PK 恢复复杂度、图示依赖等 | V2 第 6 章 §6.4；`[SRC] draft/planning/spm/spm05b_p5_pending_registry.md`；`[CUR] decisions/search_model_specification.md` §8 | 将各章重复限制集中；不把未决项目写成研究结论 | 是否在正文列出全部未决项，或只保留代表性限制 |
| 5.5 结论 | 用一段话回答研究问题 | 总结两阶段搜索、两类环境结果、验证范围；明确后续独立攻击分析不在本稿完成范围 | V2 第 7 章；本框架第 1–4 章结论 | 不增加新数据；不把附录或未来工作搬入结论 | 结论是否提及后续密钥恢复方向，以及措辞强度 |

**本章来源路径。** `[SRC] draft/manuscript_v2/chapters/06_discussion_limitations.md`；`[SRC] draft/manuscript_v2/chapters/07_conclusion.md`；`[SRC] profile_freeze/SPLIGHT_PROFILE_FREEZE_v1.md`；`[SRC] draft/manuscript_v2/appendices/appendix_c_reproducibility.md`；`[SRC] draft/manuscript_v2/appendices/appendix_d_specification.md`；`[SRC] draft/planning/spm/spm05b_p5_pending_registry.md`；`[CUR] audit/phase1_source_inventory.md`；`[CUR] decisions/search_model_specification.md` §8。

**衔接、合并与移出。** 第 5 章只综合，不重复第 3 章模型和第 4 章表格。旧第 6 章“讨论与局限性”与旧第 7 章“结论”合并。密钥恢复保留为后续研究或相关工作背景，不新增独立攻击章节；其最终候选写法仍待作者选择。

**本章待作者决定的问题。** 结论是否明确写出“未来可研究密钥恢复”而非仅写“未完成”；概率限制的详细程度；正式版本一致性与本地 Profile 的措辞；是否把未决项集中成表。

## 6. 附录（可选补充部分）

附录不计入五章正文；是否保留、合并或精简由作者决定。当前建议保留四类材料：

| 附录 | 拟定内容 | 与正文关系 | 来源路径 | 待确认 |
|---|---|---|---|---|
| A 实现接口与搜索模板 | 状态变量、约束映射、候选签名、搜索主控、SK/RK 实现差异和证据边界 | 第 3 章遇到程序细节时引用；不代替数学模型 | `[SRC] draft/manuscript_v2/appendices/appendix_a_implementation.md` | 是否公开全部模板与 no-good 细节 |
| B 相关密钥未决案例 | 逐例未决状态、失败原因、仅有截断候选的情形 | 第 4.3.3 节只保留分类摘要，明细入此 | `[SRC] draft/manuscript_v2/appendices/appendix_b_unresolved_rk.md`；`[SRC] draft/results_data/rk_search_table.md` §2 | 未决案例是否需要全部保留 |
| C 参数、逐轮路径与复现 | 实验参数、种子、路径、概率记录、环境与来源限制 | 为第 4 章结果和第 5.3 节提供复现入口 | `[SRC] draft/manuscript_v2/appendices/appendix_c_reproducibility.md` | 历史概率记录与 fallback 是否进入附录 |
| D 算法规格与版本限定 | S 盒、轮常数、密钥编排、输出交换、参考实现差异 | 支撑第 2.1 节与第 5.3 节的实现版本限定 | `[SRC] draft/manuscript_v2/appendices/appendix_d_specification.md` | 正式 IEEE 规格取得后是否替换/补充 |

**附录来源路径。** `[SRC] draft/manuscript_v2/appendices/appendix_a_implementation.md`；`[SRC] draft/manuscript_v2/appendices/appendix_b_unresolved_rk.md`；`[SRC] draft/manuscript_v2/appendices/appendix_c_reproducibility.md`；`[SRC] draft/manuscript_v2/appendices/appendix_d_specification.md`；`[SRC] draft/latex_preview/scripts/figure_inserts.py`（只登记图注来源，本次不修改）。

## 7. 全局重复与合并清单

| 内容 | 保留位置 | 其他位置处理 |
|---|---|---|
| Splight 参数、轮函数、密钥编排 | 2.1–2.3 | 第 3 章只引用；第 4 章不再重述 |
| 三段式 $E_0/E_m/E_1$、Boomerang 概率 | 2.4；模型展开在 3.1–3.2 | 第 4 章只引用；第 5 章只解释限制 |
| SK/RK MILP 约束、目标函数、轮偏移 | 3.2–3.3 | 第 4 章不重复公式；附录 A 只收实现映射 |
| `upper/lower/full`、SAT/replay、E2/E4/E5 | 3.4 | 第 4 章呈证据结果；第 5 章讨论边界 |
| 概率定义与组合边界 | 2.4 的术语、3.5 的方法、5.2 的解释 | 第 4 章只列观测；附录 C 收参数 |
| 实现版本、正式规范差异 | 2.1 的限定、5.3 的讨论、附录 D 的明细 | 引言只提前说明研究对象 |
| 未决案例 | 4.3.3 的摘要、附录 B 的明细 | 不放进主结果表或概率排名 |

## 8. 尚待作者决定的结构问题

1. 是否采用当前五章工作版，还是把 SK/RK 结果拆成两个正文主章；若拆分，章号与交叉引用需整体更新。
2. 第 3 章保留哪些公式层级：全部 34 条编号公式、压缩后的核心公式，或正文摘要加附录详表。
3. 第 2 章相关工作的最终写法：Rectangle 专项、Boomerang 专项、融合概述三选一；在作者确认前统一保持待定。
4. 是否在正文保留 7–10 轮 SK 的 8 组结果表，以及 16–19 轮 RK 的 17 组结果表；还是只保留两个代表案例加汇总。
5. 图 4.1、图 5.1 的最终图名、图注、引用机制，以及是否把 `full` 的未决范围直接画入图。
6. 概率分量和 E3 证据是否进入正文主表，还是全部移入附录 C，仅保留解释性段落。
7. R17 所述 6 轮与 18 轮 `full` 固定条件口径是否需要在第 4.3.2 节、第 5.2 节统一。
8. 是否保留四附录，附录 A–D 的编号和篇幅如何安排；附录图注中的英文术语是否统一为中文。
9. 摘要与关键词在正文结构确定后重写，当前不建议继续沿用旧摘要中的规模、概率或贡献表述。

## 9. 写作入口与停止点

本文件只提供结构、材料位置和待决问题，不授权撰写正文，也不授权迁移或删除旧稿。下一步应由作者确认五章结构、相关工作候选版本和待决实验表述后，再按章节逐一撰写。
