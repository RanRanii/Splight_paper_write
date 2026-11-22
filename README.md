# Splight 手稿项目：目录导航与完成状态

更新日期：2026-11-22（Asia/Shanghai）。本页依据当前工作区文件与已确认的写作安排整理，是项目导航和交付状态入口；不替代数学证明、原始实验记录或作者裁定。

## 1. 最终交付与当前阶段

**本项目的最终目标是完成 `draft/chapters/` 中的论文正文。** 规划、规范、推导、实验核验和参考材料均为正文服务；支撑文件已经写成，不等于相应章节已经定稿。

当前为“第 3、4 章中文初稿已形成，补齐依据并推进其余章节”的阶段。全稿尚未完成，尚无完整的排版与投稿交付包。

| 正文章节 | 当前文件 | 已有内容 | 完成前仍需处理 |
|---|---|---|---|
| 第 1 章：引言 | 尚未建立 | 已有章节职责与主线规划 | 根据最终贡献撰写背景、问题、贡献及全文组织 |
| 第 2 章：预备知识与相关工作 | 尚未建立 | 已规划 2.1、2.2；有符号规范、相关工作候选文字和参考论文 | 确定相关工作表述，整理算法介绍与正式引用 |
| 第 3 章：自动化搜索与结果分析 | [03_boomerang_search.md](draft/chapters/03_boomerang_search.md) | 3.1 模型与算法；3.2 SK/RK 分开组织；参数比较、区分器描述、局部理论与实验对照；两张既有区分器 PDF 已迁入 | 既有图符号及 RK 中间密钥条件核对、权重依据、实验环境、缩减化实验材料、概率条件衔接；外部聚类结果待整理 |
| 第 4 章：Rectangle 攻击 | [04_rectangle_attack.md](draft/chapters/04_rectangle_attack.md) | SK/RK 攻击构造、局部检查、恢复流程、条件性成本及 RK 优化分析 | 核心概率与攻击结构匹配、RK 联合密钥条件、候选分布与计量、最终复杂度及成功率依据 |
| 第 5 章：讨论与结论 | 尚未建立 | 已确认连续论述的组织方向 | 在主要结论稳定后撰写贡献、局限与后续方向 |

摘要、统一参考文献表、正式图表编号、附录及整稿排版尚未形成；最终语言、格式和目标期刊仍以作者后续确认为准。不以空白章节文件或完成百分比代替实际写作状态。

## 2. 目录关系

```text
Splight_paper_write/
├── README.md             项目导航、状态与后续交付
├── draft/
│   ├── chapters/         最终正文：目前有第 3、4 章
│   ├── figures/          插图资产、来源与核对说明；已有 SK/RK 区分器 PDF
│   ├── planning/         当前结构、第四章编写说明和历史来源索引
│   └── theory/           旧理论入口；转向现有概率支撑，不是第二套正文
├── decisions/            统一术语、搜索模型规则、概率推导和通用策略
├── support/
│   └── chapter04_rectangle_attack/  第四章理论推导、复算脚本与证据归档
├── docs/                 作者写作要求
├── other_docs/           本地参考论文与 Splight 专属攻击推导材料
├── audit/                历史证据盘点和局部核验脚本
├── tmp/                  临时中间文件；本次盘点为空
├── .gitignore            版本管理排除规则
└── .git/                 Git 内部数据，不属于论文材料
```

材料进入正文的关系是：**原始记录与参考论文 → 推导和核验 → 结构与表述规则 → `draft/chapters/` → 整稿检查。**

- `docs/` 回答“作者要求怎样写”；`draft/planning/` 回答“各章写什么、按什么顺序写”。
- `decisions/` 回答“沿用哪些符号、模型和概率分析依据”；其中推导稿不因位于此目录就自动成为已冻结结论。
- `other_docs/` 提供论文原文及专属攻击推导；`audit/` 说明依据和局部核验覆盖到哪里。
- `draft/chapters/` 是论文读者最终阅读的内容。文件路径、核验日志和编辑过程应保留在支撑材料或编辑注释中。
- [插图清单](draft/figures/README.md)记录第三章图位、复制来源和待调整项；两张图区别于已定稿插图，RK 图的中间上轮密钥活动与现有理论条件尚待核对。
- [第四章理论支撑包](support/chapter04_rectangle_attack/README.md)集中整理 SK/RK 条件性推导、最新概率参数复算及局部验证 artifacts，暂不实施完整密钥恢复攻击。

