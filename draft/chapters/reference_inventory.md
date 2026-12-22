# 论文参考文献清单与材料状态

更新日期：2026-12-18（Asia/Shanghai）。本文件是文献管理清单，不作为论文章节，不纳入最终正文编号。

## 1. 范围与当前状态

- 统一书目：[references.bib](../literature/references.bib)，当前 32 条，引用键唯一；尚未确定最终数字序号。
- 组成：旧稿 27 条，加当前项目已登记的 Rectangle 框架、成功率及 ESF 攻击 4 条，以及引言新增的 CLAASP-MP 1 条。旧条目的历史核验状态与本轮查阅记录分别保留，不将全部书目视为重新核验完成。
- 32 篇中，17 篇 PDF 已在本项目可用：13 篇已复制到 `draft/literature/papers/`，另 4 篇保留在 `other_docs/`（Yang 2024、LILLIPUT、HALFLOOP、ESF）。CLAASP-MP 已在线查阅全文，尚未保存本地 PDF。
- 原清单另 14 篇在已检查目录中未定位 PDF；这不等于整个计算机中没有，也不等于必须全部下载或全部引用。
- 外部研究资料库另有 5 篇未纳入上述 32 条的扩展候选，见第 4 节。候选是否采用、书目补全及复制均待确认。
- 经作者确认，已复制 13 篇 PDF、整份逐篇简读及两份历史来源记录；未下载文献，未修改第 3、4 章或 LaTeX 模板。复制校验见 [copy_manifest.json](../literature/copy_manifest.json)。
- [第二章初稿](02_preliminaries.md)与[第一章初稿](01_introduction.md)已完成。第二章现为“2.1 Splight 算法简介、2.2 飞去来器与矩形攻击”；下表原有章节用途保留作历史建议，实际采用情况以正文引用键为准。
- 引用键沿用旧库；新增键见表。全文完成后按首次引用顺序编号，不沿用旧笔记中的 [11]、[14]、[24]。
- 外部简读中的“对 Splight 的意义”属于原笔记的迁移分析，不直接当作被引论文的结论。

## 2. 来源与版本

| 来源 | 本轮整理内容 |
|---|---|
| [旧稿 BibTeX](<E:/Codex_project/Feistel-Boomerang自动化搜索/Test/paper_write/draft/literature/references.bib>) | 27 条；与旧 latex_preview_v2 副本 SHA-256 相同 |
| [旧稿文献目录](<E:/Codex_project/Feistel-Boomerang自动化搜索/Test/paper_write/draft/literature/verified_bibliography.md>) | 26 项阅读／核验说明，未完全同步 27 条书目；历史状态不视为本轮认证 |
| [通用密钥恢复说明](../../decisions/key_recovery_notation_and_generic_strategy.md)第 8 节 | Song 2022、Yang 2024 的条目、完整作者和 DOI |
| [RK 基础稿](../../other_docs/Splight_RK18_Basic_Rectangle_Key_Recovery.md)第 14 节 | Selçuk 2008、ESF 2026 条目；Selçuk 作者保留来源首字母，DOI 尚未登记 |
| [外部 PDF 清单](<E:/Codex_project/Feistel-Boomerang自动化搜索/Splight_research/docs/papers/README.md>) | P01–P21 文件名及历史获取记录；本轮确认 21 个 PDF 文件存在，未重新渲染或通读 |
| [外部逐篇简读](<E:/Codex_project/Feistel-Boomerang自动化搜索/Splight_research/docs/paper_introductions.md>) | 21 个 P01–P21 简读段落，集中于一个 MD，并非 21 份独立笔记 |
| [外部检索记录](<E:/Codex_project/Feistel-Boomerang自动化搜索/Splight_research/docs/literature_search_log.md>) | 获取来源及研究背景，可保留作来源记录，不直接写入正文 |

旧稿 27 条 BibTeX 的来源 SHA-256：`135459E1129EA6ABDE8E8411651959BA25F850362173F70ACEA3761649236215`。当前合并文件增加条目和来源注释，哈希自然不同。

