# 第 1 章 引言（`01_introduction.md`）↔ artifact 对照

说明：本章为文献综述 + 贡献概述 + 表 1。文献引用检查以 `draft/literature/references.bib` 与 `draft/literature/papers/`（及 `other_docs/` 中的 4 篇 PDF）为准；文献清单状态见 `draft/chapters/reference_inventory.md`（该文件声明“非正文”）。

| ID | 正文位置 | 断言单元（类型） | 正文值 / 内容摘要 | 对应 artifact（路径 + 字段 / 节） | 状态 | 备注 |
|---|---|---|---|---|---|---|
| I-01 | 第 1 段 | 飞去来器/矩形/相关密钥/三明治/BCT/FBCT 研究脉络（大量引用） | Wagner 1999；Kelsey–Kohno–Schneier 2000；Biham–Dunkelman–Keller 2001、2005；Kim et al. 2012；Murphy 2011；Dunkelman et al. 2010；Cid et al. 2018；Boukerrou et al. 2020 | `draft/literature/references.bib`（键 `Wagner1999Boomerang`、`KelseyKohnoSchneier2000Amplified`、`BihamDunkelmanKeller2001Rectangle`、`BihamDunkelmanKeller2005Kasumi`、`KimEtAl2012RelatedKey`、`Murphy2011Return`、`DunkelmanKellerShamir2010Kasumi`、`CidEtAl2018BCT`、`BoukerrouEtAl2020FBCT`）；PDF：`draft/literature/papers/02_The_Boomerang_Attack.pdf`、`03_Boomerang_Connectivity_Table.pdf`、`06_Feistel_Boomerang_Connectivity_Table.pdf` 等 | ⚠️ | 书目条目齐全；其中 Kelsey 2000、Biham 2001、Kim 2012、Murphy 2011、Dunkelman 2010 等本轮未定位本地 PDF（reference_inventory §6）；不影响引用键存在性 |
| I-02 | 第 2 段 | MILP / 自动搜索 / 相关密钥建模脉络 | Mouha 2012；Sun 2014；Hadipour 2021/2022；Bariant–Leurent 2023；Zeng 2025；Wu 2026；Derbez 2022；Shi 2026；Yang 2024 | `draft/literature/references.bib`；PDF：P07 `07_Catching_the_Fastest_Boomerangs.pdf`、P08、P09、P10、P11、P13、P16、P19（`other_docs/LILLIPUT-…pdf`）、P15（`other_docs/2024-1197.pdf`）、P20（`other_docs/28 - …HALFLOOP.pdf`）；Bariant–Leurent 2023 为在线核实（reference_inventory §3 注） | ⚠️ | Mouha 2012、Sun 2014 未定位本地 PDF；Bariant–Leurent 无本地 PDF |
| I-03 | 第 3 段 | Splight 设计论文已有安全评估 | 64-bit 分组、128-bit 主密钥、32 轮；MILP 差分/线性活跃 S 盒下界；11 轮不可能差分、10 轮零相关线性、9 轮积分区分器 | `draft/literature/papers/01_Splight_A_Lightweight_Block_Cipher_for_Resource-Constrained_Embedded_Devices.pdf`（引用键 `ZhouEtAl2026Splight`） | ✅ | 本地 PDF 可用 |
| I-04 | 第 3 段 | 外部积分分析补充 | Bellini 等 CLAASP-MP 报告 10 轮（维数 52）与 11 轮（维数 63）积分区分器 | `draft/chapters/reference_inventory.md` §3 末“CLAASP-MP 查阅记录”；引用键 `BelliniRachidiTiwari2026CLAASPMp`；在线 ePrint 2026/735 | ⚠️ | 无本地 PDF（仅在线查阅）；正文写“报告了”与清单一致 |
| I-05 | 第 3 段 | 研究空白判断 | “迄今尚无针对 Splight 的飞去来器或矩形区分器及相应密钥恢复攻击的研究” | `draft/literature/notes/literature_search_log.md`、`paper_introductions.md`；`Splight_github/Research_for_me_splight/docs/literature_search_log.md`；`reference_inventory.md` §3–4 | ⚠️ | 文献调研结论，具时间范围；无法由单一 artifact 判定真伪 |
| I-06 | 第 3 段 | 三项技术挑战（S–P–S 扩散、密钥编排耦合、扩展轮子密钥依赖） | 挑战归纳 | `decisions/search_model_specification.md` §1–5；`decisions/terminology_and_scope.md` §5；第 3、4 章 | 🕒 | 论证性段落，无单独实验 artifact；由模型与算法结构支撑 |
| I-07 | 第 4 段 | 方法贡献 + SK/RK 区分器数值 | 两阶段流程；SK 10 轮 $(3,4,3)$ $P_{\mathrm{heur,SK}}=2^{-58.56}$；RK 18 轮 $(8,2,8)$ $P_{\mathrm{heur,RK}}=2^{-55.84}$ | `decisions/search_model_specification.md`；`BDLOCAL/Splight_H_COPT/results/3-4-3_636/`；`decisions/boomerang_probability_support.md` §4–5；`Extension_for_Splight/.../Case_Studies/{SK/3-4-3_636,RK/8-2-8_636}/` | ✅ | 路径版本差异见第 3 章 S-23 与 gap G-01 |
| I-08 | 第 4 段 | 密钥恢复贡献 | 两端各扩展 2 轮 → 14 轮 SK / 22 轮 RK；推导活跃路径、桥接、数据/存储/时间参数化模型 | `other_docs/Splight_SK10_Basic_Rectangle_Key_Recovery.md`；`other_docs/Splight_SK10_Key_Bridging_Derivation.md`；`other_docs/Splight_RK18_Basic_Rectangle_Key_Recovery.md`；`support/chapter04_rectangle_attack/{sk_derivation.md,rk_derivation.md,complexity_summary.md}` | ✅ | 条件性模型；第 4 章数值待按新概率更新（G-03） |
| I-09 | 第 4 段 | 64 比特精确边界签名两阶段桶连接算法 | 消除 $O(N^2)$ 逐对枚举开销，保持正确四元组与候选密钥计数 | `other_docs/Splight_RK18_Rectangle_Optimization.md` §3–7；`support/chapter04_rectangle_attack/rk_derivation.md` RK-08、RK-09、RK-10（计数逐候选相等） | ✅ | 优化与原基线计数等价是代数结论 |
| I-10 | 表 1 | 表 1 Splight 区分器结果对比（6 行） | 积分 9 / ZCL 10 / 不可能差分 11 / 积分 11（文献 [31]、[32]）；飞去来器 SK 10 / RK 18（本文） | 文献行：[31]=`ZhouEtAl2026Splight`（P01 PDF）、[32]=`BelliniRachidiTiwari2026CLAASPMp`（在线，无本地 PDF）；本文行：第 3 章 S-13/S-14/S-23 的 COPT/OLD 结果 | ⚠️ | `reference_inventory.md` 明确“最终序号未定”，[31]/[32] 仍是占位编号；表中“积分 11 [32]”依赖无本地 PDF 的 CLAASP-MP |
| I-11 | 最后一段 | 章节安排 | 第 2–5 章内容概述 | 无（编辑性文字） | ✅ | 自指，不需要 artifact |

## 核对结论

- 共登记 11 个断言单元：✅ 5（I-03、I-07、I-08、I-09、I-11），⚠️ 5（I-01、I-02、I-04、I-05、I-10），🕒 1（I-06），❌ 0。
- 采用 `[@key]` 引用形式；最终参考文献数字序号尚未冻结，表 1 中的 [31]/[32] 需在整稿阶段按实际编号同步（`reference_inventory.md` 首段与 §1）。