## 3. 当前有效入口与文件职责

### 3.1 规划、规则和历史材料

| 文件 | 用途与状态 | 主要服务对象 |
|---|---|---|
| [docs/user_requirements.md](docs/user_requirements.md) | 已确认写作要求；本次同步已落实的第 3 章表格和理论入口 | 全文 |
| [draft/planning/paper_structure.md](draft/planning/paper_structure.md) | 当前唯一章节结构入口；完成状态应与正文同步 | 全文 |
| [draft/planning/chapter04_draft_notes.md](draft/planning/chapter04_draft_notes.md) | 第四章来源映射、符号处理、未定输入和历史核验记录 | 第 4 章 |
| [draft/planning/paper_structure_draft.md](draft/planning/paper_structure_draft.md) | 已被取代的历史结构草案，不作为当前写作指令 | 历史追溯 |
| [draft/planning/paper_structure_migration_index.md](draft/planning/paper_structure_migration_index.md) | 定位外部旧稿、旧图表和结果记录；历史目标章号不沿用 | 材料查找 |
| [draft/theory/boomerang_probability_derivation.md](draft/theory/boomerang_probability_derivation.md) | 旧入口兼补充材料占位；现有推导转到下列概率支撑文件 | 第 3 章 |

作者最新明确要求优先于旧版说明；实验事实以对应版本的原始记录为依据。历史文件保留当时状态，不用于覆盖较新的正文或规范。

### 3.2 `decisions/`：规则与理论支撑

| 文件 | 实际职责 | 当前边界 |
|---|---|---|
| [terminology_and_scope.md](decisions/terminology_and_scope.md) | 全篇术语、符号与研究范围 | 规范冻结不表示正文或攻击结论完成 |
| [search_model_specification.md](decisions/search_model_specification.md) | 两阶段搜索、验证状态、整体算法及 3.2 结果组织 | 不能把单侧验证或未决状态写成完整验证成功 |
| [boomerang_probability_support.md](decisions/boomerang_probability_support.md) | $E_m$ 的 SK/RK 推导、联合计数、数值核对、局部实验对照与启发式组合 | SK 为指定重采样模型结果；RK 为指定条件概率及密钥平均；尚未纳入外部路径聚类 |
| [key_recovery_notation_and_generic_strategy.md](decisions/key_recovery_notation_and_generic_strategy.md) | 通用 Rectangle/Boomerang 符号与恢复思路、相关工作候选稿 | 不替代 Splight 专属攻击推导；候选文字与旧参考文献编号待统一 |

### 3.3 `other_docs/`：专属攻击支撑与参考论文

| 文件 | 用途及对应正文 |
|---|---|
| [Splight_SK10_Basic_Rectangle_Key_Recovery.md](other_docs/Splight_SK10_Basic_Rectangle_Key_Recovery.md) | 4.1 基线；完整执行流程重点见第 15–19 节，条件性成本待最终核定 |
| [Splight_SK10_Key_Bridging_Derivation.md](other_docs/Splight_SK10_Key_Bridging_Derivation.md) | 4.1 密钥编排桥接关系与局部代数支撑 |
| [Splight_SK10_Complexity_Optimization_Candidates.md](other_docs/Splight_SK10_Complexity_Optimization_Candidates.md) | SK 独立优化补充，不替代无预猜测基线，不等于已证复杂度优势 |
| [Splight_SK10_Optimization_Test_Report.md](other_docs/Splight_SK10_Optimization_Test_Report.md) | SK 局部核验记录；2026-10-27 执行流程记录优先于其中旧版掩码说明 |
| [Splight_RK18_Basic_Rectangle_Key_Recovery.md](other_docs/Splight_RK18_Basic_Rectangle_Key_Recovery.md) | 4.2 无预先猜测基线、联合条件与成本表达 |
| [Splight_RK18_Rectangle_Optimization.md](other_docs/Splight_RK18_Rectangle_Optimization.md) | 4.2 独立优化、精确签名和计数等价分析 |

本目录另有四份本地 PDF：`2024-1197.pdf`、`2026-19 轮 ESF 算法的相关密钥 Rectangle 攻击.pdf`、`28 - Related-key boomerang attacks on two larger variants of HALFLOOP.pdf`、`LILLIPUT-区分器-相关密钥RK-2026 - Improved search models of boomerang distinguishers and application to LILLIPUT.pdf`。它们是参考资料，不是本项目正文。四个 PDF 路径当前被 `.gitignore` 排除，克隆仓库不能据此获得这些本地文件。

