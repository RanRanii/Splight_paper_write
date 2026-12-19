# Literature Search Log — Splight Boomerang Cryptanalysis

## Status

- Phase: Stage A completed and confirmed on 2026-09-10; Stage B started
- Download status: `COMPLETED_ALL_PDFS`
- Search date: 2026-09-08; supplementary close reading: 2026-09-10
- Scope: Splight 的 Boomerang/Rectangle 区分器搜索与密钥恢复；同时覆盖单密钥与相关密钥场景

## Search strategy and source coverage

本轮检索围绕四组查询展开：

1. Splight 的结构、安全分析与既有实现；
2. Feistel/GFN 的 Boomerang 区分器自动搜索；
3. 单密钥与相关密钥 Boomerang/Rectangle 密钥恢复；
4. 非线性密钥编排、全局可实现性验证与概率精化。

使用了 DOI/Crossref 元数据、出版社页面、IACR ToSC/ePrint、DBLP/OpenAlex 线索及项目内已有论文。OpenAlex 在批量查询中出现速率限制，因此其余条目通过 DOI、出版社或 IACR 元数据交叉核验。用户确认清单后，项目内 5 篇核心 PDF 已复制至 `docs/papers/`，下载了 13 篇开放 PDF，并由用户补充了其余 2 篇 PDF；2026-09-10 又补充 Loong 弱密钥攻击论文。当前语料库共 21 份 PDF。

## Preliminary evidence-backed gaps

### G1 — Splight 缺少专门的 Boomerang/Rectangle 安全边界

Splight 原论文系统讨论了差分、线性、不可能差分、积分等分析，但没有给出 Boomerang/Rectangle 区分器或对应密钥恢复。Feistel/GFN 上已经存在成熟的自动化 Boomerang 建模与攻击案例，因此这是一个直接、可验证且算法特定的空白。

支撑文献：Splight 原论文；Hadipour–Nageler–Eichlseder (2022)；Lallemand et al. (2022)；Zeng et al. (2025)。

### G2 — 活跃 S 盒计数不能可靠代表真实 Boomerang 概率

近年的研究表明，半活跃 S 盒、跨轮依赖、局部切换结构以及差分聚类会使“最少活跃/公共活跃 S 盒”与实际概率排序不一致。Splight 的两层 S 盒轮函数尤其需要把粗粒度搜索、精确概率计算和实验验证连接起来。

支撑文献：Wang–Peyrin (2019)；Boukerrou et al. (2020)；Delaune et al. (2020)；Zeng et al. (2025)；Zhou et al. (2025)；Wu et al. (2026)。

### G3 — 相关密钥候选必须验证非线性密钥编排下的全局可实现性

Splight 的密钥编排含非线性 S 盒。项目内现有实验已经发现：逐轮 DDT 均可行的 MILP 候选，组合到完整主密钥—轮密钥—状态约束后可能为 UNSAT。因此，相关密钥 MILP 只能作为候选生成器，必须接入精确 SAT/SMT/Z3 验证、不可行解排除和条件化概率实验。

支撑文献：Derbez et al. (2022)；AutoDiVer (2025)；Wu et al. (2026)；Shi et al. (2026)。

### G4 — 最优区分器未必产生最优密钥恢复攻击

密钥恢复还受可猜测子密钥位、首尾轮扩展、数据结构、过滤率、密钥等价类及时间/数据/存储复杂度共同影响。需要把攻击复杂度反馈到搜索目标，而不是在固定区分器后机械追加轮数。

支撑文献：Qin et al. (2021)；Dong et al. (2022)；Song et al. (2024)；Yang et al. (2024)；Shi et al. (2026)。

### G5 — 双 S 盒复合层的局部概率可能受实际子密钥控制

Loong 的分析表明，两层相邻 S 盒可以在特定结构下合并为 key-controlled super S-box，并因子密钥取值不同呈现显著不同的 DDT。对 Splight，这一方法不能逐 4-bit S 盒照搬：两层 S 盒之间存在 $M_4$，S 盒也不是 involution，故零子密钥不会产生 Loong 式恒等抵消；但 16-bit 复合组件 $G_k$ 的 DDT 与四点计数仍可能依赖实际 $k$。因此 RQ2 需要比较 key-agnostic 与 key-conditioned 评分/计数，并把只对少量主密钥成立的放大结果归入 weak-key 或 conditioned-RK，而不能提高一般密钥边界。

