# 额外辅助材料与未采纳实验归档 (`supplementary_materials`)

本目录专门存放研究过程中已完成严格推导、代码复核或对照实验，但**经裁决最终未被论文正文采纳**的候选方案与辅助材料。保留这些归档用于记录方案筛选依据、支撑版本裁决并保证全流程可追溯。

## 归档清单

| 子目录 | 日期 | 内容摘要 | 未采纳原因与正文采用版本 |
| :--- | :---: | :--- | :--- |
| [`sk10_343_copt_vB_comparison_20261223/`](sk10_343_copt_vB_comparison_20261223/README.md) | 2026-12-23 | SK 10 轮 $(3,4,3)$ 新版 COPT 对称解（`2026-12-22 19:xx`）的 Z3 外部段聚类、13 轮 $(1+10+2)$ 扩展掩码、68 比特子密钥独立性及 Rectangle/Boomerang 复杂度推导 | 与 `1020` 版本在 13 轮扩展维数 $(r_b,r_f)=(20,48)$ 与子密钥规模 $(20+48=68\text{ bit})$ 上完全相同，但因外边界实例化含 $\mathtt{A},\mathtt{8}$，外部段聚类概率为 $2^{-54.06}$，比正文采纳版本 `1020`（$2^{-53.27}$，见 `../external_trail_clustering/sk10_343_clustering_20261223/`）低 $0.79\text{ bit}$ |
| [`weak_key_19r_23r_archive_20261223/`](weak_key_19r_23r_archive_20261223/README.md) | 2026-12-23 | 原 `draft/chapters/optional_weak_key_boomerang_rectangle.md`（18/19 轮弱密钥区分器与 22/23 轮扩展历史候选稿） | 核心弱密钥条件化与模 4 轨道分组思想已升级采纳进新版第 3、4 章（COPT-new 权威路径 + 无损精确计数）；原稿 18/22 轮基于已停用旧 Gurobi 路径且计数未闭环，19/23 轮尚未闭合验证，保留于此作后续研究底稿 |
| [`acpc_boomerang_kr_archive_20261223/`](acpc_boomerang_kr_archive_20261223/README.md) | 2026-12-23 | 原 `draft/chapters/optional_boomerang_key_recovery.md`（ACPC 飞去来器密钥恢复优化稿：SK 12 轮 `0+10+2`、RK 20 轮 `0+18+2`/`2+18+0`、RK 21 轮双侧 `1+18+2`） | 本次投稿聚焦纯选择明文（CP）模型，且第 4.2 节 22 轮 RK Rectangle 经记录级两步哈希匹配优化后已全面严格低于同域穷举 $2^{110}$；本 ACPC 优化稿完整留档备查 |
| [`notes/unincluded_rectangle_attacks_20261223.md`](notes/unincluded_rectangle_attacks_20261223.md) | 2026-12-23 | 未纳入正文的纯 CP Rectangle 攻击结论汇总（含 RK 21 轮 `1+18+2`、RK 20 轮 `0+18+2` 及 SK 14 轮 / RK 22 轮显式对连接等历史演进基线） | 正文第 4 章主推最高轮数且全面低于双重穷举基准的 SK 13 轮 + RK 22 轮；20/21 轮对照构造与淘汰基线统一沉淀于文字支撑目录 `notes/` 备查 |
