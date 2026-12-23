# Splight 飞去来器区分器理论概率材料入口

- 状态：旧占位入口已转为导航；本文件不存放第二份推导正文。
- 建立日期：2026-10-22（Asia/Shanghai）。
- 入口更新：2026-12-23（Asia/Shanghai）。
- 当前推导（历史对照）：[理论连接概率支撑](../../decisions/boomerang_probability_support.md)；第 4 节为 SK 中间四轮，第 5 节为 RK 中间两轮，第 6 节说明完整概率的启发式组合。
- 新增完整理论体系（2026-12-22 至 2026-12-23，基于权威 COPT 路径与精确无损枚举）：
  1. [密钥编排模 4 轨道不变量与子空间分解性质](splight_key_schedule_orbit_properties.md)（$\Omega_K$ 轨道分解与无损枚举理论）；
  2. [中间过渡段 $E_m$ 飞去来器连接概率推导通用框架](splight_em_connectivity_derivation_framework.md)（$r_m=2$ 条件精确与 $r_m\ge 3$ 因子图消元）；
  3. [飞去来器区分器整体概率 $P_B$ 组合与有效密钥域 $\Omega_K$ 条件化通用理论](boomerang_pb_composition_and_key_domain_theory.md)（抽象三层组合架构 + SK/RK 完整实例）；
  4. [飞去来器与矩形攻击密钥恢复策略](boomerang_rectangle_key_recovery_strategy.md)（攻击流程与复杂度核算模型）。
- 关联归档：[em_orbit_theory_copt_20261222](../../draft_artifact/em_orbit_theory_copt_20261222/README.md)、[external_trail_clustering](../../draft_artifact/external_trail_clustering/README.md)、[reduced_round_verification_20261223](../../draft_artifact/reduced_round_verification_20261223/README.md)（含[缩减轮实验机理与跨段耦合拆解](../../draft_artifact/reduced_round_verification_20261223/reduced_round_mechanism_analysis.md)）。
- 正文落点：[第三章 3.2](../chapters/03_boomerang_search.md#32-搜索结果与分析) 与 [第四章](../chapters/04_rectangle_attack.md)。
- 关联：[论文结构框架](../planning/paper_structure.md)、[用户写作要求](../../docs/user_requirements.md)。

后续新增推导应优先补入现有支撑的对应位置，或建立有明确职责的新支撑文件，并从本入口链接；保留此路径以兼容历史引用。整体状态见[项目总览](../../README.md)。
