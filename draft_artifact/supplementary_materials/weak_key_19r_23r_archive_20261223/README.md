# 弱密钥 18/19 轮区分器与 22/23 轮扩展历史候选稿归档 (`weak_key_19r_23r_archive_20261223`)

- **归档日期**：2026-12-23
- **归档状态**：**未纳入本次投稿正文（ARCHIVED_NOT_ADOPTED）**
- **原文件位置**：`draft/chapters/optional_weak_key_boomerang_rectangle.md`（初稿日期 2026-12-14，迁移自早期 ToSC 稿件）

## 1. 归档原因与正文采纳关系

1. **核心弱密钥方法已被现行正文升级采纳**：本稿提出的“拆分数据/密钥权重、在有效主密钥域 $\Omega_K$ 内不重复平方计费静态密钥权重 $W_K$、利用模 4 轨道分组计数”等核心思想，已于 2026-12-22 至 2026-12-23 以更严谨的定理与无损精确枚举形式正式纳入现行第 3 章（[`03_boomerang_search.md`](../../../draft/chapters/03_boomerang_search.md)）、第 4.2 节（[`04_rectangle_attack.md`](../../../draft/chapters/04_rectangle_attack.md)）以及通用理论文档（[`boomerang_pb_composition_and_key_domain_theory.md`](../../../draft/theory/boomerang_pb_composition_and_key_domain_theory.md)、[`splight_key_schedule_orbit_properties.md`](../../../draft/theory/splight_key_schedule_orbit_properties.md)）。
2. **本稿中 18/22 轮段已过时且全面劣于现行正文**：本稿 18/22 轮基于已停用的旧版 Gurobi 路径（$P_B^{\mathrm w}\approx 2^{-48}$、$N_G=2^{62}$、$N_{\Gamma_f}=3\cdot 2^{40}$、显式建表项 $2^{131.58}>2^{128}$，且轨道计数未闭环）；现行正文已全面切换至 COPT-new 权威路径，精确无损求得 $P_{B,\mathrm{RK}}^{\Omega_K\text{-data}}\approx 2^{-44.29}$、$\lvert\Omega_{K,22}\rvert=2^{110}$、$N_G=2^{58}$、$N_{\Gamma_f}=3\cdot 2^{36}$、显式建表项 $2^{125.73}<2^{128}$。
3. **本稿中 19/23 轮段尚未完成闭合验证**：19 轮 $(8,2,9)$ 区分器的四边联合密钥域精确计数与 $r=1$ 理论证明、以及 23 轮双核心轨道 $(\mathcal F_2,\mathcal F_3)$ 的完整主密钥差分、精确签名与复杂度推导尚未完成，保留本文件于此归档，作为后续独立扩展研究底稿（论文第 5 章仅在展望中简要提及）。

## 2. 文件清单

- [`optional_weak_key_boomerang_rectangle.md`](optional_weak_key_boomerang_rectangle.md)：完整历史候选章节原文（保留原样未删改）