### 3.4 `audit/`：依据盘点与局部核验

| 文件 | 覆盖范围 |
|---|---|
| [phase1_source_inventory.md](audit/phase1_source_inventory.md) | 2026-10-21 的三仓版本与证据快照；只表示当时盘点结果 |
| [sk10_execution_checks.py](audit/sk10_execution_checks.py) | SK 执行流程的局部边界、恢复映射与计数检查 |
| [sk10_optimization_checks.py](audit/sk10_optimization_checks.py) | SK 优化候选的局部检查；与历史测试记录对应，不能自动替代较新的基线口径 |
| [rk18_extension_checks.py](audit/rk18_extension_checks.py) | RK 扩展轮局部检查、签名及相关数值复核 |

这些脚本不是完整搜索程序或端到端密钥恢复实现，且依赖仓库外的 Splight 实现。既有运行结果见第四章编写说明及 SK 测试报告；本次目录整理没有重跑这些实验。

## 4. 手稿定稿前的关键事项

| 编号 | 已有支撑 | 尚需落地的工作 | 最终落点 |
|---|---|---|---|
| C3-01 | 第三章已具备两阶段模型、算法和结果比较；两张区分器 PDF 已复制并在图位登记；框架图暂不需要 | 补齐实验硬件/版本与权重选择依据；统一既有图符号并核对 RK 中间轮密钥条件差异 | 第 3 章 |
| C3-02 | SK/RK 中间连接概率推导已在支撑文件及正文出现 | 核对模型与实际密钥条件、确认缩减化实验身份及其材料；保留适用范围 | 第 3 章概率分析 |
| C3-03 | SK 上下各 9 条路径，路径和各为 $5/2^{13}$；第四章支撑包已保存远端 blob 标识与计数摘要 | 核对与中间事件的组合条件；正文采用内容待作者确认后同步 | 概率支撑 → 第 3 章 |
| C4-01 | SK/RK 基线、扩展检查与恢复流程已有初稿 | 核定核心概率和所选数据结构、密钥分布的对应关系 | 第 4 章 |
| C4-02 | RK 候选、原像、排名及成本表达已列出 | 补充联合可实现性、候选数量和统计分布、单位成本及最终数值结论 | 第 4 章 |
| C4-03 | 独立优化稿和局部检查已有材料 | 按[第四章补充清单](draft/planning/chapter04_draft_notes.md)核定 SK 候选统计、排名与总成本，以及 RK 联合密钥条件、投影/原像和完整成本，不把局部输出量等同于总攻击成本 | 第 4 章 |
| FULL-01 | 五章职责已规划 | 完成第 2 章；待核心结论稳定后按既定顺序细化第 5、1 章 | `draft/chapters/` |
| FULL-02 | 参考论文及来源映射存在 | 统一文献条目、公式与图表编号、摘要和附录安排，确认最终语言及排版格式 | 全稿 |

第三章参数比较表采用每个共同活跃 S 盒贡献 $2^{-2}$ 的独立性估计，筛选条件为 $P_{\mathrm{est}}>2^{-64}$；SK 四组、RK 两组已经入稿。中间段联合计数、外部路径聚类和完整概率组合是不同层次，后续更新不应只改一行表格而混用估计口径。

2026-11-22 作者确认：第四章以第三章更新后的聚类／理论概率为准。采用 SK 聚类组合值约 $2^{-53.27}$、RK 理论组合值约 $2^{-55.84}$，保留对应模型条件。[第四章支撑包](support/chapter04_rectangle_attack/README.md)已完成相关数值复算。当前本地第三章尚未写入 SK 聚类组合，第四章仍含旧 $2^{-58}$、$2^{-56}$ 算例；待作者确认新增内容后同步正文，不提前改写原有章节。

