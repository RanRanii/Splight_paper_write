# Splight 论文实验与验证产物总索引 (`draft_artifact`)

> **文档职责**：统一记录支撑本论文（`draft/chapters/` 与 `draft/theory/`）全部自动化搜索、精确 SAT/Z3 核验、模 4 轨道无损枚举、外部段差分路径聚类及密钥恢复验证的**实验运行环境、求解器参数与实测耗时**，以及 `draft_artifact/` 完整目录索引。正文章节为保持学术论文风格不堆砌工程耗时与硬件细节，全部可复现工程参数均归档于此。

- **更新日期**：2026-12-23（Asia/Shanghai）
- **关联稿件状态追踪**：[`../draft/chapters/MANUSCRIPT_STATUS.md`](../draft/chapters/MANUSCRIPT_STATUS.md)

---

## 一、实验软硬件与求解器运行环境

| 类别 | 配置详情 |
| :--- | :--- |
| **操作系统** | Microsoft Windows 10 家庭中文版（64 位，版本 `10.0.19045`） |
| **处理器（CPU）** | Intel Core i7-10700 @ 2.90 GHz（8 核 16 线程，标称主频 2904 MHz） |
| **内存（RAM）** | 16 GB（系统可用 15.8 GB） |
| **Python 环境** | Python `3.12.10`（AMD64） |
| **MILP 求解器** | **Cardinal Optimizer (COPT) `v8.0.7`**（Build date Sep 20 2026）；历史早期基线对照（如 2026-10-20 SK `3-4-3_636-1020` 原始日志）使用 **Gurobi `12.0.0`** |
| **SAT / SMT 求解器** | **Z3 `4.16.0`**（Python `z3-solver` 绑定；部分历史基线对比使用 PySAT / Glucose4） |

---

## 二、核心搜索、验证与枚举任务求解参数及实测耗时记录

以下参数与耗时均从各对应归档日志中提取，供审稿核查与复现参考（正文章节不再逐项罗列具体秒数）：