支撑文献：Guo et al. (2026)；AutoDiVer (2025)；Splight 原论文。

## Candidate research direction for later confirmation

用户已于 2026-09-08 正式确认研究方向：**针对 Splight 的首次系统 Boomerang 密码分析：在单密钥与相关密钥模型下，搜索并精确验证 Boomerang 区分器，将其扩展为密钥恢复攻击，分别确定 Splight 的轮减安全边界。** 它由四个相互约束的工作包构成：

1. 单密钥区分器搜索与精确/实验概率验证；
2. 单密钥 Rectangle/Boomerang 密钥恢复与复杂度优化；
3. 相关密钥区分器搜索、非线性密钥编排全局可实现性验证；
4. 相关密钥密钥恢复、弱密钥/条件密钥假设审计与复杂度核算。

其中 SK 用于建立标准模型下的核心安全基线，RK 用于评估非线性密钥编排带来的额外攻击面；普通差分、相关密钥差分和弱密钥差分只作为 Boomerang 建模、局部概率校准与攻击对照的支撑子模块。A-5 已完成，RQ1–RQ3 已确认，当前处于 idea report 补充整合。

## Proposed download corpus

| # | 文献 | 年份/出处 | 标识符 | 覆盖作用 | 当前状态 |
|---:|---|---|---|---|---|
| 1 | Zhou et al., *Splight: A Lightweight Block Cipher for Resource-Constrained Embedded Devices* | IEEE TC, 2026 | DOI: 10.1109/TC.2026.3689069 | 目标算法、设计安全声明 | 已复制 PDF |
| 2 | Wagner, *The Boomerang Attack* | FSE, 1999 | DOI: 10.1007/3-540-48519-8_12 | Boomerang 基础 | 用户补充 PDF；已验证 |
| 3 | Cid et al., *Boomerang Connectivity Table: A New Cryptanalysis Tool* | EUROCRYPT, 2018 | DOI: 10.1007/978-3-319-78375-8_22 | BCT 基础 | 已下载 PDF |
| 4 | Song et al., *Boomerang Connectivity Table Revisited: Application to SKINNY and AES* | ToSC, 2019 | DOI: 10.13154/tosc.v2019.i1.118-141 | BCT 精化与应用 | 已下载 PDF |
| 5 | Wang and Peyrin, *Boomerang Switch in Multiple Rounds* | ToSC, 2019 | DOI: 10.13154/tosc.v2019.i1.142-169 | 多轮切换效应 | 已下载 PDF |
| 6 | Boukerrou et al., *On the Feistel Counterpart of the Boomerang Connectivity Table* | ToSC, 2020 | DOI: 10.13154/tosc.v2020.i1.331-362 | FBCT、Feistel 专用概率工具 | 已下载 PDF |
| 7 | Delaune et al., *Catching the Fastest Boomerangs: Application to SKINNY* | ToSC, 2020 | DOI: 10.46586/tosc.v2020.i4.104-129 | 自动化快速搜索 | 已下载 PDF |
| 8 | Hadipour et al., *Improved Rectangle Attacks on SKINNY and CRAFT* | ToSC, 2021 | DOI: 10.46586/tosc.v2021.i2.140-198 | 区分器到密钥恢复 | 已下载 PDF |
| 9 | Qin et al., *Automated Search Oriented to Key Recovery on Ciphers with Linear Key Schedule* | ToSC, 2021 | DOI: 10.46586/tosc.v2021.i2.249-291 | 面向密钥恢复的自动搜索 | 已下载 PDF |
| 10 | Hadipour, Nageler and Eichlseder, *Throwing Boomerangs into Feistel Structures* | ToSC, 2022 | DOI: 10.46586/tosc.v2022.i3.271-302 | GFN/Feistel MILP 与攻击 | 已复制 PDF |
| 11 | Lallemand et al., *Automatic Search of Rectangle Attacks on Feistel Ciphers: Application to WARP* | ToSC, 2022 | DOI: 10.46586/tosc.v2022.i2.113-140 | Feistel Rectangle 自动搜索 | 已下载 PDF |
| 12 | Dong et al., *Key Guessing Strategies for Linear Key-Schedule Algorithms in Rectangle Attacks* | EUROCRYPT, 2022 | DOI: 10.1007/978-3-031-07082-2_1 | 猜密钥策略与复杂度 | 已下载 PDF |
| 13 | Derbez et al., *Revisiting Related-Key Boomerang Attacks on AES Using Computer-Aided Tool* | ASIACRYPT, 2022 | DOI: 10.1007/978-3-031-22969-5_3 | 相关密钥、非线性密钥编排 | 已下载 PDF |
| 14 | Song et al., *Probabilistic Extensions: A One-Step Framework for Finding Rectangle Attacks and Beyond* | EUROCRYPT, 2024 | DOI: 10.1007/978-3-031-58716-0_12 | 统一概率扩展/攻击搜索 | 已下载 PDF |
| 15 | Yang et al., *Optimizing Rectangle and Boomerang Attacks: A Unified and Generic Framework for Key Recovery* | Journal of Cryptology, 2024 | DOI: 10.1007/s00145-024-09499-1 | 通用密钥恢复框架 | 已下载 PDF |
| 16 | Zeng et al., *Improved Search of Boomerang Distinguishers for Generalized Feistel and Application to WARP* | ToSC, 2025 | DOI: 10.46586/tosc.v2025.i1.444-470 | 半活跃 S 盒、精化搜索 | 已复制 PDF |
| 17 | Zhou et al., *An Improved Method to Search for Boomerang Distinguishers* | Designs, Codes and Cryptography, 2025 | DOI: 10.1007/s10623-025-01639-3 | 改进搜索目标与模型 | 用户补充 PDF；已验证 |
| 18 | Nageler et al., *AutoDiVer: Automatically Verifying Differential Characteristics and Learning Key Conditions* | ToSC, 2025 | DOI: 10.46586/tosc.v2025.i1.471-514 | 精确验证与密钥条件学习 | 已下载 PDF |
| 19 | Wu et al., *Improved Search Models of Boomerang Distinguishers and Application to LILLIPUT* | Cybersecurity, 2026 | DOI: 10.1186/s42400-025-00540-9 | 单密钥与相关密钥模型 | 已复制 PDF |
| 20 | Shi et al., *Related-Key Boomerang Attacks on Two Larger Variants of HALFLOOP* | Frontiers of Computer Science, 2026 | DOI: 10.1007/s11704-025-40755-0 | 非线性密钥编排、RK 密钥恢复 | 已复制 PDF |
| 21 | Guo et al., *Practical Weak-key Attack against Full-round Loong: An Involutional Lightweight Block Cipher* | Cybersecurity, 2026 | DOI: 10.1186/s42400-025-00471-5 | 双 S 盒、密钥控制复合 S 盒、弱密钥差分 | 用户补充 PDF；已精读 |

## Coverage check

- 总数：21 篇（满足阶段 A 初检不少于 15 篇）。
- Splight/Feistel 专用：#1、#6、#10、#11、#16。
- 单密钥区分器搜索：#3–#8、#10–#11、#16–#19。
- 单密钥密钥恢复：#8–#9、#12、#14–#15。
- 相关密钥区分器/密钥恢复：#13、#18–#20。
- 双 S 盒与弱密钥条件化：#21，并由 #18 支撑实际密钥条件验证。
- 每个初步研究空白均有不少于 2 篇独立文献支撑。

## Download and close-reading outcome

- 21 份 PDF 均通过文件签名、页数和文本可提取性检查；#21 共 21 页，正文与附录 DDT 可提取。
- #2 Wagner (1999) 和 #17 Zhou et al. (2025) 由用户补充；两者首页渲染和文本提取均正常。
- 用户已确认需要逐篇详细介绍；21 篇论文的研究问题、方法设计、主要结果和对 Splight 的迁移意义已整理至 `docs/paper_introductions.md`。
- 研究方向、RQ1–RQ3、必要性论证和 `docs/idea_report.md` Part 1 已于 2026-09-10 获用户确认；阶段 A 结束，进入阶段 B 技术框架确认。