外部聚类资料入口：[固定端点聚类结果](https://github.com/RanRanii/Extension_for_Splight/blob/main/Theoretical_Boomerang_Connectivity_Probability/Case_Studies/SK/3-4-3_636/SK343_Fixed_Endpoint_Trail_Clustering_Results.md)。2026-11-22 已重新读取远端报告并保存[来源摘要](support/chapter04_rectangle_attack/artifacts/sk/clustering_source.json)，未重跑原始 SAT 聚类。

## 5. 目录调整：本次处理与后续建议

本次选择先整理职责和有效入口，保留现有路径与链接：新增本页；同步写作要求和结构文件的已完成项；将旧理论入口及迁移索引指向实际支撑。`draft/chapters/`、理论推导、实验数据、脚本、历史审计和已有 `.gitignore` 改动均保留原内容。

| 目录 | 本次处理 | 后续调整建议（尚未执行） |
|---|---|---|
| `draft/chapters/` | 明确为最终正文交付位置 | 逐章补齐正文；不存放审计、规范、旧版本副本或仅有标题的完成占位 |
| `draft/planning/` | 保留当前结构与编写说明；旧草案已有历史标记 | 若旧稿持续增加，可将历史草案与迁移索引一起移到 `archive/planning/`，同步更新相对链接 |
| `draft/theory/` | 改为有效推导导航与补充入口 | 不再复制第二份概率推导；原路径继续兼容历史引用 |
| `decisions/` | 保留符号、模型及现有概率支撑入口 | 新推导增加时可统一拆分 `support/`；迁移应保持版本和引用关系，不只按文件名移动 |
| `docs/` | 更新已过时的作者要求记录 | 继续只记录跨章节写作要求，避免另建一套章节结构 |
| `other_docs/` | 在本页区分专属推导与外部 PDF | 未来可拆为 `support/rectangle/` 与 `references/papers/`；需同时处理链接、基线哈希记录和 PDF 忽略规则 |
| `audit/` | 明确历史记录与局部脚本的用途 | 新验证应保留日期、版本、输入和输出，不能覆盖旧快照或悄改旧结论 |
| `tmp/` | 确认当前为空，不做删除 | 只存中间文件；有用结论提取到支撑或核验记录后再清理 |

2026-11-22 已建立 `support/chapter04_rectangle_attack/`，用于第四章理论与证据整理；原有文件均未迁走。`archive/`、`references/` 尚未建立，上表其余迁移仍为建议。

## 6. 仓库外依赖与交付顺序

当前仓库不是完整实验归档。主要外部依赖包括：

- `E:/Codex_project/Feistel-Boomerang自动化搜索/Test/` 下的 `Splight-H`、`Splight-H-RK` 和旧 `paper_write`：原始搜索 JSON、验证记录、历史章节及图示；具体入口见证据盘点和材料迁移索引。
- `E:/Codex_project/Splight_研究辅助/Splight算法绘图/Splight_implement_py/enc.py` 等本地实现：部分审计脚本的运行依赖；RK 检查脚本通过 `--implementation` 指定实现路径。
- GitHub 的 `Extension_for_Splight` 与 `Splight_test`：理论计数和聚类来源。已入库概率支撑保存了固定提交链接；新的远端结果应先记录版本、适用条件与来源，再进入正文。
- `other_docs/` 中未纳入 Git 的 PDF：换机器或共享项目时应单独核对合法可用的参考资料来源。

建议按以下顺序推进，以正文交付为验收点：

1. **收尾第 3 章。** 优先完成 C3-01、C3-02；外部聚类按 C3-03 独立补支撑，经讨论确认后采用。保留当前比较表的统一口径。
2. **核定第 4 章。** 以[理论支撑包](support/chapter04_rectangle_attack/README.md)及 `chapter04_draft_notes.md` 为入口，解决密钥联合条件、排名与成本中的未定量；新概率数值已在支撑包复算，正文尚待同步。
3. **补齐其余正文。** 第 2 章按已有规范整理基础内容；第 5、1 章按作者已确认的细化顺序推进。不要从历史草案直接恢复已被取代的章号与章节职责。
4. **整稿验收。** 检查符号、轮号、概率事件和引用是否一致，落实所有图位及待补项，统一参考文献和编号，再形成选定格式的完整手稿。

每次推进都应明确最终修改到哪一章：新证据先进入推导或核验材料，结构改变更新 `paper_structure.md`，正文随已确认结论更新到 `draft/chapters/`，最后同步本页状态。纯目录维护不顺带改写学术结论。

当前未完成事项以本页第 4 节定位，具体推导与条件以对应支撑文件为准。历史核验记录不能因日期较早而视为失效，也不能因曾经通过而认定新版本已自动通过。