| 任务模块 | 模型 / 求解器 | 关键时间限制与设置 | 实测耗时与结论 | 归档路径 |
| :--- | :--- | :--- | :--- | :--- |
| **SK 10 轮 $(3,4,3)$ 截断与实例化** | MILP + SAT（原始冻结 `1020` 版：Gurobi 12.0；COPT 8.0.7 多权重复测） | 单次 MILP 限时 `1200 s`；单侧 SAT 验证限时 `300 s` | `1020` 版总耗时 `4.30 s`；COPT 下 `(4,2,4)/(6,2,6)/(6,3,6)` 分别耗时 `1.61 s / 1.36 s / 1.59 s`（均 `SAT / PASS`） | [`external_trail_clustering/sk10_343_clustering_20261223/`](external_trail_clustering/sk10_343_clustering_20261223/README.md) |
| **RK 18 轮 $(8,2,8)$ 权威路径搜索** | COPT `v8.0.7` + Z3 | 单次 MILP 限时 `1200 s`，不设全局限时；单侧验证限时 `300 s` | 总求解时间 `2007.56 s`；单侧 `SAT / PASS` | [`rk18_copt_new_20261220/`](rk18_copt_new_20261220/README.md) |
| **RK 18 轮完整特征四轨迹核验** | Z3 `4.16.0` | `full_original_concrete_characteristic` 与 `endpoint_only_distinguisher`（`90 s`） | 完整 18 轮具体特征 `SAT / PASS`（`67.56 s`）；仅两端点查询 `90 s` 超时返回 `unknown` | [`rk18_copt_new_20261220/results/`](rk18_copt_new_20261220/results/) |
| **模 4 轨道分解、$E_m$ 精确概率与 $\Omega_K$ 无损枚举** | 纯 Python `3.12` | 32 轮随机 500 密钥轨道校验 + 20 万次两轮 MC + 18/22 轮核心轨道剪枝无损枚举 + SK 4 轮因子图复核 | 总耗时 `138.95 s`（22 轮 $\mathcal F_0$ `~44 s`、18 轮 $\mathcal F_2$ `37.59 s`、SK 4 轮 `44.71 s`），全部 `PASS` | [`em_orbit_theory_copt_20261222/`](em_orbit_theory_copt_20261222/README.md) |
| **SK 10 轮外部段固定端点聚类** | Z3 `4.16.0`（CNF + PB） | 下界 `PbLe(11)`、上界 `PbGe(17)`、逐权重穷举 | 总耗时 `10.80 s`（上、下段各 9 条，零截断全局完备） | [`external_trail_clustering/sk10_343_clustering_20261223/`](external_trail_clustering/sk10_343_clustering_20261223/README.md) |
| **RK 18 轮外部段固定端点聚类** | Z3 `4.16.0`（CNF + PB） | 覆盖 `fixed` / `segment_fixed_ks18` / `segment_free_ks18` 三口径 + 无权重约束穷举 + 旧 Gurobi 交叉复现 | 三口径总耗时 `54.86 s`（Upper 1 条、Lower 3 条，零截断全局完备） | [`external_trail_clustering/rk18_copt_clustering_20261223/`](external_trail_clustering/rk18_copt_clustering_20261223/README.md) |
| **SK 13 轮 $(1+10+2)$ 组件与 68-bit 独立性验证** | 纯 Python `3.12` | 完整 $2^{20}$ 双射检验、扩展四元组回放、5 块互不相交 $16^4$ 穷举 | 秒级完成，全部 `PASS`（$N_c=2^{68},\,\lvert\mathcal K(g)\rvert=2^{60}$） | [`sk13_1-10-2_copt_20261222/`](sk13_1-10-2_copt_20261222/) |
| **RK 22 轮 $(2+18+2)$ 轨道精确计数与记录级匹配验证** | 纯 Python `3.12` | 核心轨道 $\mathcal F_0$ 无损枚举 + 自由轨道 FWHT 原像极值 + 真实 22 轮三算法（基线/显式对/记录级两步哈希）等价与规模化基准 | 核心轨道 `53.55 s`；三算法等价验证 `< 1 s`；全部 `PASS`（$\lvert\Omega_{K,22}\rvert=2^{110},\,N_G=2^{58},\,N_{\Gamma_f}=3\cdot2^{36}$，连接降 31 bit 至 $2^{94.73}$） | [`rk22_copt_new_20261221/`](rk22_copt_new_20261221/README.md) |
| **SK 版本 B 未采纳对照归档** | Z3 `4.16.0` + 纯 Python | 无约束外部聚类 + 13 轮扩展掩码与 68-bit 独立性验证 | 总耗时 `7.86 s`（证实聚类概率劣化 $0.79\text{ bit}$，裁定不采纳） | [`supplementary_materials/sk10_343_copt_vB_comparison_20261223/`](supplementary_materials/sk10_343_copt_vB_comparison_20261223/README.md) |
| **SK/RK ACPC 飞去来器多布局精确核验** | 纯 Python `3.12` | SK `0+10+2`/`2+10+0` 双射与回放；RK $s\in\{0,1,2\}$ 核心轨道无损枚举 + 自由轨道分配（覆盖 20 轮 `0+18+2`/`2+18+0` 与 21 轮 `1+18+2`/`2+18+1`） | 总耗时 `124.07 s`（全部 `PASS`；证实三组移位下 $\theta$ 均严格 8 值均匀） | [`boomerang_kr_verification_20261223/`](boomerang_kr_verification_20261223/README.md) |
| **SK/RK 缩减轮端到端实验验证** | C99（`gcc -O3`）+ Python `3.12` | SK 6 轮 $(1+4+1)$ $2^{21}$ 四元组；RK 7 轮 $(4+2+1)/(3+2+2)$ 各 $2^{23}$ 四元组；RK 8 轮 $(4+2+2)$ $2^{24}$ 四元组（均使用真实密钥编排） | 总耗时 `4.56 s`（通过 32 轮官方测试向量与 64 组 $\Omega_{K,18}$ 密钥全验证） | [`reduced_round_verification_20261223/`](reduced_round_verification_20261223/README.md) |

---

## 三、`draft_artifact/` 完整目录结构与职责说明

