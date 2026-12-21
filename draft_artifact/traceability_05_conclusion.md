# 第 5 章 结论与展望（`05_conclusion.md`）↔ artifact 对照

说明：本章是全文结论汇总与开放问题清单，来源为 `iie-word/draft_latex/sections/05_conclusion.tex`（2026-12-20 迁移）。各断言与第 3、4 章共用同一批 artifact，下表只登记对应入口与状态。

| ID | 正文位置 | 断言单元（类型） | 正文值 / 内容摘要 | 对应 artifact（路径 + 字段 / 节） | 状态 | 备注 |
|---|---|---|---|---|---|---|
| C-01 | 第 1 段 | 方法、区分器结果与启发式概率总结 | 两阶段截断+DDT/SAT；SK 10 轮 $(3,4,3)$ $P_{\mathrm{heur,SK}}=2^{-58.56}$；RK 18 轮 $(8,2,8)$ $P_{\mathrm{heur,RK}}=2^{-55.84}$；分析了 SK 四轮、RK 两轮中间段连接概率 | `decisions/search_model_specification.md`；`decisions/boomerang_probability_support.md` §4–5；`BDLOCAL/Splight_H_COPT/results/3-4-3_636/`；`Extension_for_Splight/.../Case_Studies/{SK/3-4-3_636,RK/8-2-8_636}/` | ✅ | 与第 3 章 S-14..S-31 一致（RK 路径版本见 G-01） |
| C-02 | 第 1 段 | 现有证据边界与待补内容 | 单侧 SAT 验证、局部测试及缩减化实验计划；说明适用边界与待补内容 | `OLD/Splight-H-RK/rk-bd_verify/8-2-8_636/{em,full}/summary.json`；`Extension_for_Splight/.../Case_Studies/`；第 3 章 S-10、S-12、S-23（正文自标待补） | ⚠️ | 与正文一致地保留未决状态（S-28、S-29；G-02、G-04） |
| C-03 | 第 2 段 | 14/22 轮 Rectangle 密钥恢复流程与推导 | 两端各扩两轮；扩展轮轮密钥位置与差分检查；RK 非线性密钥编排桥接；主密钥恢复 | `other_docs/Splight_SK10_Basic_Rectangle_Key_Recovery.md`、`Splight_SK10_Key_Bridging_Derivation.md`；`other_docs/Splight_RK18_Basic_Rectangle_Key_Recovery.md`；`support/chapter04_rectangle_attack/{sk_derivation.md,rk_derivation.md}` | ✅ | 条件性流程；非完整攻击实测 |
| C-04 | 第 2 段 | 64-bit 精确边界签名连接方案、计数一致性与成本关系 | 证明与无预先猜测基线在接受四元组与候选密钥计数上一致；说明单密文候选输出量与整体预处理/恢复开销的关系 | `other_docs/Splight_RK18_Rectangle_Optimization.md` §3–7；`support/chapter04_rectangle_attack/rk_derivation.md` RK-08、RK-09、RK-10、RK-12；`support/chapter04_rectangle_attack/complexity_summary.md` §3 | ✅ | — |
| C-05 | 第 2 段末 | 结果是参数化表达而非最终攻击指数 | “形成了参数化的数据、时间、存储和成功率表达，而非未经核实的最终攻击指数” | `support/chapter04_rectangle_attack/assumptions_and_parameters.md` 条件 A-01..A-09；`validation_plan.md`；`draft/planning/chapter04_draft_notes.md`（“当前判断…尚无闭合的数值攻击结论”） | ✅ | 与正文口径一致；注意第 4 章旧算例待更新（G-03） |
| C-06 | 第 3 段 | 待完善方面清单 | ① 权重 $(6,3,6)$ 选择依据、运行环境记录、缩减化实验完整概率验证待补；② 单密钥与相关密钥完整联合范围 SAT 验证仍需完成；③ 固定主密钥差分下联合可实现投影总体、候选排名分布与单位运算成本；④ 显式四元组基线尚未优于主密钥穷举；⑤ 更多轮数/更精确模型/实现优化 | ① 对应第 3 章 S-10、S-12、S-23（无支撑，待补）；② `OLD/Splight-H-RK/rk-bd_verify/8-2-8_636/full/summary.json`（TIMEOUT）、`GH/Splight_test/experiments/sk_quartet_verify/`、`rk_quartet_verify/`、`sk10_key_recovery_audit/`（TIMEOUT）、`support/.../v02_key_domain.md`、`v03_key_domain_counting.md`；③④ 对应 `support/chapter04_rectangle_attack/complexity_summary.md` §4、`rk_derivation.md` RK-03/06/07/14；⑤ 展望 | 🕒 | 与 `gap_summary.md` 缺口清单吻合；属于已如实登记的未决项 |
| C-07 | 第 4 段 | 后续工作三方向 | ① 中间切换段精确连接理论与实验；② 更紧凑 MILP/SAT 建模与密钥调度分解扩展搜索轮数；③ 精确边界签名、分桶连接、部分加解密复用优化恢复流程 | 无（展望性内容）；相关已有起点见 `Extension_for_Splight/Theoretical_Boomerang_Connectivity_Probability/`、`Extension_for_Splight/Theoretical_Boomerang_Connectivity_Probability/Case_Studies/RK/8-2-8_636/RK828_Fixed_Endpoint_Trail_Clustering_Results.md`、`other_docs/Splight_RK_Rectangle_Extension_Roadmap.md` | ✅ | 展望，不需 artifact 证明 |

## 核对结论

- 共登记 7 个断言单元：✅ 5（C-01、C-03、C-04、C-05、C-07），⚠️ 1（C-02），🕒 1（C-06），❌ 0。
- 结论章对“未决/待补/非最终攻击指数”的表述与正文、support 包一致；主要遗留问题见 `gap_summary.md`。