## 3. 32 篇候选文献及正文用途

以下 P 编号仅是外部资料库编号，不是论文参考文献序号。完整作者、出版项及已登记 DOI 见 BibTeX；下表题名和年份沿用本地记录。没有全文位置的条目先作为书目候选。

| 固定引用键 | 题名／年份 | 已定位 PDF | 已有简读／说明 | 建议用途 |
|---|---|---|---|---|
| `ZhouEtAl2026Splight` | Splight: A Lightweight Block Cipher for Resource-Constrained Embedded Devices（2026） | [P01][P01] | [P01 简读](../literature/notes/paper_introductions.md) | 2.2 算法定义 |
| `Wagner1999Boomerang` | The Boomerang Attack（1999） | [P02][P02] | [P02 简读](../literature/notes/paper_introductions.md) | 2.1 基本构造 |
| `KelseyKohnoSchneier2000Amplified` | Amplified Boomerang Attacks Against Reduced-Round MARS and Serpent（2000） | 本轮未定位 | 未定位独立简读 | 2.1 背景候选 |
| `BihamDunkelmanKeller2001Rectangle` | The Rectangle Attack—Rectangling the Serpent（2001） | 本轮未定位 | 未定位独立简读 | 2.1 背景候选 |
| `DunkelmanKellerShamir2010Kasumi` | A Practical-Time Related-Key Attack on the KASUMI Cryptosystem Used in GSM and 3G Telephony（2010） | 本轮未定位 | 未定位独立简读 | 2.1 背景候选 |
| `KimEtAl2012RelatedKey` | Related-Key Boomerang and Rectangle Attacks: Theory and Experimental Analysis（2012） | 本轮未定位 | 未定位独立简读 | 2.1 背景候选 |
| `Murphy2011Return` | The Return of the Cryptographic Boomerang（2011） | 本轮未定位 | 未定位独立简读 | 2.1 背景候选 |
| `KidmoseTiessen2022Formal` | A Formal Analysis of Boomerang Probabilities（2022） | 本轮未定位 | 未定位独立简读 | 2.1 背景候选 |
| `CidEtAl2018BCT` | Boomerang Connectivity Table: A New Cryptanalysis Tool（2018） | [P03][P03] | [P03 简读](../literature/notes/paper_introductions.md) | 2.1 连接概率背景 |
| `SongQinHu2019BCTRevisited` | Boomerang Connectivity Table Revisited. Application to SKINNY and AES（2019） | [P04][P04] | [P04 简读](../literature/notes/paper_introductions.md) | 2.1 多轮连接背景 |
| `BoukerrouEtAl2020FBCT` | On the Feistel Counterpart of the Boomerang Connectivity Table: Introduction and Analysis of the FBCT（2020） | [P06][P06] | [P06 简读](../literature/notes/paper_introductions.md) | 2.1 Feistel 概率背景 |
| `MouhaEtAl2012MILP` | Differential and Linear Cryptanalysis Using Mixed-Integer Linear Programming（2012） | 本轮未定位 | 未定位独立简读 | 2.1／3 建模背景 |
| `SunEtAl2014Automatic` | Automatic Security Evaluation and (Related-Key) Differential Characteristic Search: Application to SIMON, PRESENT, LBlock, DES(L) and Other Bit-Oriented Block Ciphers（2014） | 本轮未定位 | 未定位独立简读 | 2.1／3 建模背景 |
| `DelauneDerbezVavrille2020Fastest` | Catching the Fastest Boomerangs—Application to SKINNY（2020） | [P07][P07] | [P07 简读](../literature/notes/paper_introductions.md) | 2.1／3 搜索框架 |
| `HadipourBagheriSong2021Rectangle` | Improved Rectangle Attacks on SKINNY and CRAFT（2021） | [P08][P08] | [P08 简读](../literature/notes/paper_introductions.md) | 2.1／4 攻击案例 |
| `QinEtAl2021KeyRecovery` | Automated Search Oriented to Key Recovery on Ciphers with Linear Key Schedule: Applications to Boomerangs in SKINNY and ForkSkinny（2021） | [P09][P09] | [P09 简读](../literature/notes/paper_introductions.md) | 2.1／4 恢复导向搜索 |
| `HadipourNagelerEichlseder2022Feistel` | Throwing Boomerangs into Feistel Structures: Application to CLEFIA, WARP, LBlock, LBlock-s and TWINE（2022） | [P10][P10] | [P10 简读](../literature/notes/paper_introductions.md) | 2.1／3 Feistel 搜索 |
| `LallemandMinierRouquette2022WARP` | Automatic Search of Rectangle Attacks on Feistel Ciphers: Application to WARP（2022） | [P11][P11] | [P11 简读](../literature/notes/paper_introductions.md) | 2.1／3 Feistel 搜索 |
| `DerbezEtAl2022AES` | Revisiting Related-Key Boomerang Attacks on AES Using Computer-Aided Tool（2022） | [P13][P13] | [P13 简读](../literature/notes/paper_introductions.md) | 2.1／3 相关密钥建模 |
| `BariantLeurent2023Truncated` | Truncated Boomerang Attacks and Application to AES-Based Ciphers（2023） | [在线检索核实，未存本地 PDF] | [简读见下] | 2.1／3 截断搜索 |
| `ZengTanXu2025Improved` | Improved Search of Boomerang Distinguishers for Generalized Feistel and Application to WARP（2025） | [P16][P16] | [P16 简读](../literature/notes/paper_introductions.md) | 2.1／3 搜索改进 |
| `WuEtAl2026Lilliput` | Improved Search Models of Boomerang Distinguishers and Application to LILLIPUT（2026） | [P19][P19] | [P19 简读](../literature/notes/paper_introductions.md) | 2.1／3 搜索模型 |
| `LiuSasaki2019Gift` | Related-Key Boomerang Attacks on GIFT with Automated Trail Search Including BCT Effect（2019） | 本轮未定位 | 未定位独立简读 | 2.1 背景候选 |
| `SadeghiRijmenBagheri2021Verification` | Proposing an MILP-Based Method for the Experimental Verification of Difference-Based Trails: Application to SPECK, SIMECK（2021） | 本轮未定位 | 未定位独立简读 | 2.1 背景候选 |
| `NagelerEtAl2025AutoDiVer` | AutoDiVer: Automatically Verifying Differential Characteristics and Learning Key Conditions（2025） | [P18][P18] | [P18 简读](../literature/notes/paper_introductions.md) | 2.1／3 路径验证 |
| `BihamDunkelmanKeller2005Kasumi` | A Related-Key Rectangle Attack on the Full KASUMI（2005） | 本轮未定位 | 未定位独立简读 | 2.1 背景候选 |
| `ShiRenChen2026HALFLOOP` | Related-Key Boomerang Attacks on Two Larger Variants of HALFLOOP（2026） | [P20][P20] | [P20 简读](../literature/notes/paper_introductions.md) | 2.1／4 相关密钥案例 |
| `SongEtAl2022OptimizingRectangle` | Optimizing Rectangle Attacks: A Unified and Generic Framework for Key Recovery（2022） | 本轮未定位 | 未定位独立简读 | 2.1／4 恢复与成功率 |
| `YangEtAl2024OptimizingRectangleBoomerang` | Optimizing Rectangle and Boomerang Attacks: A Unified and Generic Framework for Key Recovery（2024） | [P15][P15] | [P15 简读](../literature/notes/paper_introductions.md) | 2.1／4 通用恢复框架 |
| `Selcuk2008SuccessProbability` | On Probability of Success in Linear and Differential Cryptanalysis（2008） | 本轮未定位 | 未定位独立简读 | 2.1／4 恢复与成功率 |
| `LiEtAl2026ESFRectangle` | 19 轮 ESF 算法的相关密钥 Rectangle 攻击（2026） | [本项目 PDF](../../other_docs/2026-19%20轮%20ESF%20算法的相关密钥%20Rectangle%20攻击.pdf) | 已有攻击材料引用，未定位独立简读 | 2.1／4 攻击流程案例 |
| `BelliniRachidiTiwari2026CLAASPMp` | CLAASP-MP: An Automated MILP Framework for Monomial Prediction（2026，ePrint 2026/735） | [在线全文](https://opencryptology.org/2026/735.pdf)，未保存本地副本 | 见下方查阅记录 | 第 1 章 Splight 外部安全分析，已引用 |

Bariant–Leurent 2023 截断飞去来器简读（2026-12-20，在线检索核实，未保存本地 PDF）：作者为 Augustin Bariant、Gaëtan Leurent，EUROCRYPT 2023。论文提出截断飞去来器（truncated boomerang）攻击，以截断差分集合取代精确差分，在明文端与密文端各构造明文结构、密文结构成批生成候选四元组，并以 MILP 统一建模截断差分传播与密钥恢复阶段；方法应用于 6 轮 AES，以及 Kiasu-BC 的 8 轮攻击，将后者的时间复杂度由既有结果约 $2^{103}$ 降至约 $2^{83}$。引言仅引用其截断搜索范式，不将其写成与本文 Splight 相同的算法结构或数值结果。

CLAASP-MP 查阅记录（2026-12-18）：作者为 Emanuele Bellini、Mohamed Rachidi、Sharwan K. Tiwari；书目信息见 [ePrint 条目](https://eprint.iacr.org/2026/735)及[全文入口](https://opencryptology.org/2026/735)。全文第 4.1 节表 2 报告 Splight 的 10 轮和 11 轮积分区分器，输入立方体维数分别为 52 和 63。引言据此介绍外部积分分析，不将其写成飞去来器或密钥恢复结果，也不将不同密钥环境和攻击类型的轮数直接排序。当前按预印本引用，不推定已正式发表。

## 4. 外部资料库的另外 5 篇：待选择，不计入 32 条

| 外部编号 | 题名（按现有简读） | 文件／简读 | 建议处理 |
|---|---|---|---|
| P05 | Boomerang Switch in Multiple Rounds: Application to AES Variants and Deoxys | [PDF][P05]；简读 P05 | 中间多轮连接背景候选；先确认是否使用，再补书目 |
| P12 | Key Guessing Strategies for Linear Key-Schedule Algorithms in Rectangle Attacks | [PDF][P12]；简读 P12 | 第四章相关工作候选 |
| P14 | Probabilistic Extensions: A One-Step Framework for Differential and Boomerang Attacks | [PDF][P14]；简读 P14 | 攻击扩展方法候选 |
| P17 | Improved Method of Searching for Boomerang Distinguishers on Feistel Structures | [PDF][P17]；简读 P17 | 第二、三章搜索相关工作候选 |
| P21 | Practical weak-key attack against full-round Loong | [PDF][P21]；简读 P21 | 弱密钥候选章节的可选参考，暂不自动加入正式五章 |

上述题名按简读登记，正式出版题名、作者、年份等尚未在此次合并中提取。五篇均有 PDF 和对应简读，不需要因未入 BibTeX 就重新下载。

## 5. 已完成的复制与保留安排

2026-12-18 作者确认后，已建立 `draft/literature/papers/` 和 `draft/literature/notes/`。PDF 逐份 SHA-256 与来源一致；简读只更新 PDF 链接并增加来源注释，原内容保留。

1. 已复制 31 篇文献中外部独有的 13 篇：P01、P02、P03、P04、P06、P07、P08、P09、P10、P11、P13、P16、P18。
2. P15、P19、P20 与本项目 `other_docs/` 中的 2024-1197、LILLIPUT、HALFLOOP PDF 经 SHA-256 比较字节相同，不需要再从外部复制。若后续要求统一目录，可从本项目建立副本并记录来源。
3. ESF PDF 已在 `other_docs/`，同样不需要下载；是否统一复制进文献目录与上一项一起决定。
4. 已复制 [paper_introductions.md](../literature/notes/paper_introductions.md)，保留全部 21 篇简读与 P 编号；13 个链接指向新副本，P15/P19/P20 指向本项目已有 PDF，未复制的五篇继续链接外部原件。未拆成独立笔记。
5. 已保存 [corpus_source_README.md](../literature/notes/corpus_source_README.md) 和 [literature_search_log.md](../literature/notes/literature_search_log.md)，两份历史来源记录与原件字节一致。其中路径与获取统计描述原项目，旧研究目标、优先级和推断不自动成为当前论文决策。
6. 五篇扩展候选 P05/P12/P14/P17/P21 可在确认采用范围后复制；也可按用户要求一次性归档全部 21 篇。
7. `idea_report.md`、`distinguisher_search_mechanism.md`、外部 `user_requirements.md` 不属于本轮必须迁移的逐篇文献资料；不以它们覆盖本项目规范。
8. 复制来源、目标及 SHA-256 已写入 [copy_manifest.json](../literature/copy_manifest.json)。PDF 不因复制而列为公开再分发附件。

## 6. 尚未定位 PDF 的 14 篇

“未定位”限于本轮检查的旧稿文献目录、指定研究 PDF 目录及本项目 `other_docs/`，不是全盘搜索结果。先寻找开放或已有版本；只有无法获取、且确定需要引用其技术内容时，再请作者补充。

- `KelseyKohnoSchneier2000Amplified`：Amplified Boomerang Attacks Against Reduced-Round MARS and Serpent（2000）。
- `BihamDunkelmanKeller2001Rectangle`：The Rectangle Attack—Rectangling the Serpent（2001）。
- `DunkelmanKellerShamir2010Kasumi`：A Practical-Time Related-Key Attack on the KASUMI Cryptosystem Used in GSM and 3G Telephony（2010）。
- `KimEtAl2012RelatedKey`：Related-Key Boomerang and Rectangle Attacks: Theory and Experimental Analysis（2012）。
- `Murphy2011Return`：The Return of the Cryptographic Boomerang（2011）。
- `KidmoseTiessen2022Formal`：A Formal Analysis of Boomerang Probabilities（2022）。
- `MouhaEtAl2012MILP`：Differential and Linear Cryptanalysis Using Mixed-Integer Linear Programming（2012）。
- `SunEtAl2014Automatic`：Automatic Security Evaluation and (Related-Key) Differential Characteristic Search: Application to SIMON, PRESENT, LBlock, DES(L) and Other Bit-Oriented Block Ciphers（2014）。
- `BariantLeurent2023Truncated`：Truncated Boomerang Attacks and Application to AES-Based Ciphers（2023）。
- `LiuSasaki2019Gift`：Related-Key Boomerang Attacks on GIFT with Automated Trail Search Including BCT Effect（2019）。
- `SadeghiRijmenBagheri2021Verification`：Proposing an MILP-Based Method for the Experimental Verification of Difference-Based Trails: Application to SPECK, SIMECK（2021）。
- `BihamDunkelmanKeller2005Kasumi`：A Related-Key Rectangle Attack on the Full KASUMI（2005）。
- `SongEtAl2022OptimizingRectangle`：Optimizing Rectangle Attacks: A Unified and Generic Framework for Key Recovery（2022）。
- `Selcuk2008SuccessProbability`：On Probability of Success in Linear and Differential Cryptanalysis（2008）。

建议优先补齐 Rectangle 原始论文、Song 2022 通用框架、Kim 2012 相关密钥理论；Mouha／Sun 两篇建模基础及概率理论文献根据第二章实际段落选用。Selçuk 主要用于第四章，可安排在第四章引用整理时补齐。其他条目不以凑齐数量为目标。

目前已有 Splight、Wagner、BCT／FBCT、Feistel 自动化搜索、LILLIPUT、AutoDiVer、Yang 2024 的本地全文，因此不需要先让作者重新下载这些论文。Splight 正式出版版与本地稿的版本对应可后续核对；现有文件已可作为阅读入口，不再笼统登记为“没有全文”。

## 7. 下一步与验收

- 当前交付：32 条 BibTeX 与清单映射、13 篇已复制 PDF、3 份阅读／来源文档、复制哈希清单，以及 5 篇未复制扩展候选登记；CLAASP-MP 另有在线全文与上述查阅记录。
- 第一、二章初稿已完成，后续按作者意见审阅；Splight 结果概览表继续保持可选，五篇扩展候选继续待选择。
- 正文继续使用稳定引用键；全文完成后统一数字序号。
- 旧书目中卷期、年份、文章号等字段暂按原记录保留；关键文献正式采用前再核对，不能以本次结构检查替代书目或内容核验。
- 当前 BibTeX 保留两篇框架论文的独立条目。Yang 2024 的 `pages={19}` 沿用文章号记录，最终排版应按 Article 19 处理。
- 清单为工作资料，最终 LaTeX 组稿须显式选择正文章节，不自动遍历 `draft/chapters/*.md` 将本文件纳入正文。

## 8. PDF 链接索引（优先本项目；五篇待选择仍为外部路径）

[P01]: <../literature/papers/01_Splight_A_Lightweight_Block_Cipher_for_Resource-Constrained_Embedded_Devices.pdf>
[P02]: <../literature/papers/02_The_Boomerang_Attack.pdf>
[P03]: <../literature/papers/03_Boomerang_Connectivity_Table.pdf>
[P04]: <../literature/papers/04_Boomerang_Connectivity_Table_Revisited.pdf>
[P05]: <E:/Codex_project/Feistel-Boomerang自动化搜索/Splight_research/docs/papers/05_Boomerang_Switch_in_Multiple_Rounds.pdf>
[P06]: <../literature/papers/06_Feistel_Boomerang_Connectivity_Table.pdf>
[P07]: <../literature/papers/07_Catching_the_Fastest_Boomerangs.pdf>
[P08]: <../literature/papers/08_Improved_Rectangle_Attacks_on_SKINNY_and_CRAFT.pdf>
[P09]: <../literature/papers/09_Automated_Search_Oriented_to_Key_Recovery.pdf>
[P10]: <../literature/papers/10_Throwing_Boomerangs_into_Feistel_Structures.pdf>
[P11]: <../literature/papers/11_Automatic_Search_of_Rectangle_Attacks_on_Feistel_Ciphers.pdf>
[P12]: <E:/Codex_project/Feistel-Boomerang自动化搜索/Splight_research/docs/papers/12_Key_Guessing_Strategies_for_Linear_Key-Schedule_Algorithms.pdf>
[P13]: <../literature/papers/13_Revisiting_Related-Key_Boomerang_Attacks_on_AES.pdf>
[P14]: <E:/Codex_project/Feistel-Boomerang自动化搜索/Splight_research/docs/papers/14_Probabilistic_Extensions_One-Step_Framework.pdf>
[P15]: <../../other_docs/2024-1197.pdf>
[P16]: <../literature/papers/16_Improved_Search_of_Boomerang_Distinguishers_for_Generalized_Feistel.pdf>
[P17]: <E:/Codex_project/Feistel-Boomerang自动化搜索/Splight_research/docs/papers/17_Improved_Method_to_Search_for_Boomerang_Distinguishers.pdf>
[P18]: <../literature/papers/18_AutoDiVer.pdf>
[P19]: <../../other_docs/LILLIPUT-区分器-相关密钥RK-2026 - Improved search models of boomerang distinguishers and application to LILLIPUT.pdf>
[P20]: <../../other_docs/28 - Related-key boomerang attacks on two larger variants of HALFLOOP.pdf>
[P21]: <E:/Codex_project/Feistel-Boomerang自动化搜索/Splight_research/docs/papers/21_Practical_weak-key_attack_against_full-round_Loong.pdf>