```text
draft_artifact/
├── README.md                                  # 本文件：实验软硬件环境、求解耗时与总目录索引
├── _gen_per_round_tables.py                   # 辅助生成逐轮差分表的工具脚本
├── boomerang_kr_verification_20261223/        # ACPC 飞去来器多布局（SK 12 轮 0+10+2/2+10+0、RK 20/21 轮）无损精确核验
│   ├── README.md
│   ├── scripts/verify_boomerang_kr_layouts.py
│   └── results/boomerang_kr_layouts_exact.json
├── docs/                                      # 全文断言追溯与缺口审计台账
│   ├── README.md
│   ├── artifact_inventory.md                  # 资产总清单
│   ├── gap_summary.md                         # 证据缺口汇总
│   └── traceability_*.md                      # 第 0–5 章及弱密钥章逐断言追溯表
├── em_orbit_theory_copt_20261222/             # 模 4 轨道不变量、COPT-new RK Em 精确概率、Ω_K 分布与 SK 4 轮因子图复核
│   ├── README.md
│   ├── scripts/verify_orbit_and_em_copt.py
│   └── results/orbit_and_em_verification.json
├── external_trail_clustering/                 # SK 10 轮与 RK 18 轮外部段固定端点差分路径零截断聚类总归档
│   ├── README.md
│   ├── sk10_343_clustering_20261223/          # SK 10 轮版本 A (1020) 聚类复核（已采纳）
│   └── rk18_copt_clustering_20261223/         # RK 18 轮 COPT-new 三口径聚类与交叉验证（已采纳）
├── reduced_round_verification_20261223/       # SK 6 轮与 RK 7/8 轮端到端缩减轮实验验证（C99 + 真实密钥编排）
│   ├── README.md
│   ├── reduced_round_mechanism_analysis.md    # 详细机理分析（多中间边界聚类 + 第 9–11 轮仿射陪集跨段耦合拆解）
│   ├── scripts/
│   └── results/
├── rk18_copt_new_20261220/                    # RK 18 轮 COPT-new 权威区分器冻结源、四轨迹 SAT 核验与独立回放
├── rk18_copt_d03a_20261220/                   # RK 18 轮中间两轮截断支持（D-03-A）专项核验与旧 Gurobi 对照
├── rk22_copt_new_20261221/                    # RK 22 轮 (2+18+2) 核心 F_0 与自由轨道 F_1..F_3 无损精确计数、签名回放验证
├── sk13_1-10-2_copt_20261222/                 # SK 13 轮 (1+10+2) 掩码、2^20 双射标签、扩展回放与 68-bit 子密钥独立性验证
├── supplementary_materials/                   # 额外辅助材料与未采纳实验归档区
│   ├── README.md
│   ├── notes/                                 # 纯文字叙述型技术支撑与未入正文结论备忘录
│   │   └── unincluded_rectangle_attacks_20261223.md  # 未入正文纯 CP Rectangle 攻击（RK 20/21 轮及历史基线）汇总
│   ├── sk10_343_copt_vB_comparison_20261223/  # SK 10 轮版本 B (2026-12-22 对称解) 对照推导（未采纳）
│   ├── weak_key_19r_23r_archive_20261223/     # 原弱密钥 18/19 轮及 22/23 轮候选稿归档（未纳入正文）
│   └── acpc_boomerang_kr_archive_20261223/    # ACPC 飞去来器密钥恢复优化稿归档（纯 CP 主线未纳入正文）
└── tools/                                     # 通用统计校验工具
    └── verify_stats_selcuk_vs_poisson.py      # Selçuk 正态近似与 Poisson 计数模型交叉校验脚本
```

---

## 四、使用与同步约定

1. 所有新建的实验归档（如即将补充的缩减轮端到端实验）均按 `draft_artifact/<任务名>_<YYYYMMDD>/` 或归入对应总任务目录存放，包含 `source_frozen/`（如适用）、`scripts/`、`results/` 与 `README.md`。
2. 每次新增核心实验归档后，同步补充本索引文件第二、三节；正文章节的对应修订则登记在 [`../draft/chapters/MANUSCRIPT_STATUS.md`](../draft/chapters/MANUSCRIPT_STATUS.md)。
